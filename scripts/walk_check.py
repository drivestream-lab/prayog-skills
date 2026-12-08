#!/usr/bin/env python3
"""Check the walk to one gate from the files alone, and print the walk record.

Usage: walk_check.py <gate> <id> [--repo DIR] [--kind KIND] [--task TSK-…] [--wave N] [--json]

--task names the task on a branch that is not the task's own (on feature/{id}
several task records exist: without it the walk is `ambiguous-task`); --wave
names the wave the same way. An optional gate the repo does not have (the wave
gate under wave_signoff none or label) is reported n/a, not a failure.

The walk is derived from the item's kind path (contract `kind_graphs`): the
steps since the previous gate, up to <gate>. No chat transcript is needed, so
the check is independent of how the walk was run. --repo is the repo the
gate's pull request lives in (default: .); the kind is the `kind:` stamp on
the item's artifacts, or --kind (an unstamped item without --kind is refused).

Each step that names a validator and whose handoff artifact exists is
checked (the walk as far as it has got). Once the last step is reached and
every artifact the gate signs exists, the walk is at the gate: each step is
checked in the gate's walk (`lint(path, gate=…)` where the validator takes
it) and the gate itself is checked as check.py does (its script, signed
artifacts, repo role and drops).

The record is what the reached steps' validators add (`record(path, item,
repo, checks)`), e.g. questions and rounds, candidates, the promote
decision, waves and tasks, the review loop, and where the lane stands.

It prints the record (nothing is written); keep it by saving the output.
Markdown by default, JSON with --json. Exit 0 when every check passes, 1
otherwise. Stdlib only.
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import prayog_manifest as pm  # noqa: E402


def walk(gate: str, item: str, repo: Path, kind: str | None = None, at: dict | None = None) -> dict:
    repo = repo.resolve()
    kind, bad = pm.resolve_kind(repo, item, kind)
    if bad:
        return {"item": item, "kind": kind, "gate": gate, "phase": "not started", "pass": False,
                "checks": [{"check": "kind", "pass": False, "findings": bad}], "record": {},
                "next": f"walk_check.py {gate} {item} --kind <kind>"}
    nodes = pm.contract()["nodes"]
    steps = [s for s in pm.walk_steps(kind, gate) if (nodes.get(s) or {}).get("validator")]
    found = {s: check.handoff_path(s, item, repo, at) for s in steps}
    reached = [(s, found[s][0]) for s in steps if found[s][0] is not None]
    problems = [found[s][2] for s in steps if found[s][2]]
    signs = pm.gates()[gate].get("signs") or []
    signed = all(pm.artifact_files(a, item, repo) or not pm.item_scoped(a) for a in signs)
    # a gate-only walk (no validated step since the previous gate, e.g. integrate after the last wave
    # gate) is at its gate once the artifacts it signs exist; the gate's own checks are the walk
    at_gate = signed and (not steps or (bool(reached) and reached[-1][0] == steps[-1]))
    checks: list[dict] = [{"check": "instance", "pass": False, "findings": problems}] if problems else []
    for step, _ in reached:
        r = check.check_step(step, item, repo, gate if at_gate else None, at)
        checks.append({"check": Path(nodes[step]["validator"]).stem, "pass": r["verdict"] == "PASS",
                       "findings": [f["message"] for f in r["findings"]]})
    off = optional_off(gate, repo)
    if at_gate and off:
        checks.append({"check": Path(pm.gates()[gate].get("script") or f"{gate} gate").stem, "gate": True,
                       "pass": True, "na": True, "findings": [off]})
    elif at_gate:
        refuse = check.gate_refusals(gate, item, kind, repo, walk=False, at=at)[0]
        checks.append({"check": Path(pm.gates()[gate].get("script") or f"{gate} gate").stem, "gate": True,
                       "pass": not refuse, "findings": refuse})
    if not steps and not at_gate:
        checks.append({"check": "files", "pass": False, "findings": [
            f"no walk to the {gate} gate for {item} under {repo}: the walk is the gate alone (no validated step "
            f"since the previous gate) and {', '.join(signs)} (what it signs) is missing"]})
    elif not reached and not problems and steps:
        checks.append({"check": "files", "pass": False, "findings": [
            f"no walk to the {gate} gate for {item} under {repo}: none of {', '.join(steps)} has its artifact"]})
    record: dict = {"walk": f"gate only: no validated step since the previous gate; the {gate} gate checks "
                            f"{', '.join(signs) or 'its rules'}"} if not steps else {}
    for step, path in reached:
        mod = importlib.import_module(Path(nodes[step]["validator"]).stem)
        if hasattr(mod, "record"):
            record |= mod.record(path, item, repo, checks)
    return {"item": item, "kind": kind, "gate": gate,
            "phase": f"at the {gate} gate" if at_gate else (reached[-1][0] if reached else "not started"),
            "pass": all(c["pass"] for c in checks), "checks": checks, "record": record}


def optional_off(gate: str, repo: Path) -> str | None:
    """Why an optional gate (`optional_by`, e.g. the wave gate by wave_signoff) does not exist in this repo,
    or None: the repo's setting (policy.json, else the contract default) does not name the gate."""
    key = pm.gates()[gate].get("optional_by")
    if not key:
        return None
    import closeout_lint
    val = closeout_lint.policy(repo).get(key) or pm.contract()[key].get("default")
    if pm.contract()[key].get(val) == gate:
        return None
    return f"n/a: no {gate} gate ({key} {val}) — nothing to sign; the walk itself is checked above"


def _cell(v) -> str:
    if isinstance(v, dict):
        return ", ".join(f"{k} {_cell(x)}" for k, x in v.items()) or "—"
    if isinstance(v, list):
        return "; ".join(map(str, v)) or "—"
    return "—" if v is None else str(v)


def markdown(w: dict) -> str:
    out = [f"# Walk check — {w['item']} to the {w['gate']} gate ({w['kind']}; {w['phase']}): "
           f"{'PASS' if w['pass'] else 'FAIL'}", "", "| Check | Result |", "|---|---|"]
    out += [f"| {c['check']} | {'; '.join(c['findings']) if c.get('na') else 'PASS' if c['pass'] else 'FAIL — ' + '; '.join(c['findings'])} |"
            for c in w["checks"]]
    rec = {k: v for k, v in w["record"].items() if k not in ("state", "unblock")}
    if rec:
        out += ["", "| Walk | |", "|---|---|"] + [f"| {k.replace('_', ' ')} | {_cell(v)} |" for k, v in rec.items()]
    for k in ("state", "unblock"):
        if w["record"].get(k):
            out += ["", f"**{k.capitalize()}:** {w['record'][k]}"]
    if w.get("next"):
        out += ["", f"Next: {w['next']}"]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--repo", "--kind", *check.INSTANCE_FLAGS):
            opts[a] = next(it, "")
        elif a != "--json":
            args.append(a)
    if len(args) != 2 or args[0] not in pm.gates():
        print(__doc__)
        return 2
    w = walk(args[0], args[1], Path(opts.get("--repo", ".")), opts.get("--kind"),
             {f[2:]: opts[f] for f in check.INSTANCE_FLAGS if opts.get(f)})
    print(json.dumps(w, indent=2) if "--json" in argv else markdown(w))
    return 0 if w["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
