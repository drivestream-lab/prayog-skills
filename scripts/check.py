#!/usr/bin/env python3
"""Check one workflow step or gate — the same check for a person and a walker.

Usage: check.py <step-or-gate> <id> [--repo DIR] [--ref SHA] [--kind KIND] [--json]

  <step-or-gate>  a workflow node that names a validator (workflow.yaml
                  `validator:`), or any contract gate (`gates:`)
  <id>            the work item id
  --repo DIR      the repo the step works in (default: .); a gate runs in the
                  repo its `repo_role` names
  --ref SHA       check the repo as it was at that commit (a gate re-run after
                  its drop: the attestation's facts-head)
  --kind KIND     the item's kind (default: the `kind:` stamp on its
                  artifacts; an unstamped item without --kind is refused
                  as unknown-kind)
  --json          print the result as JSON (schema_version 1) instead of text

The contract decides which validator judges the node (`validator`) and which
artifact it reads (`handoff_from`); this script only looks them up, runs the
validator and renders its one result — as text for people, as JSON for
walkers. Both renderings come from the same run, so they never disagree.

A gate is checked from its contract declaration alone (references/gate-script.md):
the item's kind path, the gate's repo role, the walk (the steps since the
previous gate, each by its validator), the gate script's refusals, the signed
artifacts and their stamps, and the drop paths derived from `drop-at` — each
confined to its artifact's declared folder. No gate name is written here.

JSON (schema_version 1):
  {schema_version, node, kind: step|gate, id, validator, verdict: PASS|FAIL,
   findings: [{code, message}], outcome, handoff: {path, artifact} | null,
   next: [lines], drop: [paths], accepted_risks: [lines]}

Exit 0 on PASS, 1 on FAIL, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

import importlib
import inspect
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prayog_manifest as pm  # noqa: E402

SCHEMA_VERSION = 1


def _finding(e: str) -> dict:
    code = re.match(r"([a-z][a-z0-9-]*):", e)
    return {"code": code.group(1) if code else "finding", "message": e}


def _wrong_repo(path: Path, repo: Path) -> list[str]:
    """The artifact's stamp names the repo it is in (a package copied from another repo is not)."""
    import subprocess
    stamped = pm.frontmatter(path.read_text(encoding="utf-8")).get("repo", "")
    top = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True).stdout.strip()
    if not top or Path(top).resolve() != repo.resolve():  # a folder inside another repo (a fixture)
        return []
    url = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"],
                         capture_output=True, text=True).stdout.strip()
    here = re.sub(r"\.git$", "", re.sub(r"^.*github\.com[:/]", "", url))
    if stamped and here and stamped != here:
        return [f"wrong-repo: {path.name} is stamped for {stamped}, but this repo is {here}"]
    return []


def handoff_path(node: str, iid: str, repo: Path) -> tuple[Path | None, list[str]]:
    """The step's handoff artifact: the live one over a candidate ({n}: the latest candidate)."""
    c = pm.contract()
    hf = c["nodes"][node].get("handoff_from")
    arts = sorted(set(hf.values()) if isinstance(hf, dict) else {hf},
                  key=lambda a: "{n}" in str(c["artifacts"][a]["path"]))
    for art in arts:
        found = pm.artifact_files(art, iid, repo)
        if found:
            return repo / found[-1], arts
    return None, arts


def _lint(mod, path: Path, gate: str | None) -> list[str]:
    """A validator whose lint takes `gate` is told which gate's walk it is checked in."""
    return mod.lint(path, gate=gate) if gate and "gate" in inspect.signature(mod.lint).parameters else mod.lint(path)


def check_step(node: str, iid: str, repo: Path, gate: str | None = None) -> dict:
    c = pm.contract()
    n = c["nodes"][node]
    res = {"node": node, "kind": "step", "id": iid, "validator": n["validator"]}
    empty = {"outcome": None, "handoff": None, "next": [], "drop": [], "accepted_risks": []}
    if not (HERE / n["validator"]).is_file():
        return res | empty | {"verdict": "FAIL", "findings": [_finding(
            f"missing-validator: {node} names {n['validator']}, which is not in prayog-skills/scripts/")]}
    mod = importlib.import_module(Path(n["validator"]).stem)
    path, arts = handoff_path(node, iid, repo)
    if path is None:
        dropped = sorted({c["artifacts"][a].get("drop-at") for a in arts if c["artifacts"][a].get("drop-at")})
        hint = (f" — if the {', '.join(dropped)} gate already dropped it (by design), check the step at a commit "
                f"before the drop: --ref <sha>") if dropped else ""
        return res | empty | {"verdict": "FAIL", "findings": [_finding(
            f"missing-artifact: no {' / '.join(arts)} for {iid} in {repo.name}{hint}")]}
    errs = _lint(mod, path, gate) + _wrong_repo(path, repo)
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    outcome = (m.get("handoff") or {}).get("outcome")
    lines = mod.after_pass(path) if not errs and hasattr(mod, "after_pass") else []
    art = pm.handoff_artifact(node, str(outcome or ""))
    return res | empty | {"verdict": "FAIL" if errs else "PASS", "findings": [_finding(e) for e in errs],
                          "outcome": outcome, "handoff": {"path": path.relative_to(repo).as_posix(), "artifact": art}
                          if art else None, "next": [ln for ln in lines if not ln.startswith("Handoff:")]}


def walk_findings(gate: str, iid: str, kind: str, repo: Path) -> list[str]:
    """The walk a gate checks: every step on the kind path since the previous gate that names a validator."""
    nodes = pm.contract()["nodes"]
    out: list[str] = []
    for step in pm.walk_steps(kind, gate):
        if (nodes.get(step) or {}).get("validator"):
            out += [f["message"] for f in check_step(step, iid, repo, gate)["findings"]]
    return out


def gate_refusals(gate: str, iid: str, kind: str, repo: Path,
                  walk: bool = True) -> tuple[list[str], list[str], list[str]]:
    """(refusals, drops, accepted risks) of a gate, from its contract declaration (walk_check runs
    the walk's steps itself: walk=False)."""
    g = pm.gates()[gate]
    if not pm.item_id_ok(iid):
        return [f"bad-item-id: {iid!r} does not match the contract's item_id"], [], []
    path = pm.kind_path(kind)
    if gate not in path:
        return [f"gate-not-on-path: the {kind} path has no {gate} gate ({' → '.join(path)})"], [], []
    refuse: list[str] = []
    role, want = pm.repo_role(repo), g.get("repo_role", "any")
    if want != "any" and role and role != want:
        refuse.append(f"wrong-repo: the {gate} gate runs in a {want} repo; {repo.name} is a {role} repo "
                      f"(run it there: --repo <the {want} repo>)")
    steps = walk_findings(gate, iid, kind, repo) if walk else []
    mod = pm.gate_script(gate)
    own = mod.gate(iid, kind, repo, gate) if mod else []
    refuse += [f for f in steps if not any(r.endswith(": " + f) for r in own)] + own
    signed = pm.signed_paths(gate, iid, repo)
    for a in g.get("signs") or []:
        if pm.item_scoped(a) and not pm.artifact_files(a, iid, repo) and \
                not any(pm.confined(repo, a, iid, p) for p in signed):
            refuse.append(f"missing-artifact: the {gate} gate signs {a} "
                          f"({pm.contract()['artifacts'][a]['path'].replace('{id}', iid)}), which is missing")
    drops, unconfined = pm.gate_drops(gate, iid, kind, repo)
    refuse += unconfined
    for rel in signed + [d for d in drops if not d.endswith("/")]:
        p = repo / rel
        if p.is_file() and p.suffix == ".md":
            refuse += _wrong_repo(p, repo)
    risks = mod.accepted_risks(iid, kind, repo, gate) if mod and hasattr(mod, "accepted_risks") else []
    return list(dict.fromkeys(refuse)), drops, risks


def check_gate(node: str, iid: str, repo: Path, kind: str | None, bad_kind: list[str]) -> dict:
    n = pm.contract()["nodes"][node]
    refuse, drop, risks = (bad_kind, [], []) if bad_kind else gate_refusals(node, iid, kind, repo)
    ok = not refuse
    nxt = (n.get("outcomes") or {}).get("pass")
    return {"node": node, "kind": "gate", "id": iid, "validator": pm.gates()[node].get("script") or "",
            "verdict": "PASS" if ok else "FAIL", "findings": [_finding(e) for e in refuse],
            "outcome": "pass" if ok else None, "handoff": None,
            "next": [_gate_next(node, n, nxt, iid, kind)] if ok else [],
            "drop": drop if ok else [],  # nothing is dropped from a gate that fails
            "accepted_risks": risks}


def _gate_next(node: str, n: dict, nxt: str | None, iid: str, kind: str) -> str:
    """sign-gate § Drop, then sign — and the board where the gate carries it."""
    steps = ["commit the drop", f"check.py {node} {iid} --ref <this head>",
             f"sign on the new head ({pm.gate_decider(node, kind)}; attest.py prints the attestation)"]
    if (n.get("forge") or {}).get("sync_board"):
        steps.append(f"/sync-board {iid}")
    if nxt and nxt in pm.kind_path(kind):
        steps.append(f"/{nxt} {iid}")
    return "Next: " + " → ".join(steps)


def render_text(r: dict) -> str:
    out = [f"{r['verdict']}  {r['node']} {r['id']}  ({r['validator']})"]
    out += [f"      {f['message']}" for f in r["findings"]]
    if any(f["code"] == "unknown-kind" for f in r["findings"]):
        out += ["", f"Next: check.py {r['node']} {r['id']} --kind <kind>"]
    out += [f"drop: {d}" for d in r["drop"]]
    out += [f"ACCEPTED RISK  {a} — signing this gate accepts it" for a in r["accepted_risks"]]
    if r["next"] or r["handoff"]:
        out.append("")
        out += r["next"]
        if r["handoff"]:
            out.append(f"Handoff: {r['handoff']['path']} (manifest; {r['handoff']['artifact']})")
    return "\n".join(out)


def _relative(text: str, repo: Path) -> str:
    """Paths inside the repo are shown relative to it (also through /private on macOS)."""
    for root in {str(repo), str(repo.resolve()), str(repo.resolve()).removeprefix("/private")}:
        text = text.replace(root.rstrip("/") + "/", "")
    return text


def check(node: str, iid: str, repo: Path, kind: str | None = None) -> dict:
    repo = repo.resolve()
    if node in pm.gates():
        k, bad = pm.resolve_kind(repo, iid, kind)
        r = check_gate(node, iid, repo, k, bad)
    elif (pm.contract()["nodes"].get(node) or {}).get("validator"):
        r = check_step(node, iid, repo)
    else:
        raise KeyError(node)
    r["findings"] = [f | {"message": _relative(f["message"], repo)} for f in r["findings"]]
    r["drop"] = [_relative(str(d), repo) for d in r["drop"]]
    r["accepted_risks"] = [_relative(x, repo) for x in r["accepted_risks"]]
    return {"schema_version": SCHEMA_VERSION} | r


def main(argv: list[str]) -> int:
    args = argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    opts = {}
    for flag in ("--repo", "--ref", "--kind"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            args = args[:i] + args[i + 2:]
    if len(args) != 2:
        print(__doc__)
        return 2
    node, iid = args
    repo = Path(opts.get("--repo", ".")).resolve()
    tmp = None
    try:
        if opts.get("--ref"):
            repo, tmp = pm.tree_at(repo, opts["--ref"])
        r = check(node, iid, repo, opts.get("--kind"))
    except KeyError:
        names = sorted({k for k, v in pm.contract()["nodes"].items() if v.get("validator")} | set(pm.gates()))
        print(f"no validator for {node!r} — one of: {', '.join(names)}")
        return 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps(r, indent=2, ensure_ascii=False) if as_json else render_text(r))
    return 0 if r["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
