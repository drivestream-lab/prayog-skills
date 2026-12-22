#!/usr/bin/env python3
"""The board's links beyond its tickets (/sync-board § Process 6): the item's pull requests as Project items, and
the signed plan's order as native blocked-by dependencies.

Usage: prayog board-links prs --id ID --kind KIND --item owner/name#N --programme META/.prayog/programme.json
                              --repo owner/name [--repo …]
       prayog board-links deps --plan PLAN.json --issues ISSUES.json [--apply]

`prs` prints JSON [{repo, number, url, gate, Lane, Status}]: every pull request of the item that is not a task's
(a gate's, a closeout's, the integrate, release and closure pull requests), found in each repo as the pull request
whose body carries the line `item: owner/name#N` (/open-pr writes it; never a closing keyword). Its gate comes
from its head branch (the contract's `branches`: work → prd on meta, spec on an app repo; lane → that lane's gate;
contract_lane → contract; closeout → wave; integrate; closure) or, with the integration branch as head and the
release branch as base, release. Lane is the gate's lane (none for release and closure); Status is the pull
request's merge state: merged → done, open → in-progress, closed unmerged → stopped.

`deps` reads the board plan (`prayog board-plan`, schema 3) and ISSUES.json ({key: "owner/name#N"}, the key
maps sync-board built) and adds each ticket's `blocked_by` as a native GitHub dependency (REST
issues/{n}/dependencies/blocked_by), skipping those already there. Without --apply it prints what it would add.
A dependency the forge refuses (a cross-repo one on a plan or host without it) is not a failure: it prints
`ORDER-ONLY` when the blocker has an Order (the board's Order field alone carries that order), else `BODY-ONLY`
(the blocked ticket's body carries it: its `needs:` line), and the run goes on. Exit 0; 1 on bad input;
4 when this session reads no forge.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from prayog import manifest as pm
from prayog.commands.board_plan import lane_of
from prayog.facts import forge

STATUS = {"MERGED": "done", "OPEN": "in-progress", "CLOSED": "stopped"}   # a pull request's state on the board


def _tpl(t: str, **v: str) -> re.Pattern:
    """A branch template as a regex: the given placeholders filled, the rest any run of name characters."""
    out = re.escape(t)
    for k, val in v.items():
        out = out.replace(re.escape("{" + k + "}"), re.escape(val))
    return re.compile(re.sub(r"\\\{[a-z_]+\\\}", r"[\\w.-]+", out) + r"\Z")


def gate_of(head: str, base: str, kind: str, iid: str, role: str) -> str | None:
    """The gate a pull request of the item is for, from its head branch; None for a task's (or another's)."""
    b = pm.contract()["branches"]
    roles = b["roles"]
    if head == roles["integration"]["default"] and base == roles["release"]["default"]:
        return "release"
    for name, gate in (("closeout", "wave"), ("integrate", "integrate"), ("closure", "closure"),
                       ("contract_lane", "contract")):
        if _tpl(b[name], kind=kind, id=iid).match(head):
            return gate
    for lane in b["lanes"]:
        if head == pm.PLACEHOLDER.sub(lambda m: {"kind": kind, "id": iid, "lane": lane}.get(m.group(1), m.group(0)),
                                      b["lane"]):
            return lane
    if head == pm.PLACEHOLDER.sub(lambda m: {"kind": kind, "id": iid}.get(m.group(1), m.group(0)), b["work"]):
        return "prd" if role == "meta" else "spec"
    return None


def prs(iid: str, kind: str, item: str, roles: dict[str, str], repos: list[str], cwd: Path) -> tuple[list, str]:
    """(the item's non-task pull requests as Project items, why the forge was not read or '')."""
    c = pm.contract()
    out = []
    mention = re.compile(rf"^item:\s*{re.escape(item)}\s*$", re.M)
    for repo in repos:
        r = forge.gh("pr", "list", "-R", repo, "--state", "all", "--limit", "200", "--json",
                     "number,url,headRefName,baseRefName,state,body", cwd=cwd)
        if r is None or r.returncode != 0:
            return [], forge.unread() or f"gh could not list {repo}'s pull requests ({(r.stderr if r else '').strip()})"
        for p in json.loads(r.stdout or "[]"):
            if not mention.search(p.get("body") or ""):
                continue
            gate = gate_of(p["headRefName"], p["baseRefName"], kind, iid, roles.get(repo.split("/")[-1], ""))
            if gate:
                out.append({"repo": repo, "number": p["number"], "url": p["url"], "gate": gate,
                            "Lane": lane_of(c, gate), "Status": STATUS.get(p["state"], "in-progress")})
    return out, ""


def deps(plan: dict, issues: dict[str, str], apply: bool, cwd: Path) -> tuple[list[str], str]:
    """(one line per dependency: ADD, ADDED, HAVE or ORDER-ONLY; why the forge was not read or '')."""
    lines: list[str] = []
    ids: dict[str, int] = {}
    ordered = {t["key"] for t in plan.get("tickets") or [] if (t.get("fields") or {}).get("Order") is not None}

    def ref(key: str) -> tuple[str, str]:
        repo, _, n = issues[key].partition("#")
        return repo, n

    def rest_id(key: str) -> int | None:
        if key not in ids:
            repo, n = ref(key)
            r = forge.gh("api", f"repos/{repo}/issues/{n}", "--jq", ".id", cwd=cwd)
            if r is None or r.returncode != 0:
                return None
            ids[key] = int(r.stdout.strip())
        return ids[key]

    for t in plan.get("tickets") or []:
        if not t.get("blocked_by"):
            continue
        missing = [k for k in [t["key"], *t["blocked_by"]] if k not in issues]
        if missing:
            raise ValueError(f"no-issue: {', '.join(missing)} has no issue in the issues file — sync the tickets "
                             f"first")
        repo, n = ref(t["key"])
        r = forge.gh("api", f"repos/{repo}/issues/{n}/dependencies/blocked_by", "--jq", "[.[].id]", cwd=cwd)
        if r is None:
            return [], forge.unread() or "gh is not available"
        have = set(json.loads(r.stdout or "[]")) if r.returncode == 0 else set()
        for b in t["blocked_by"]:
            bid = rest_id(b)
            if bid in have:
                lines.append(f"HAVE  {t['key']} blocked by {b}")
                continue
            if not apply:
                lines.append(f"ADD  {t['key']} blocked by {b}")
                continue
            w = forge.gh("api", f"repos/{repo}/issues/{n}/dependencies/blocked_by", "-X", "POST",
                         "-F", f"issue_id={bid}", cwd=cwd) if bid is not None else None
            if w is not None and w.returncode == 0:
                lines.append(f"ADDED  {t['key']} blocked by {b}")
            else:
                why = " ".join(((w.stderr if w else "") or "no issue id").split())[:160]
                lines.append(f"ORDER-ONLY  {t['key']} blocked by {b}: the forge refused the dependency ({why}); "
                             f"the Order field carries the order" if b in ordered else
                             f"BODY-ONLY  {t['key']} blocked by {b}: the forge refused the dependency ({why}); "
                             f"the ticket's body carries it")
    return lines, ""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="prayog board-links", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prs")
    p.add_argument("--id", required=True)
    p.add_argument("--kind", required=True)
    p.add_argument("--item", required=True, help="the item ticket as owner/name#N")
    p.add_argument("--programme", required=True, help="meta's .prayog/programme.json (each repo's role)")
    p.add_argument("--repo", action="append", required=True)
    d = sub.add_parser("deps")
    d.add_argument("--plan", required=True)
    d.add_argument("--issues", required=True)
    d.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv[1:])
    cwd = Path(".").resolve()
    if a.cmd == "prs":
        prog = pm.programme(Path(a.programme).parent.parent)
        roles = {n: str((r or {}).get("role") or "") for n, r in (prog.get("repos") or {}).items()}
        got, unread = prs(a.id, a.kind, a.item, roles, a.repo, cwd)
        if unread:
            print(pm.unchecked_line(unread))
            return pm.UNCHECKED_EXIT
        print(json.dumps(got, indent=2))
        return 0
    plan, why = pm.json_doc(Path(a.plan))
    issues, why2 = pm.json_doc(Path(a.issues))
    if plan is None or issues is None:
        print(f"FAIL  board links\n      bad-input: {why or why2}")
        return 1
    try:
        lines, unread = deps(plan, issues, a.apply, cwd)
    except ValueError as e:
        print(f"FAIL  board links\n      {e}")
        return 1
    if unread:
        print(pm.unchecked_line(unread))
        return pm.UNCHECKED_EXIT
    print("\n".join(lines) or "no blocked-by in the plan")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
