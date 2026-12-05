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
        "nodes": {name: {k: node[k] for k in ("type", "lane", "decider", "merge", "skill", "outcomes", "loop") if k in node}
                  | ({"forge": {k: v for k, v in (node.get("forge") or {}).items()
                                if k in ("action", "apply_labels", "commit_workspace")}} if node.get("forge") else {})
                  for name, node in (workflow.get("nodes") or {}).items()},
        "skill_roles": skill_roles(workflow),
        "item_id": contract["item_id"],
        "drop_points": contract["close"]["drop_points"],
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


def main(argv: list[str]) -> int:
    text = render()
    if argv[1:] == ["--check"]:
        if not LOCK.is_file() or LOCK.read_text(encoding="utf-8") != text:
            print("FAIL  delivery-contract.lock.json is stale; run scripts/gen_contract_lock.py")
            return 1
        print("PASS  delivery-contract.lock.json matches the contract and workflow")
        return 0
    LOCK.write_text(text, encoding="utf-8")
    print(f"wrote {LOCK.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
