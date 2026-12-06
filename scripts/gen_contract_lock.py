#!/usr/bin/env python3
"""Generate delivery-contract.lock.json from delivery-contract.yaml, workflow.yaml
and the profile layouts (profiles/*.yaml).

Runtime validators run with a stdlib-only Python in programme repos and cannot
read YAML, so they read this lock. Maintainers regenerate it after a contract
or workflow change; prove_contract fails when it is stale.

Usage: gen_contract_lock.py [--check]   (needs PyYAML, e.g. .venv/bin/python)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "delivery-contract.lock.json"


def build() -> dict:
    contract = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8"))
    workflow = yaml.safe_load((ROOT / contract.get("workflow", "workflow.yaml")).read_text(encoding="utf-8"))
    skills = {}
    for lane, spec in contract["lanes"].items():
        for name in spec["skills"]:
            skills[name] = {"lane": lane, "outcomes": {}}
    for name, node in (workflow.get("nodes") or {}).items():
        if node.get("type") == "skill":
            skills.setdefault(name, {"lane": node.get("lane"), "outcomes": {}})
            skills[name]["outcomes"] = dict(node.get("outcomes") or {})

    def steps(graph):
        for b in graph or []:
            yield b
            for key in ("graph", "body", "steps", "branches"):
                inner = b.get(key)
                if isinstance(inner, list):
                    yield from steps(inner)
                elif isinstance(inner, dict):
                    for v in inner.values():
                        yield from steps(v if isinstance(v, list) else [v])
    for kind in (workflow.get("kinds") or {}).values():
        for b in steps((kind or {}).get("graph")):
            if isinstance(b, dict) and b.get("skill") in skills and b.get("produces"):
                have = skills[b["skill"]].setdefault("produces", [])
                have += [x for x in b["produces"] if x not in have]
    return {
        "contract": f"{contract['id']}/v{contract['version']}",
        "generated_from": ["delivery-contract.yaml", contract.get("workflow", "workflow.yaml")],
        "lanes": contract["lanes"],
        "decision_kinds": contract["decision_kinds"],
        "manifest": contract["manifest"],
        "handoff": contract["handoff"],
        "stamp_fields": contract["stamp"]["fields"],
        "question_fields": contract["records"]["question"]["fields"],
        "skills": dict(sorted(skills.items())),
        "artifacts": {k: {"path": v["path"], "lifecycle": v["lifecycle"], "drop-at": v.get("drop-at")}
                      for k, v in contract["artifacts"].items()},
        "profiles": {p.stem: (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("layout") or {}
                     for p in sorted((ROOT / "profiles").glob("*.yaml"))},
        "nodes": {name: {k: node[k] for k in ("type", "lane", "decider", "merge", "skill", "outcomes", "loop", "blocking", "handoff_from", "validator") if k in node}
                  | ({"forge": {k: v for k, v in (node.get("forge") or {}).items()
                                if k in ("action", "apply_labels", "revise_labels", "requires", "commit_workspace", "sync_board")}} if node.get("forge") else {})
                  for name, node in (workflow.get("nodes") or {}).items()},
        "skill_roles": skill_roles(workflow),
        "item_id": contract["item_id"],
        "ids": contract["ids"],
        "drop_points": contract["close"]["drop_points"],
        "repo_roles": contract["repo_roles"],
        "deciders": contract["roles"]["deciders"],
        "enforcement_profiles": contract["enforcement_profiles"],
        "branches": contract["branches"],
        "repo_layout": contract["repo_layout"],
        "reviewers": contract["github"]["reviewers"],
        "rulesets": contract["github"]["rulesets"],
        "reviewer_met_by": contract["github"]["reviewer_met_by"],
        "decision_kinds_lanes": {k: v["lane"] for k, v in contract["decision_kinds"].items()},
        "forge_actions": contract["forge_actions"],
        "kinds": contract["kinds"],
        "attributes": contract["attributes"],
        "labels": contract["github"]["labels"],
        "board": contract["board"],
        "review_roles": contract["github"]["review_roles"],
    }


def skill_roles(workflow: dict) -> dict[str, str]:
    """The role each skill runs as, from the initiative graph (first role seen)."""
    roles: dict[str, str] = {}
    for kind in (workflow.get("kinds") or {}).values():
        for step in (kind or {}).get("graph") or []:
            if isinstance(step, dict) and step.get("skill") and step.get("role"):
                roles.setdefault(step["skill"], step["role"])
    return dict(sorted(roles.items()))


def render() -> str:
    return json.dumps(build(), indent=2, sort_keys=False) + "\n"


IDS_DOC = ROOT / "references" / "ids.md"


def render_ids() -> str:
    """references/ids.md: the v3 id registry as a reading aid (generated; edit the contract)."""
    ids = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8"))["ids"]
    out = ["# Ids (v3)", "",
           "Generated from `delivery-contract.yaml` `ids` by `scripts/gen_contract_lock.py` — edit the contract,",
           "not this file. Validators build every id pattern from the same block.", "",
           "## Artifact ids — three letters, a hyphen, two digits", "",
           "| Id | Name | Namespace | Minted by | Lives in |", "|---|---|---|---|---|"]
    for prefix, a in ids["artifact"].items():
        shape = a.get("format", "{prefix}-{nn}").replace("{prefix}", prefix)
        out.append(f"| `{shape}` | {a['name']} | {a['namespace']} | `/{a['minted_by']}` | {a['lives_in']} |")
    q = ids["question"]
    out += ["", "## Questions", "", f"`{q['format']}` — {q['name']}; ids run on across rounds.", "",
            "## Check and rubric rows", "", "| Rows | Name | Skill |", "|---|---|---|"]
    for k, c in ids["checks"].items():
        out.append(f"| {c['rows'][0]}–{c['rows'][-1]} | {c['name']} | `/{c['skill']}` |")
    f = ids["file"]["adr"]
    out += ["", "## Files", "", f"`{f['format']}` — {f['name']}.", "",
            "In anything a person reads, an id carries its name the first time it appears:",
            "`CTR-03 (contract: …)` or `contract CTR-03`.", ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    text, ids = render(), render_ids()
    if argv[1:] == ["--check"]:
        stale = [p.name for p, t in ((LOCK, text), (IDS_DOC, ids))
                 if not p.is_file() or p.read_text(encoding="utf-8") != t]
        if stale:
            print(f"FAIL  {', '.join(stale)} stale; run scripts/gen_contract_lock.py")
            return 1
        print("PASS  delivery-contract.lock.json and references/ids.md match the contract and workflow")
        return 0
    LOCK.write_text(text, encoding="utf-8")
    IDS_DOC.write_text(ids, encoding="utf-8")
    print(f"wrote {LOCK.name} and references/{IDS_DOC.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
