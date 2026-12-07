#!/usr/bin/env python3
"""Check one workflow step or gate — the same check for a person and a walker.

Usage: check.py <step-or-gate> <id> [--repo DIR] [--ref SHA] [--json]

  <step-or-gate>  a workflow node that names a validator (workflow.yaml
                  `validator:`), e.g. write-outline, write-spec, review-spec,
                  prd, spec
  <id>            the work item id
  --repo DIR      the repo the step works in (default: .) — the meta repo for
                  pm steps and the prd gate, the service repo for spec steps
                  and the spec gate
  --ref SHA       check the repo as it was at that commit (a gate re-run after
                  its drop: the attestation's facts-head)
  --json          print the result as JSON (schema_version 1) instead of text

The contract decides which validator judges the node (`validator`) and which
artifact it reads (`handoff_from`); this script only looks them up, runs the
validator and renders its one result — as text for people, as JSON for
walkers. Both renderings come from the same run, so they never disagree.

A gate is checked as its walk record (walk_check), which runs the gate script
and the lane's validators, plus the gate's drop paths and accepted risks.

JSON (schema_version 1):
  {schema_version, node, kind: step|gate, id, validator, verdict: PASS|FAIL,
   findings: [{code, message}], outcome, handoff: {path, artifact} | null,
   next: [lines], drop: [paths], accepted_risks: [lines]}

Exit 0 on PASS, 1 on FAIL, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

import importlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SCHEMA_VERSION = 1
# the artifacts a gate signs — each must be stamped for the repo it is in
GATE_ARTIFACTS = {"prd": ["docs/prd/{id}.md"],
                  "spec": ["docs/grounding/{id}/report.md", "docs/spec/{id}/spec.md",
                           "docs/spec/{id}/test-cases.md", "docs/spec/{id}/review.md"]}


def _finding(e: str) -> dict:
    code = re.match(r"([a-z][a-z0-9-]*):", e)
    return {"code": code.group(1) if code else "finding", "message": e}


def _artifact_path(repo: Path, art: str, iid: str) -> Path | None:
    pattern = str(pm.contract()["artifacts"][art]["path"]).replace("{id}", iid)
    if "{n}" in pattern:  # a candidate: the latest one
        found = sorted(repo.glob(pattern.replace("{n}", "*")),
                       key=lambda p: int(p.stem) if p.stem.isdigit() else -1)
        return found[-1] if found else None
    return repo / pattern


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


def check_step(node: str, iid: str, repo: Path) -> dict:
    c = pm.contract()
    n = c["nodes"][node]
    mod = importlib.import_module(Path(n["validator"]).stem)
    hf = n.get("handoff_from")
    arts = list(hf.values()) if isinstance(hf, dict) else [hf]
    # a step with several handoff artifacts (write-prd): the live one once it exists
    path = None
    for art in sorted(set(arts), key=lambda a: 0 if c["artifacts"][a].get("drop-at") == "closure" else 1):
        p = _artifact_path(repo, art, iid)
        if p is not None and p.is_file():
            path = p
            break
    res = {"node": node, "kind": "step", "id": iid, "validator": n["validator"]}
    if path is None:
        dropped = sorted({c["artifacts"][a].get("drop-at") for a in arts if c["artifacts"][a].get("drop-at")})
        hint = (f" — if the {', '.join(dropped)} gate already dropped it (by design), check the step at a commit "
                f"before the drop: --ref <sha>") if dropped else ""
        return res | {"verdict": "FAIL", "outcome": None, "handoff": None, "next": [], "drop": [],
                      "accepted_risks": [], "findings": [_finding(
                          f"missing-artifact: no {' / '.join(sorted(set(arts)))} for {iid} in {repo}{hint}")]}
    errs = mod.lint(path) + _wrong_repo(path, repo)
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    outcome = (m.get("handoff") or {}).get("outcome")
    lines = mod.after_pass(path) if not errs else []
    art = pm.handoff_artifact(node, str(outcome or ""))
    return res | {"verdict": "FAIL" if errs else "PASS", "findings": [_finding(e) for e in errs],
                  "outcome": outcome, "handoff": {"path": str(path.relative_to(repo)) if path.is_relative_to(repo)
                                                  else str(path), "artifact": art} if art else None,
                  "next": [ln for ln in lines if not ln.startswith("Handoff:")], "drop": [], "accepted_risks": []}


def check_gate(node: str, iid: str, repo: Path) -> dict:
    c = pm.contract()
    n = c["nodes"][node]
    import walk_check
    gate_mod = importlib.import_module(Path(n["validator"]).stem)
    root = repo / "docs" if node == "prd" else repo
    w = walk_check.walk(root, iid) if node == "prd" else walk_check.walk_spec(repo, iid)
    findings = list(dict.fromkeys(f for ch in w.get("checks") or [] for f in ch.get("findings") or []))
    refuse, drop = gate_mod.gate(root, iid)
    for rel in GATE_ARTIFACTS.get(node, []):
        p = repo / rel.format(id=iid)
        if p.is_file():
            refuse += _wrong_repo(p, repo)
    drop = [str(Path(d).resolve().relative_to(repo)) + ("/" if str(d).endswith("/") else "")
            if Path(d).is_absolute() and Path(d).resolve().is_relative_to(repo) else str(d) for d in drop]
    findings = list(dict.fromkeys(findings + refuse))
    ok = not findings
    if not ok:  # nothing is dropped from a gate that fails (a signer must not drop a failing package)
        drop = []
    nxt = (c["nodes"][node].get("outcomes") or {}).get("pass")
    return {"node": node, "kind": "gate", "id": iid, "validator": n["validator"],
            "verdict": "PASS" if ok else "FAIL", "findings": [_finding(e) for e in findings],
            "outcome": "pass" if ok else None, "handoff": None,
            "next": [_gate_next(node, n, nxt, iid)] if ok else [],
            "drop": drop, "accepted_risks": gate_mod.accepted_risks(root, iid)}


def _gate_next(node: str, n: dict, nxt: str | None, iid: str) -> str:
    """sign-gate § Drop, then sign — and the board where the gate carries it."""
    steps = ["commit the drop", f"check.py {node} {iid} --ref <this head>",
             f"sign on the new head ({n.get('decider')}; attest.py prints the attestation)"]
    if (n.get("forge") or {}).get("sync_board"):
        steps.append(f"/sync-board {iid}")
    if nxt:
        steps.append(f"/{nxt} {iid}")
    return "Next: " + " → ".join(steps)


def render_text(r: dict) -> str:
    out = [f"{r['verdict']}  {r['node']} {r['id']}  ({r['validator']})"]
    out += [f"      {f['message']}" for f in r["findings"]]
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


def check(node: str, iid: str, repo: Path) -> dict:
    n = pm.contract()["nodes"].get(node) or {}
    if not n.get("validator"):
        raise KeyError(node)
    repo = repo.resolve()
    r = check_gate(node, iid, repo) if n.get("type") == "gate" else check_step(node, iid, repo)
    r["findings"] = [f | {"message": _relative(f["message"], repo)} for f in r["findings"]]
    r["drop"] = [_relative(str(d), repo) for d in r["drop"]]
    r["accepted_risks"] = [_relative(x, repo) for x in r["accepted_risks"]]
    return {"schema_version": SCHEMA_VERSION} | r


def main(argv: list[str]) -> int:
    args = argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    opts = {}
    for flag in ("--repo", "--ref"):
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
        r = check(node, iid, repo)
    except KeyError:
        names = sorted(k for k, v in pm.contract()["nodes"].items() if v.get("validator"))
        print(f"no validator for {node!r} — one of: {', '.join(names)}")
        return 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps(r, indent=2, ensure_ascii=False) if as_json else render_text(r))
    return 0 if r["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
