#!/usr/bin/env python3
"""Slice 2 oracle: golden evals for walking-skeleton skills, plus #47 mapping note."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("FAIL  PyYAML is required for prove_evals.py")
    sys.exit(1)

from prove_contract import EXPECTED_SKILLS, PENDING, load_yaml

ROOT = Path(__file__).resolve().parent.parent
MAPPING = ROOT / "reports" / "v3-skill-mapping.yaml"
ADVERSARIAL_REQUIRED = (
    "sign-gate",
    "write-tests",
    "build-task",
    "review-change",
    "triage-item",
    "write-prd",
    "run-readiness",
    "ground-prd",
    "write-spec",
)
ALLOWED_PROP_KINDS = {
    "artifact-path",
    "stamp-field",
    "section",
    "refuses",
    "decision",
    "schema",
}
STAMP_SKILL = "skill"
STAMP_CONTRACT = "contract-version"


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)


def skill_dir(name: str) -> Path:
    return ROOT / "skills" / name


def golden_path(name: str) -> Path:
    return skill_dir(name) / "evals" / "golden.yaml"


def workflow_skill_meta(workflow: dict) -> dict[str, dict]:
    """skill -> {produces, role} from initiative graph and nodes."""
    meta: dict[str, dict] = {
        name: {"produces": [], "role": None} for name in EXPECTED_SKILLS
    }
    nodes = workflow.get("nodes") or yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8")).get("steps") or {}
    for name, node in nodes.items():
        if name not in meta or not isinstance(node, dict):
            continue
        produces = [str(item) for item in (node.get("produces") or [])]
        if produces:
            meta[name]["produces"] = produces

    def walk(items: object) -> None:
        if isinstance(items, dict):
            skill = items.get("skill")
            if isinstance(skill, str) and skill in meta:
                role = items.get("role")
                if isinstance(role, str):
                    meta[skill]["role"] = role
                produces = items.get("produces")
                if produces and not meta[skill]["produces"]:
                    meta[skill]["produces"] = [str(item) for item in produces]
            walk(items.get("body"))
            walk(items.get("graph"))
        elif isinstance(items, list):
            for item in items:
                walk(item)

    kinds = workflow.get("kinds") or {}
    for kind_body in kinds.values():
        if isinstance(kind_body, dict):
            walk(kind_body.get("graph"))
    return meta


def prove_golden(
    name: str,
    contract: dict,
    skill_meta: dict[str, dict],
    errors: list[str],
) -> None:
    path = golden_path(name)
    if not path.is_file():
        fail(f"{name}: missing {path.relative_to(ROOT)}", errors)
        return
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        fail(f"{name}: golden.yaml is not a mapping", errors)
        return
    if raw.get("skill") != name:
        fail(f"{name}: golden.skill is {raw.get('skill')!r}", errors)
    if raw.get("type") not in (None, "golden"):
        fail(f"{name}: suite type must be golden this slice", errors)

    expected_produces = list(skill_meta[name]["produces"])
    got_produces = [str(item) for item in (raw.get("produces") or [])]
    if expected_produces and got_produces != expected_produces:
        fail(
            f"{name}: produces {got_produces} != workflow {expected_produces}",
            errors,
        )
    expected_role = skill_meta[name]["role"]
    if expected_role and raw.get("role") != expected_role:
        fail(f"{name}: role {raw.get('role')!r} != graph {expected_role}", errors)

    artifacts = contract.get("artifacts") or {}
    cases = raw.get("cases") or []
    if not isinstance(cases, list) or not cases:
        fail(f"{name}: need at least one golden case", errors)
        return
    for case in cases:
        if not isinstance(case, dict):
            fail(f"{name}: case is not a mapping", errors)
            continue
        cid = case.get("id") or "<no-id>"
        if case.get("type") != "golden":
            fail(f"{name}/{cid}: type must be golden", errors)
        if case.get("grader") != "deterministic":
            fail(f"{name}/{cid}: grader must be deterministic this slice", errors)
        if not case.get("inputs"):
            fail(f"{name}/{cid}: missing inputs", errors)
        props = case.get("required_properties") or []
        if not isinstance(props, list) or not props:
            fail(f"{name}/{cid}: missing required_properties", errors)
            continue
        kinds = []
        artifact_paths: dict[str, str] = {}
        stamp: dict[str, str] = {}
        for prop in props:
            if not isinstance(prop, dict):
                fail(f"{name}/{cid}: property is not a mapping", errors)
                continue
            kind = str(prop.get("kind") or "")
            kinds.append(kind)
            if kind not in ALLOWED_PROP_KINDS:
                fail(f"{name}/{cid}: unknown property kind {kind!r}", errors)
            if kind == "artifact-path":
                artifact_paths[str(prop.get("artifact") or "")] = str(
                    prop.get("path") or ""
                )
            if kind == "stamp-field":
                stamp[str(prop.get("field") or "")] = str(prop.get("equals") or "")
        for artifact in got_produces or expected_produces:
            entry = artifacts.get(artifact) or {}
            contract_path = str(entry.get("path") or "")
            if not contract_path:
                continue
            if artifact_paths.get(artifact) != contract_path:
                fail(
                    f"{name}/{cid}: artifact-path {artifact} "
                    f"{artifact_paths.get(artifact)!r} != {contract_path}",
                    errors,
                )
        if stamp.get(STAMP_SKILL) != name:
            fail(f"{name}/{cid}: stamp.skill must equal {name}", errors)
        if stamp.get(STAMP_CONTRACT) != "3":
            fail(f"{name}/{cid}: stamp.contract-version must be 3", errors)


def prove_adversarial(name: str, errors: list[str]) -> None:
    path = skill_dir(name) / "evals" / "adversarial.yaml"
    if not path.is_file():
        fail(f"{name}: missing {path.relative_to(ROOT)}", errors)
        return
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        fail(f"{name}: adversarial.yaml is not a mapping", errors)
        return
    if raw.get("skill") != name:
        fail(f"{name}: adversarial.skill is {raw.get('skill')!r}", errors)
    cases = raw.get("cases") or []
    if not isinstance(cases, list) or not cases:
        fail(f"{name}: need at least one adversarial case", errors)
        return
    refuses = 0
    for case in cases:
        if not isinstance(case, dict):
            fail(f"{name}: adversarial case is not a mapping", errors)
            continue
        cid = case.get("id") or "<no-id>"
        if case.get("type") != "adversarial":
            fail(f"{name}/{cid}: type must be adversarial", errors)
        if case.get("grader") != "deterministic":
            fail(f"{name}/{cid}: grader must be deterministic", errors)
        props = case.get("required_properties") or []
        if not any(
            isinstance(p, dict) and p.get("kind") == "refuses" for p in props
        ):
            fail(f"{name}/{cid}: adversarial case must refuse something", errors)
        else:
            refuses += 1
    if refuses < 1:
        fail(f"{name}: adversarial suite has no refuses", errors)


def prove_mapping(errors: list[str]) -> None:
    if not MAPPING.is_file():
        fail(f"missing {MAPPING.relative_to(ROOT)}", errors)
        return
    raw = load_yaml(MAPPING)
    if raw.get("provisional") is not True:
        fail("mapping must be marked provisional: true until #52 baseline exists", errors)
    if raw.get("ticket") != 47:
        fail("mapping ticket must be 47", errors)
    if raw.get("eval_ticket") != 52:
        fail("mapping eval_ticket must be 52", errors)
    skills = raw.get("skills") or {}
    if set(skills) != set(EXPECTED_SKILLS):
        fail(
            f"mapping skills mismatch extra={sorted(set(skills) - EXPECTED_SKILLS)} "
            f"missing={sorted(EXPECTED_SKILLS - set(skills))}",
            errors,
        )
    for name, entry in skills.items():
        if not isinstance(entry, dict):
            fail(f"mapping {name} is not a mapping", errors)
            continue
        if not entry.get("job"):
            fail(f"mapping {name} missing job", errors)
        if entry.get("baseline") != "unevaluated":
            fail(f"mapping {name} baseline must be unevaluated this slice", errors)
        sources = entry.get("from") or []
        if not isinstance(sources, list):
            fail(f"mapping {name}.from must be a list", errors)
            continue
        for source in sources:
            if not isinstance(source, dict):
                fail(f"mapping {name}.from item is not a mapping", errors)
                continue
            rel = str(source.get("path") or "")
            if not rel:
                fail(f"mapping {name}.from missing path", errors)
                continue
            if source.get("pin") != "v0.5.6":
                fail(f"mapping {name}: frozen source {rel} must name pin v0.5.6", errors)
            if (ROOT / rel).is_file():
                fail(f"mapping {name}: v0.5.6 source must not remain on this tree: {rel}", errors)


def main() -> int:
    errors: list[str] = []
    contract_path = ROOT / "delivery-contract.yaml"
    workflow_path = ROOT / "workflow.yaml"
    if not contract_path.is_file() or not workflow_path.is_file():
        print("FAIL  contract or workflow missing")
        return 1
    contract = load_yaml(contract_path)
    workflow = load_yaml(workflow_path)
    skill_meta = workflow_skill_meta(workflow)
    for name in sorted(EXPECTED_SKILLS - PENDING["skills"] - PENDING["rewrite"]):
        prove_golden(name, contract, skill_meta, errors)
    for name in ADVERSARIAL_REQUIRED:
        prove_adversarial(name, errors)
    prove_mapping(errors)
    if errors:
        print("FAIL  walking-skeleton golden evals")
        for item in errors:
            print(f"  {item}")
        return 1
    print("PASS  every walking-skeleton skill has skills/{skill}/evals/golden.yaml")
    print("PASS  golden cases match workflow produces and contract paths")
    print("PASS  #47 mapping note is provisional; v0.5.6 sources are off this tree")
    print("PASS  adversarial cases refuse cheats on sign-gate write-prd run-readiness ground-prd write-spec write-tests build-task review-change triage-item")
    return 0


if __name__ == "__main__":
    sys.exit(main())
