#!/usr/bin/env python3
"""Plan the board projection for one work item (references: delivery-contract.yaml `board`).

Usage: board_plan.py --id ID --prd META/docs/prd/ID.md
                     [--manifest SVC/docs/spec/ID/manifest.yaml --repo owner/name ...]
                     --reached STEP[,STEP…] [--stopped]

The board is a one-way projection of validated artifacts. This script decides
every ticket — key, kind, repo role, title, body, labels, parent and derived
state — from the contract and the artifacts, so `/sync-board` (or the
orchestrator's ForgeClient) only finds each ticket by its key and makes GitHub
match. `--reached` lists the workflow steps that have happened (a signed gate
`prd`, `spec`, `wave`, `integrate`; an opened task pull request
`task-pr-action`); the latest reached step in the contract's `derive` order
sets the state. Each body carries the key marker `<!-- prayog-board: KEY -->`,
which is how a re-run finds the ticket and never duplicates it.

Prints JSON {"schema_version": 1, "id", "reached", "tickets": [{key, kind,
repo_role, repo?, title, body, labels, parent, state, closed}]} on stdout — a
supported, versioned interface: a walker that writes tickets itself (the
mandate profile) applies this plan instead of re-deriving the rules. Exit 0, or 1 with findings:
  bad-source   the PRD is another item's or fails prd_lint; a work-manifest fails spec_lint
               (before the spec gate) or is not this item's signed manifest (after it)
  no-ticket    a reached step creates no ticket yet (e.g. spec without a manifest)
Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

MARK = "<!-- prayog-board: {key} -->"
SCHEMA_VERSION = 1  # the output is a supported interface for walkers (docs/guide.md § Board plan)


def _title(prd: Path, iid: str) -> str:
    text = prd.read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    head = (m.group(1).strip() if m else "").removeprefix(iid).strip(" :—-")
    if head:
        return head
    summary = pm.sections(text).get("summary", "")
    first = re.split(r"(?<=[.!?])\s", " ".join(summary.split()), maxsplit=1)[0]
    return re.sub(r"\s*\([A-Z]{3}-\d{2}(?:,\s*[A-Z]{3}-\d{2})*\)", "", first)[:80] or iid


def _state(kind: str, reached: list[str], stopped: bool, board: dict, done_at: str | None = None) -> str:
    if stopped:
        return "stopped"
    order = dict(board["derive"][kind]) | ({done_at: "done"} if done_at else {})
    state = None
    for step, st in order.items():
        if step in reached:
            state = st
    return state or ""


def _tasks_body(wave: dict) -> str:
    rows = []
    for t in wave.get("tasks") or []:
        proof = ((t.get("exit") or {}).get("proof") or {})
        rows.append(f"- **{t.get('id')}** {t.get('title', '')} — implements {', '.join(t.get('implements') or [])}; "
                    f"exit: {'; '.join((t.get('exit') or {}).get('criteria') or [])}; "
                    f"proof: {proof.get('kind', '')} `{proof.get('command', '')}`")
    return "\n".join(rows)


def plan(iid: str, prd: Path, manifests: list[tuple[Path, str]], reached: list[str],
         stopped: bool = False) -> tuple[list[dict], list[str]]:
    c = pm.contract()
    board = c["board"]
    errs: list[str] = []
    import prd_lint
    if pm.initiative_of(prd)[1] != iid:
        return [], [f"bad-source: {prd} is the PRD of {pm.initiative_of(prd)[1]!r}, not {iid!r}"]
    perrs = prd_lint.lint(prd)
    if perrs:
        return [], [f"bad-source: {prd} fails prd_lint ({perrs[0]})"]
    fm = pm.frontmatter(prd.read_text(encoding="utf-8"))
    spec = board["tickets"]["item"]
    tickets: list[dict] = []
    item_kind = fm.get("kind") or "initiative"
    st = _state("item", reached, stopped, board, (c["kind_flows"].get(item_kind) or {}).get("done_at"))
    if st:
        key = spec["key"].format(id=iid)
        tickets.append({
            "key": key, "kind": "item", "repo_role": spec["repo_role"],
            "title": spec["title"].format(id=iid, title=_title(prd, iid)),
            "body": f"{MARK.format(key=key)}\nLive PRD: `docs/prd/{iid}.md`.",
            "labels": [x.format(kind=item_kind) for x in spec.get("labels") or []],
            "parent": None, "state": st, "closed": st in board["closed"]})
    wspec = board["tickets"]["wave"]
    wstate = _state("wave", reached, stopped, board)
    if wstate and not manifests:
        errs.append("no-ticket: the spec gate is reached but no work-manifest was given")
    import spec_lint
    for mpath, repo in manifests:
        wm, why = pm.json_doc(mpath)
        grounded = (mpath.parent.parent.parent / "grounding" / iid / "report.md").is_file()
        if grounded:  # before the spec gate: the whole package must pass
            serrs = spec_lint.lint(mpath.parent / "spec.md")
            if serrs:
                errs.append(f"bad-source: {mpath.parent / 'spec.md'} fails spec_lint ({serrs[0]})")
                continue
        else:  # after the spec gate dropped the grounding: the signed manifest itself
            tasks = [t.get("id") for w in (wm or {}).get("work") or [] for t in w.get("tasks") or []]
            if wm is None or wm.get("initiative") != iid or not tasks or not all(pm.TASK_ID.match(str(t)) for t in tasks):
                errs.append(f"bad-source: {mpath} is not {iid}'s work-manifest ({why or 'initiative or task ids'})")
                continue
        for wave in wm.get("work") or []:
            if not wstate:
                break
            key = wspec["key"].format(id=iid, repo=repo.split("/")[-1], wave=wave.get("wave"))
            tickets.append({
                "key": key, "kind": "wave", "repo_role": wspec["repo_role"], "repo": repo,
                "title": wspec["title"].format(id=iid, wave=wave.get("wave"), repo=repo),
                "body": f"{MARK.format(key=key)}\n{_tasks_body(wave)}",
                "labels": [], "parent": board["tickets"]["item"]["key"].format(id=iid),
                "state": wstate, "closed": wstate in board["closed"]})
    return tickets, errs


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", required=True)
    ap.add_argument("--prd", required=True)
    ap.add_argument("--manifest", action="append", default=[])
    ap.add_argument("--repo", action="append", default=[])
    ap.add_argument("--reached", required=True)
    ap.add_argument("--stopped", action="store_true")
    a = ap.parse_args(argv[1:])
    if len(a.manifest) != len(a.repo):
        print("FAIL  give one --repo owner/name per --manifest")
        return 2
    tickets, errs = plan(a.id, Path(a.prd), list(zip(map(Path, a.manifest), a.repo)),
                         [s.strip() for s in a.reached.split(",") if s.strip()], a.stopped)
    if errs:
        print("FAIL  board plan")
        for e in errs:
            print(f"      {e}")
        return 1
    print(json.dumps({"schema_version": SCHEMA_VERSION, "id": a.id, "reached": a.reached.split(","),
                      "tickets": tickets}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
