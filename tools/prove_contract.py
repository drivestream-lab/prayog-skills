#!/usr/bin/env python3
"""The contract and workflow hold together: lanes, steps, gates, artifacts, ids, branches, labels."""

from __future__ import annotations

import re
import sys
from hashlib import sha256
from pathlib import Path

try:
    import yaml
except ImportError:
    print("FAIL  PyYAML is required for prove_contract.py")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,19}$")
# gates that carry {gate}/approved|revised|stale labels; every gate the workflow names
LABELLED_GATES = ("prd", "spec", "wave", "integrate", "release", "rollout", "closure", "solution", "contract", "plan", "ux")
EXPECTED_GATES = LABELLED_GATES + ("outline", "task", "spike-record")
BRANCH_KINDS = {"work", "feature", "task", "closeout", "integrate", "integration", "lane", "contract_lane"}
FLOWS = {"feature", "shortcut", "shortcut-if-single-task", "none"}
TASK_NEEDS = {"verified", "approval"}
EXPECTED_KINDS = (
    "initiative",
    "harness",
    "enhancement",
    "bug",
    "incident-fix",
    "chore",
    "spike",
    "rollout",
    "data-migration",
    "deprecation",
)
EXPECTED_ATTRS = ("security", "performance", "infrastructure", "docs")
EXPECTED_BLOCKS = ("step", "review", "gate", "parallel", "loop", "stop")
EXPECTED_STAMP = (
    "contract-version",
    "skill",
    "skill-version",
    "kind",
    "repo",
    "role",
    "lane",
    "act",
    "actor",
    "actor-type",
    "model",
)
ALLOWED_LIFECYCLES = ("walk-time", "keep-on-integration", "evidence-off-tree")
# name -> (role, path, lifecycle, drop-at or None)
EXPECTED_ARTIFACTS = {
    "outline": ("meta", "docs/outline/{id}.md", "walk-time", "prd"),
    "prd": ("meta", "docs/prd/{id}.md", "walk-time", "closure"),
    "prd-candidate": ("meta", "docs/prd/{id}/{n}.md", "walk-time", "prd"),
    "readiness-report": (
        "meta",
        "docs/readiness/{id}/report.md",
        "walk-time",
        "prd",
    ),
    "question-log": (
        "meta",
        "docs/readiness/{id}/questions.md",
        "walk-time",
        "prd",
    ),
    "decision-packet": (
        "meta",
        "docs/readiness/{id}/decisions.md",
        "walk-time",
        "prd",
    ),
    "evaluation": ("meta", "docs/readiness/{id}/evaluation.md", "walk-time", "prd"),
    "grounding-report": (
        "service",
        "docs/grounding/{id}/report.md",
        "walk-time",
        "spec",
    ),
    "grounding-questions": (
        "service",
        "docs/grounding/{id}/questions.md",
        "walk-time",
        "spec",
    ),
    "finding": ("meta", "docs/spike/{id}.md", "walk-time", "closure"),
    "intake-local": ("any", "docs/intake/{id}.md", "keep-on-integration", None),
    "grounding-prd": ("service", "docs/grounding/{id}/prd.md", "walk-time", "spec"),
    "grounding-intake": ("service", "docs/grounding/{id}/intake.md", "walk-time", "spec"),
    "spec-questions": ("service", "docs/spec/{id}/questions.md", "walk-time", "spec"),
    "spec-review": ("service", "docs/spec/{id}/review.md", "walk-time", "spec"),
    "adr": ("service", "{adr_dir}/adr-{nnnn}-{slug}.md", "keep-on-integration", None),
    "test-cases": ("service", "docs/spec/{id}/test-cases.md", "walk-time", "integrate"),
    "spec": ("service", "docs/spec/{id}/spec.md", "walk-time", "integrate"),
    "work-manifest": (
        "service",
        "docs/spec/{id}/manifest.yaml",
        "walk-time",
        "integrate",
    ),
    "migration-plan": (
        "service",
        "docs/migration/{id}.md",
        "walk-time",
        "integrate",
    ),
    "learning-log": (
        "any",
        "docs/records/{id}/learnings.yaml",
        "walk-time",
        "harvest",
    ),
    "task-record": ("service", "docs/spec/{id}/tasks/{task}.md", "walk-time", "integrate"),
    "closeout": ("service", "docs/spec/{id}/closeout/W{wave}.md", "walk-time", "integrate"),
    "intake": ("any", "github-issue", "evidence-off-tree", None),
}
WALK_TIME_ON_DEVELOP_FORBIDDEN = (
    "outline",
    "prd",
    "prd-candidate",
    "readiness-report",
    "question-log",
    "grounding-report",
    "grounding-questions",
    "grounding-intake",
    "spec",
    "work-manifest",
    "tests",
    "learning-log",
)
EXPECTED_RECORD_FIELDS = {
    "brief": ("question", "options", "recommendation", "evidence", "untrusted-marked"),
    "question": (
        "question",
        "scenario",
        "example",
        "recommendation",
        "rests-on",
        "options",
        "raiser",
        "blocks",
        "answer",
        "answered-by",
        "round",
        "applies-to",
        "kind",
    ),
    "stop": ("item", "step", "finding", "next", "mention", "actor", "actor-type", "at", "status"),
    "task-record": ("task", "cases", "files", "commits", "deviations"),
    "closeout": ("repo", "wave", "reqs", "tasks", "risks", "learnings"),
    "learning": (
        "id",
        "source-event",
        "artifact",
        "skill",
        "skill-version",
        "category",
        "evidence",
        "human-artifact",
    ),
}
EXPECTED_SKILLS = {
    "write-outline",
    "write-prd",
    "write-prd-red",
    "run-readiness",
    "evaluate-prd",
    "resolve-decisions",
    "ground-prd",
    "write-spec",
    "write-tests",
    "review-spec",
    "build-task",
    "review-change",
    "close-wave",
    "sign-gate",
    "check-stale",
    "triage-item",
    # rc.9 lanes
    "map-impact",
    "write-solution",
    "review-solution",
    "write-contract",
    "review-contract",
    "plan-build",
    "review-plan",
    "review-wave",
}
KIND_REQUIRED_SKILLS = {
    "enhancement": ("ground-prd", "write-spec", "write-tests", "build-task", "close-wave"),
    "initiative": (
        "write-outline",
        "write-prd",
        "write-prd-red",
        "run-readiness",
        "evaluate-prd",
        "resolve-decisions",
        "ground-prd",
        "write-spec",
        "write-tests",
        "build-task",
        "close-wave",
    ),
    "bug": ("write-tests", "build-task", "close-wave"),
    "chore": ("build-task", "close-wave"),
    "spike": ("triage-item",),
}
# every kind that builds code walks build-task → task PR → close-wave → integrate


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)


def check_name(kind: str, value: str, errors: list[str]) -> None:
    if not NAME_RE.fullmatch(value):
        fail(f"identifier {kind} {value!r} fails naming rule", errors)


def load_yaml(path: Path) -> dict:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{path} is not a mapping")
    return raw


def expected_labels() -> set[str]:
    labels: set[str] = set()
    for gate in LABELLED_GATES:
        for suffix in ("approved", "revised", "stale"):
            labels.add(f"{gate}/{suffix}")
    for kind in EXPECTED_KINDS:
        labels.add(f"kind/{kind}")
    for attr in EXPECTED_ATTRS:
        labels.add(f"attr/{attr}")
    labels |= {"hold", "task/verified", "wave/accepted"}
    return labels


def prove_contract(contract: dict, errors: list[str]) -> None:
    if contract.get("id") != "sdd-delivery":
        fail(f"id is {contract.get('id')!r}, want sdd-delivery", errors)
    if contract.get("version") != 3:
        fail(f"version is {contract.get('version')!r}, want 3", errors)
    if contract.get("workflow") != "workflow.yaml":
        fail("workflow must be workflow.yaml", errors)

    for block in EXPECTED_BLOCKS + ("fork",):
        if block not in (contract.get("blocks") or []):
            fail(f"missing block {block}", errors)

    for gate in EXPECTED_GATES:
        check_name("gate", gate, errors)
        if gate not in (contract.get("gates") or {}):
            fail(f"missing gate {gate}", errors)

    for kind in EXPECTED_KINDS:
        check_name("kind", kind, errors)
        if kind not in (contract.get("kinds") or []):
            fail(f"missing kind {kind}", errors)

    for attr in EXPECTED_ATTRS:
        check_name("attribute", attr, errors)
        if attr not in (contract.get("attributes") or []):
            fail(f"missing attribute {attr}", errors)

    roles = contract.get("roles") or {}
    for group in ("core", "deciders", "optional"):
        for role in roles.get(group) or []:
            check_name("role", role, errors)
    if "housekeeping-decider" not in (roles.get("deciders") or []):
        fail("missing housekeeping-decider", errors)

    stamp = (contract.get("stamp") or {}).get("fields") or []
    if list(stamp) != list(EXPECTED_STAMP):
        fail(f"stamp fields {stamp} != {list(EXPECTED_STAMP)}", errors)
    for field in stamp:
        check_name("stamp-field", field, errors)

    artifacts = contract.get("artifacts") or {}
    for name, (role, path, lifecycle, drop_at) in EXPECTED_ARTIFACTS.items():
        check_name("artifact", name, errors)
        entry = artifacts.get(name) or {}
        if entry.get("role") != role:
            fail(f"artifact {name} role {entry.get('role')!r} != {role}", errors)
        if entry.get("path") != path:
            fail(f"artifact {name} path {entry.get('path')!r} != {path}", errors)
        got_life = entry.get("lifecycle")
        if got_life not in ALLOWED_LIFECYCLES:
            fail(f"artifact {name} lifecycle {got_life!r} not in {ALLOWED_LIFECYCLES}", errors)
        if got_life != lifecycle:
            fail(f"artifact {name} lifecycle {got_life!r} != {lifecycle}", errors)
        if lifecycle == "walk-time":
            if entry.get("drop-at") != drop_at:
                fail(
                    f"artifact {name} drop-at {entry.get('drop-at')!r} != {drop_at}",
                    errors,
                )
        elif entry.get("drop-at"):
            fail(f"artifact {name} is {lifecycle} and must not set drop-at", errors)
        if name in WALK_TIME_ON_DEVELOP_FORBIDDEN and got_life != "walk-time":
            fail(f"artifact {name} must be walk-time so {name} cannot attic develop", errors)

    for name, entry in artifacts.items():
        if not isinstance(entry, dict):
            continue
        life = entry.get("lifecycle")
        if life not in ALLOWED_LIFECYCLES:
            fail(f"artifact {name} missing allowed lifecycle", errors)

    close = contract.get("close") or {}
    if close.get("skill") != "sign-gate":
        fail("close.skill must be sign-gate (no purge command)", errors)
    if close.get("purge-command") is not False:
        fail("close.purge-command must be false", errors)
    if any(k in close for k in ("fold-from", "fold-into", "area-field", "area-default")) or any(
            str((a or {}).get("path", "")).startswith("tests/") for a in artifacts.values()):
        fail("prayog keeps no tests of its own: where a team's tests live is the team's (#14 — no fold, no area)",
             errors)
    if "drop" in close or "drop_points" in close:
        fail("close carries no drop list: a gate drops every artifact whose drop-at is its id", errors)
    if set(close.get("step_drops") or {}) != {"harvest"}:
        fail("close.step_drops names the one non-gate drop point, harvest (the PM lane's papers drop at the prd "
             "gate)", errors)


    spec_path = (artifacts.get("spec") or {}).get("path", "")
    manifest_path = (artifacts.get("work-manifest") or {}).get("path", "")
    if Path(spec_path).parent != Path(manifest_path).parent:
        fail("spec and work-manifest must share docs/spec/{id}/", errors)

    github = (contract.get("bindings") or {}).get("github") or {}
    labels = github.get("labels") or []
    names = {str(item.get("name") or "") for item in labels}
    expected = expected_labels()
    if names != expected:
        fail(
            f"label set mismatch extra={sorted(names - expected)} "
            f"missing={sorted(expected - names)}",
            errors,
        )
    if len(labels) != len(expected):
        fail(f"label count {len(labels)} != {len(expected)}", errors)
    for item in labels:
        if not item.get("name") or not item.get("color"):
            fail(f"label missing name or color: {item!r}", errors)
        if item.get("type") not in ("source", "projection"):
            fail(f"label {item.get('name')}: type is source or projection", errors)
        if not item.get("set_by"):
            fail(f"label {item.get('name')}: names who sets it (set_by)", errors)
        if item.get("cleared_by") and item.get("type") != "source":
            fail(f"label {item.get('name')}: only a source carries a cleared_by rule", errors)
        if item.get("cleared_by") and item["cleared_by"] not in (github.get("workflows") or {}):
            fail(f"label {item.get('name')}: cleared_by {item['cleared_by']!r} is no generated workflow", errors)
    for name in ("hold", "task/verified", "wave/accepted"):
        if next((x.get("type") for x in labels if x.get("name") == name), None) != "source":
            fail(f"label {name} is a source", errors)

    attestation = (contract.get("records") or {}).get("attestation") or {}
    if attestation.get("location") != ["approve-review-body", "pr-comment"]:
        fail("attestation.location must be approve-review-body and pr-comment", errors)
    if attestation.get("format") != "fenced-yaml":
        fail("attestation.format must be fenced-yaml", errors)
    if attestation.get("accept") != ["attester", "gate", "item", "head", "independent", "unedited", "digests"]:
        fail("attestation accepts an attestation only when attester, gate, item, head, independent, unedited and digests "
             "hold", errors)
    if not {"digest-algorithm", "digests", "artifact-paths", "facts-head"} <= set(attestation.get("fields") or []):
        fail("attestation.fields carry digest-algorithm, digests, artifact-paths and facts-head (the evaluator "
             "verifies the digests from the block alone)", errors)
    if attestation.get("top-level-key") != "attestation":
        fail("attestation.top-level-key must be attestation", errors)
    if attestation.get("extra-keys") != "closed":
        fail("attestation.extra-keys must be closed", errors)
    if attestation.get("pull-request") != "number":
        fail("attestation.pull-request must be number", errors)
    if attestation.get("gate") != "gate-id":
        fail("attestation.gate must be gate-id", errors)
    if list(attestation.get("fields") or [])[:3] != ["item", "kind", "gate"]:
        fail("attestation.fields start item, kind, gate", errors)
    digest = attestation.get("digest") or {}
    if digest.get("algorithm") != "sha256":
        fail("attestation.digest.algorithm must be sha256", errors)
    if digest.get("paths-relative-to") != "repo-root":
        fail("attestation.digest.paths-relative-to must be repo-root", errors)
    if digest.get("text-encoding") != "utf-8":
        fail("attestation.digest.text-encoding must be utf-8", errors)
    if digest.get("separator") != "\n":
        fail("attestation.digest.separator must be a newline", errors)
    if digest.get("trailing-newline") is not True:
        fail("attestation.digest.trailing-newline must be true", errors)
    example = digest.get("example") or {}
    if str(example.get("directory") or "") != "tests/fixtures/attestation-digest":
        fail("attestation.digest.example.directory missing", errors)
    if not str(example.get("digest") or ""):
        fail("attestation.digest.example.digest missing", errors)
    folder = ROOT / "tests" / "fixtures" / "attestation-digest"
    if not folder.is_dir():
        fail("attestation digest fixture folder missing", errors)
    else:
        lines: list[str] = []
        files = dict(example.get("files") or {})
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            rel = path.relative_to(ROOT).as_posix()
            file_digest = sha256(path.read_bytes()).hexdigest()
            recorded = str(files.get(rel) or "")
            if recorded != file_digest:
                fail(f"attestation example file digest for {rel} is stale", errors)
            lines.append(f"{rel} {file_digest}")
        payload = "\n".join(lines) + "\n"
        got = sha256(payload.encode("utf-8")).hexdigest()
        if str(example.get("digest") or "") != got:
            fail("attestation.digest.example.digest does not match fixture", errors)
    upstream = attestation.get("upstream-heads") or {}
    if list(upstream.get("item") or []) != ["repo", "pull-request", "head"]:
        fail("attestation.upstream-heads.item must be repo, pull-request, head", errors)
    if list(upstream.get("intake") or []) != ["repo", "issue"]:
        fail("attestation.upstream-heads.intake must be repo, issue (gates.<gate>.upstream_else: intake)", errors)

    records = contract.get("records") or {}
    for name, fields in EXPECTED_RECORD_FIELDS.items():
        entry = records.get(name) or {}
        got = tuple(entry.get("fields") or [])
        if got != fields:
            fail(f"records.{name}.fields {got} != {fields}", errors)
        fixture = ROOT / "tests" / "fixtures" / "records" / f"{name}.yaml"
        if not fixture.is_file():
            fail(f"missing records fixture {fixture.relative_to(ROOT)}", errors)
            continue
        raw = load_yaml(fixture)
        missing = [field for field in fields if field not in raw]
        if missing:
            fail(f"records fixture {name}.yaml missing {missing}", errors)


def prove_loops_enforced(contract: dict, errors: list[str]) -> None:
    """#247 U7: every loop the contract declares is enforced — its judge cites escalation.md and its own
    `steps.<judge>.loop`, its validator checks the cap (pm.judge_loop, or check_escalation directly), and
    escalation.md lists it."""
    esc = (ROOT / "references" / "escalation.md").read_text(encoding="utf-8")
    for name, n in (contract.get("steps") or {}).items():
        if not n.get("loop"):
            continue
        skill = ROOT / "skills" / name / "SKILL.md"
        text = " ".join(skill.read_text(encoding="utf-8").split()) if skill.is_file() else ""
        if "escalation.md" not in text or f"steps.{name}.loop" not in text:
            fail(f"step {name} declares a loop: its skill cites escalation.md and contract steps.{name}.loop", errors)
        src = ROOT / "prayog" / "rules" / (str(n.get("validator") or "").replace(".", "/") + ".py")
        code = src.read_text(encoding="utf-8") if src.is_file() else ""
        if "judge_loop(" not in code and "check_escalation(" not in code:
            fail(f"step {name} declares a loop: its validator ({n.get('validator')}) enforces it "
                 f"(pm.judge_loop)", errors)
        if f"↔ `/{name}`" not in esc:
            fail(f"step {name} declares a loop: references/escalation.md lists it (author ↔ `/{name}`)", errors)


def prove_judges_fresh(contract: dict, errors: list[str]) -> None:
    """#246 D14: every row judge (its validator scores rows: pm.judge_rows, or the spec review's own) runs in another
    context than the author's — its validator checks the `judge` record (pm.judge_context) and its skill cites
    references/judge-context.md."""
    for name, n in (contract.get("steps") or {}).items():
        src = ROOT / "prayog" / "rules" / (str(n.get("validator") or "").replace(".", "/") + ".py")
        code = src.read_text(encoding="utf-8") if src.is_file() else ""
        if "judge_rows(" not in code and name != "review-spec":
            continue
        if "judge_context(" not in code:
            fail(f"step {name} is a row judge: its validator ({n.get('validator')}) checks the judge's context "
                 f"(pm.judge_context)", errors)
        skill = ROOT / "skills" / name / "SKILL.md"
        if "references/judge-context.md" not in (skill.read_text(encoding="utf-8") if skill.is_file() else ""):
            fail(f"step {name} is a row judge: its skill cites references/judge-context.md", errors)


def prove_workflow(workflow: dict, errors: list[str]) -> None:
    if workflow.get("contract") != "sdd-delivery/v3":
        fail(f"workflow contract is {workflow.get('contract')!r}", errors)
    kinds = workflow.get("kinds") or {}
    if "initiative" not in kinds:
        fail("workflow missing kinds.initiative", errors)
    graph = (kinds.get("initiative") or {}).get("graph") or []

    def walk_blocks(items: object) -> list[str]:
        found: list[str] = []
        if isinstance(items, dict):
            block = items.get("block")
            if isinstance(block, str):
                found.append(block)
            found.extend(walk_blocks(items.get("body")))
            found.extend(walk_blocks(items.get("graph")))
        elif isinstance(items, list):
            for item in items:
                found.extend(walk_blocks(item))
        return found

    block_types = walk_blocks(graph)
    for needed in EXPECTED_BLOCKS:
        if needed not in block_types:
            fail(f"initiative graph missing block {needed}", errors)

    nodes = workflow.get("nodes") or {}
    for ntype in (node.get("type") for node in nodes.values()):
        if ntype == "human-checkpoint":
            fail("v3 workflow still has human-checkpoint", errors)

    for skill in EXPECTED_SKILLS:
        check_name("skill", skill, errors)
        node = nodes.get(skill) or {}
        if node.get("type") != "skill":
            fail(f"missing skill node {skill}", errors)

    for gate in ("prd", "spec", "task", "wave", "integrate", "release", "closure"):
        node = nodes.get(gate) or {}
        if node.get("type") != "gate":
            fail(f"missing gate node {gate}", errors)
    for node in nodes.values():
        if node.get("type") == "gate" and set(node) - {"type", "outcomes", "forge"}:
            fail(f"a gate node names only outcomes and forge (rules live in the contract's gates): {sorted(set(node) - {'type', 'outcomes', 'forge'})}", errors)
    text = Path(ROOT / "workflow.yaml").read_text(encoding="utf-8")

    if nodes.get("stop", {}).get("type") != "stop":
        fail("missing stop node", errors)

    for banned in ("prd-mark-ready", "spec-mark-ready", "wave-mark-ready"):
        if banned in nodes:
            fail(f"v3 must not have {banned}", errors)
    for action, gate in (
        ("prd-pr-action", "prd"),
        ("spec-pr-action", "spec"),
        ("closeout-pr-action", "wave"),
        ("integrate-pr-action", "integrate"),
        ("task-pr-action", "review-change"),
    ):
        opener = nodes.get(action) or {}
        if (opener.get("outcomes") or {}).get("pass") != gate:
            fail(f"{action} must pass to {gate}", errors)
        forge = opener.get("forge") or {}
        if forge.get("action") != "open_pr":
            fail(f"{action} must open_pr", errors)
        if forge.get("draft") is True:
            fail(f"{action} must not set draft: true", errors)

    if "wave-accepted" in Path(ROOT / "workflow.yaml").read_text(encoding="utf-8"):
        fail("workflow.yaml still names wave-accepted", errors)

    for kind in EXPECTED_KINDS:
        if kind not in kinds:
            fail(f"workflow missing kinds.{kind}", errors)
            continue
        kind_graph = (kinds.get(kind) or {}).get("graph") or []
        if not kind_graph:
            fail(f"kinds.{kind} missing graph", errors)
            continue
        found_skills: set[str] = set()

        def walk_skills(items: object) -> None:
            if isinstance(items, dict):
                skill = items.get("skill")
                if isinstance(skill, str):
                    found_skills.add(skill)
                walk_skills(items.get("body"))
                walk_skills(items.get("graph"))
            elif isinstance(items, list):
                for item in items:
                    walk_skills(item)

        walk_skills(kind_graph)
        for needed in KIND_REQUIRED_SKILLS.get(kind, ()):
            if needed not in found_skills:
                fail(f"kinds.{kind} missing skill {needed}", errors)
        gate_ids = set(re.findall(r"'id': '([a-z-]+)'", str(kind_graph)))
        if "build-task" in found_skills and not {"task", "wave", "integrate"} <= gate_ids or \
                "build-task" in found_skills and "close-wave" not in found_skills:
            fail(f"kinds.{kind} walks build-task → task → close-wave → wave → integrate", errors)

        if kind == "spike":
            def walk_merge(items: object) -> None:
                if isinstance(items, dict):
                    if items.get("merge"):
                        fail("kinds.spike must not merge", errors)
                    walk_merge(items.get("body"))
                    walk_merge(items.get("graph"))
                elif isinstance(items, list):
                    for item in items:
                        walk_merge(item)

            walk_merge(kind_graph)
            spike_gate = nodes.get("spike-record") or {}
            if spike_gate.get("merge"):
                fail("nodes.spike-record must not merge", errors)


def prove_guide(errors: list[str]) -> None:
    path = ROOT / "docs" / "guide.md"
    if not path.is_file():
        fail("docs/guide.md missing", errors)
        return
    text = path.read_text(encoding="utf-8")
    for skill in EXPECTED_SKILLS:
        if f"/{skill}" not in text:
            fail(f"guide.md missing /{skill}", errors)
    for needle in (
        "Claude Code",
        "github",
        "Cursor",
        "walk-time",
        "initiative closure",
    ):
        if needle not in text:
            fail(f"guide.md missing {needle}", errors)
    if "/review-learnings" not in text:
        fail("guide.md missing /review-learnings", errors)


def prove_front_doors(errors: list[str]) -> None:
    """README says what the repo is."""

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for needle in ("sdd-delivery/v3", "/write-outline", "Claude Code"):
        if needle not in readme:
            fail(f"README.md missing {needle}", errors)


def prove_lanes(contract: dict, workflow: dict, errors: list[str]) -> None:
    """Lanes reuse roles; ownership stays inside lanes; workflow and lock agree."""
    workflow = {**(workflow or {}), "nodes": contract.get("steps") or (workflow or {}).get("nodes") or {}}
    from prayog import graph as _graph
    for _kind, _spec in ((workflow or {}).get("kinds") or {}).items():
        for e in _graph.validate((_spec or {}).get("graph"), contract.get("blocks") or [],
                                 contract.get("conditions") or {}, contract.get("sources") or {}):
            fail(f"kind {_kind}: {e}", errors)
        for b in _graph.flat((_spec or {}).get("graph")):   # #247 U11: declared once, on the contract step
            if isinstance(b, dict) and "produces" in b:
                fail(f"kind {_kind}: {b.get('skill') or b.get('id')} declares produces in workflow.yaml; "
                     f"it is the contract's steps.<step>.produces", errors)
    # a skill that runs in several stages (workflow.yaml `stage`): its step's per-stage outcomes
    # (steps.<step>.stages) name exactly the stages the graphs run it in, each leads to a step, and an
    # outcome is declared in one place (the skill's outcomes or its stages, never both)
    ran_in: dict[str, set[str]] = {}
    for _spec in ((workflow or {}).get("kinds") or {}).values():
        for b in _graph.flat((_spec or {}).get("graph")):
            if isinstance(b, dict) and b.get("skill") and b.get("stage"):
                ran_in.setdefault(b["skill"], set()).add(b["stage"])
    for _step, _n in (contract.get("steps") or {}).items():
        _st = (_n or {}).get("stages")
        if _st is None:
            continue
        if not isinstance(_st, dict) or set(_st) != ran_in.get(_step, set()):
            fail(f"steps.{_step}.stages names {sorted(_st or {})}; the kind graphs run {_step} in stages "
                 f"{sorted(ran_in.get(_step, set()))}", errors)
            continue
        for _stage, _outs in _st.items():
            for _o, _t in (_outs or {}).items():
                if _t not in (contract.get("steps") or {}):
                    fail(f"steps.{_step}.stages.{_stage}: outcome {_o} leads to {_t!r}, which is not a step", errors)
                if _o in ((_n or {}).get("outcomes") or {}):
                    fail(f"steps.{_step}: outcome {_o} is declared in outcomes and in stages.{_stage}; one place",
                         errors)
    for _step, _n in (contract.get("steps") or {}).items():  # references/sources.md
        for _c in (_n or {}).get("consumes") or []:
            if not isinstance(_c, dict) or _c.get("artifact") not in (contract.get("artifacts") or {}) \
                    or not isinstance(_c.get("mandatory"), bool):
                fail(f"steps.{_step}.consumes: {_c!r} is not {{artifact: <a contract artifact>, mandatory: bool}}",
                     errors)
    roles = set((contract.get("roles") or {}).get("core") or []) | set((contract.get("roles") or {}).get("optional") or [])
    lanes = contract.get("lanes") or {}
    want_lanes = {"pm", "spec", "build", "integrate", "ops", "forge", "solution", "contract", "plan", "ux"}
    if set(lanes) != want_lanes:
        fail(f"lanes are {sorted(lanes)}, expected {', '.join(sorted(want_lanes))}", errors)
    skill_dirs = {p.parent.name for p in (ROOT / "skills").rglob("SKILL.md")}
    lane_of: dict[str, str] = {}
    for lane, spec in lanes.items():
        check_name("lane", lane, errors)
        for persona in spec.get("personas") or []:
            if persona not in roles:
                fail(f"lane {lane} persona {persona!r} is not a contract role", errors)
        for skill in spec.get("skills") or []:
            # a provisioned lane is declared and off: its skills ship later
            if skill not in skill_dirs and spec.get("status") != "provisioned":
                fail(f"lane {lane} skill {skill!r} has no skills/**/{skill}/SKILL.md", errors)
            if skill in lane_of:
                fail(f"skill {skill} is in lanes {lane_of[skill]} and {lane}", errors)
            lane_of[skill] = lane
        judge = spec.get("judge")
        if judge and judge not in (spec.get("skills") or []):
            fail(f"lane {lane} judge {judge!r} is not one of its skills", errors)
    for kind, spec in (contract.get("decision_kinds") or {}).items():
        check_name("decision-kind", kind, errors)
        lane = spec.get("lane")
        if lane not in lanes:
            fail(f"decision kind {kind} names unknown lane {lane!r}", errors)
        elif spec.get("owner") not in (lanes[lane].get("personas") or []):
            fail(f"decision kind {kind} owner {spec.get('owner')!r} is not a persona of lane {lane}", errors)
        if spec.get("ask") not in ("always", "on-fail"):
            fail(f"decision kind {kind} ask {spec.get('ask')!r} is not always / on-fail", errors)
        if spec.get("escalation") and (spec.get("ask") != "always"
                                       or spec.get("mention") not in ((contract.get("roles") or {}).get("deciders") or [])):
            fail(f"decision kind {kind}: an escalation is asked always and mentions a decider team", errors)
        dep = spec.get("dependency")
        if dep is not None and dep not in (((contract.get("records") or {}).get("question") or {}).get("fields") or []):
            fail(f"decision kind {kind}: dependency {dep!r} is not a records.question field", errors)
    if not any((s or {}).get("dependency") for s in (contract.get("decision_kinds") or {}).values()):
        fail("decision_kinds: no kind marks `dependency:` (blocked names what it waits on)", errors)
    if (((contract.get("manifest") or {}).get("vocab") or {}).get("answered_by") or []) != ["owner", "acting", "policy"]:
        fail("manifest.vocab.answered_by must be [owner, acting, policy] (records.question answered-by)", errors)
    for stage, lane in ((contract.get("manifest") or {}).get("source_stages") or {}).items():
        if lane not in lanes:
            fail(f"source stage {stage} names unknown lane {lane!r}", errors)
    nodes = workflow.get("nodes") or {}
    for name, node in nodes.items():
        if node.get("type") != "skill":
            continue
        if node.get("lane") != lane_of.get(name):
            fail(f"workflow node {name} lane {node.get('lane')!r} != contract lane {lane_of.get(name)!r}", errors)
    close = contract.get("close") or {}
    gates = contract.get("gates") or {}
    steps = close.get("step_drops") or {}
    for name, a in (contract.get("artifacts") or {}).items():
        for key in (a.get("drop-at"), a.get("superseded-drop-at")):
            if key == "own-gate" and "{gate}" in str(a.get("path")):
                continue  # dropped by the gate its path names (the send-back record)
            if key and key not in gates and key not in steps:
                fail(f"artifact {name}: drop-at {key!r} is neither a gate id nor a close.step_drops point", errors)
    # #248: a signed PRD is never revised in place — no node outside the pm lane routes into it (a later lane
    # that finds the PRD wrong stops; the PM re-triages the item as the next revision of its id)
    for name, node in (contract.get("steps") or {}).items():
        if (node.get("lane") or "pm") == "pm":
            continue
        for outcome, target in (node.get("outcomes") or {}).items():
            if ((contract.get("steps") or {}).get(target) or {}).get("lane") == "pm":
                fail(f"steps.{name}: outcome {outcome} routes into the pm lane ({target}); a later lane rejects "
                     f"the PRD (failed: stop) and the item is re-triaged as a revision", errors)
    for g in (contract.get("item_id") or {}).get("superseded_drop_at") or []:
        if g not in gates:
            fail(f"item_id.superseded_drop_at: {g!r} is not a gate id", errors)
    # #206 rules 1-2: every pull request step and every gate that signs papers can send back to its
    # producer (`revise`); a gate's refusals past defaults.gate_rounds escalate to its owner
    if not isinstance((contract.get("defaults") or {}).get("gate_rounds"), int):
        fail("defaults.gate_rounds: how many times a gate may refuse a version before it escalates", errors)
    kinds = contract.get("decision_kinds") or {}
    for name, node in nodes.items():
        outs = node.get("outcomes") or {}
        pr = (node.get("forge") or {}).get("action") == "open_pr"
        g = gates.get(name) or {}
        signs = node.get("type") == "gate" and g.get("signs") and g.get("blocking")  # a blocking gate signing papers
        back = outs.get("revise") or outs.get("findings")  # the build lane's gates send back as findings
        if (pr or signs) and back not in nodes:
            fail(f"{name}: outcome revise must name the step that produces its papers", errors)
        if signs and "findings" not in outs:
            k = g.get("escalation")
            if not (kinds.get(k) or {}).get("escalation"):
                fail(f"gate {name}: escalation must name an escalation decision kind (gate_rounds)", errors)
    for key, dp in steps.items():
        if dp.get("outcome") not in ((nodes.get(dp.get("node")) or {}).get("outcomes") or {}):
            fail(f"step drop {key!r} → {dp.get('node')}/{dp.get('outcome')} is not a workflow outcome", errors)
    # programme structure: branches, repo layout, reviewers, rulesets
    br = contract.get("branches") or {}
    roles_ = set(br.get("roles") or {})
    if roles_ != {"integration", "feature", "release"}:
        fail("branches.roles must be integration, feature and release", errors)
    for role, r in (br.get("roles") or {}).items():
        for k in (r.get("accepts") or []) + (r.get("accepts_shortcut") or []):
            if k not in BRANCH_KINDS:
                fail(f"branches.roles.{role} accepts {k!r}, not a branch kind", errors)
    for k, need in (("work", ("{kind}", "{id}")), ("feature", ("{id}",)), ("task", ("{kind}", "{id}", "{task}")),
                    ("closeout", ("{kind}", "{id}", "{wave}")), ("integrate", ("{kind}", "{id}"))):
        if not all(n in str(br.get(k)) for n in need):
            fail(f"branches.{k} names {', '.join(need)}", errors)
    for k in br.get("delete_on_merge") or []:
        if k not in BRANCH_KINDS - {"integration", "feature"}:
            fail(f"branches.delete_on_merge: {k!r} is not a branch kind that merges and goes away", errors)
    repo_roles = set(contract.get("repo_roles") or [])
    deciders = set((contract.get("roles") or {}).get("deciders") or [])
    prove_gates(contract, workflow, deciders, repo_roles, roles_, errors)
    art_paths = {r: [a["path"] for a in (contract.get("artifacts") or {}).values()
                     if a.get("role") in ({"meta", "any"} if r == "meta" else {"service", "any"})]
                 for r in repo_roles}
    layout = contract.get("repo_layout") or {}
    if set(layout) != repo_roles:
        fail("repo_layout covers every repo role", errors)
    for r, lay in layout.items():
        for f in (lay or {}).get("folders") or []:
            if not any(p.startswith(f + "/") for p in art_paths.get(r, [])):
                fail(f"repo_layout.{r}: {f} is no artifact's home for that role", errors)
        for f in (lay or {}).get("files") or []:
            if f not in art_paths.get(r, []):
                fail(f"repo_layout.{r}: {f} is not an artifact of that role", errors)
    gh = (contract.get("bindings") or {}).get("github") or {}
    owners = gh.get("code_owners") or {}
    if set(owners) != repo_roles:
        fail("bindings.github.code_owners covers every repo role", errors)
    for r, rules in owners.items():
        for rule in rules or []:
            if set(rule) != {"path", "decider"} or rule.get("decider") not in deciders:
                fail(f"bindings.github.code_owners.{r}: each line is {{path, decider}} with a decider ({rule})", errors)
    rs = gh.get("rulesets") or {}
    if set(rs) != {"common", "roles"} or set(rs.get("roles") or {}) != roles_:
        fail("bindings.github.rulesets has common plus one entry per branch role", errors)
    common = rs.get("common") or {}
    if common.get("required_approvals") != 0 or common.get("require_code_owner_reviews") is not False:
        fail("bindings.github.rulesets.common keeps native approvals off (the policy checks carry review and sign)", errors)
    checks = gh.get("policy_checks") or {}
    for role, r in (rs.get("roles") or {}).items():
        if not r.get("checks") or not set(r["checks"]) <= set(checks):
            fail(f"bindings.github.rulesets.roles.{role}: checks are generated policy checks", errors)
    for name, pc in checks.items():
        if not name.startswith("policy-") or not pc.get("reads") or not pc.get("passes"):
            fail(f"bindings.github.policy_checks.{name}: a policy-* check that names what it reads and when it passes", errors)
    for g in (checks.get("policy-gate") or {}).get("applies_to") or []:
        if g not in gates:
            fail(f"bindings.github.policy_checks.policy-gate applies to {g!r}, not a gate", errors)
    # escalation: a loop that escalates names an escalation decision kind of its lane
    for name, n in (contract.get("steps") or workflow.get("nodes") or {}).items():
        lp = n.get("loop") or {}
        if lp.get("on-exhausted") == "escalate":
            dk = (contract.get("decision_kinds") or {}).get(lp.get("kind")) or {}
            if not dk.get("escalation") or dk.get("lane") != n.get("lane"):
                fail(f"workflow node {name}: loop.kind names an escalation decision kind of lane {n.get('lane')}", errors)
    # loops: every judge declares its own loop; defaults carry no max-rounds
    for lane, spec in (contract.get("lanes") or {}).items():
        j = spec.get("judge")
        if j and lane in ("pm", "spec") and not ((contract.get("steps") or workflow.get("nodes") or {}).get(j) or {}).get("loop"):
            fail(f"workflow node {j} (judge of {lane}) declares its own loop", errors)
    prove_loops_enforced(contract, errors)
    prove_judges_fresh(contract, errors)
    if "max-rounds" in (contract.get("defaults") or {}) or "max-rounds" in (workflow.get("defaults") or {}):
        fail("defaults carry no max-rounds: every author-judge loop declares its own loop", errors)
    # handoff_from: every pm / spec step names the artifact carrying its handoff
    arts = set(contract.get("artifacts") or {})
    for name, n in (contract.get("steps") or workflow.get("nodes") or {}).items():
        if n.get("type") == "skill" and n.get("lane") in ("pm", "spec"):
            hf = n.get("handoff_from")
            vals = list(hf.values()) if isinstance(hf, dict) else [hf]
            if not hf or any(v not in arts for v in vals):
                fail(f"workflow node {name} names handoff_from artifact(s) of the contract", errors)
            outs = set(n.get("outcomes") or {}) | {o for st in (n.get("stages") or {}).values() for o in st or {}}
            if isinstance(hf, dict) and not set(hf) <= outs:
                fail(f"workflow node {name}: handoff_from keys are its outcomes", errors)
    # validators (prayog check): every pm / spec step and the prd / spec gates name one that exists
    for name, n in (contract.get("steps") or workflow.get("nodes") or {}).items():
        needs = (n.get("type") == "skill" and n.get("lane") in ("pm", "spec")) or name in ("prd", "spec")
        v = n.get("validator") or ((contract.get("gates") or {}).get(name) or {}).get("script")
        if needs and (not v or not (ROOT / "prayog" / "rules" / (str(v).replace(".", "/") + ".py")).is_file()):
            fail(f"workflow node {name} names a validator script that exists (bin/prayog check runs it)", errors)
    # forge actions and the board
    actions = set(contract.get("forge_actions") or [])
    used = {n["forge"]["action"] for n in (contract.get("steps") or workflow.get("nodes") or {}).values()
            if isinstance(n.get("forge"), dict) and n["forge"].get("action")}
    if not used <= actions:
        fail(f"workflow forge actions {sorted(used - actions)} are not in forge_actions", errors)
    board = contract.get("board") or {}
    syncing = {name for name, n in (contract.get("steps") or workflow.get("nodes") or {}).items()
               if isinstance(n.get("forge"), dict) and n["forge"].get("sync_board")}
    if syncing and "sync_board" not in actions:
        fail("steps carry sync_board but forge_actions lacks it", errors)
    states = list(board.get("states") or [])
    if not set(board.get("closed") or []) <= set(states):
        fail("board.closed must be board states", errors)
    if "{key}" not in str(board.get("marker") or ""):
        fail("board.marker is the ticket key marker and names {key}", errors)
    if set(board.get("tickets") or {}) != {"item", "wave", "task"}:
        fail("board.tickets are item, wave and task", errors)
    if "blocked" not in states or "blocked" in (board.get("closed") or []):
        fail("board.states carries blocked, an open state", errors)
    for kind, t in (board.get("tickets") or {}).items():
        if t.get("parent") and t["parent"] not in (board.get("tickets") or {}):
            fail(f"board.tickets.{kind}: parent {t['parent']!r} is not a ticket type", errors)
        # any: the ticket lives where its source is (the intake issue's repo)
        if t.get("repo_role") not in repo_roles | ({"any"} if t.get("source") == "intake" else set()):
            fail(f"board.tickets.{kind}: repo_role {t.get('repo_role')!r}", errors)
        if t.get("source") not in (contract.get("artifacts") or {}):
            fail(f"board.tickets.{kind}: source {t.get('source')!r} is not an artifact", errors)
        for step, st in ((board.get("derive") or {}).get(kind) or {}).items():
            if step not in syncing:
                fail(f"board.derive.{kind}: step {step!r} does not carry forge.sync_board", errors)
            if st not in states:
                fail(f"board.derive.{kind}: {st!r} is not a board state", errors)
    ids = contract.get("ids") or {}
    art = ids.get("artifact") or {}
    for prefix, a in art.items():
        if not re.fullmatch(r"[A-Z]{3}", prefix):
            fail(f"ids.artifact {prefix!r}: artifact ids are three uppercase letters", errors)
        for k in ("name", "namespace", "minted_by", "lives_in"):
            if not a.get(k):
                fail(f"ids.artifact {prefix}: needs {k}", errors)
        if a.get("lives_in") and a["lives_in"] not in (contract.get("artifacts") or {}):
            fail(f"ids.artifact {prefix}: lives_in {a['lives_in']!r} is not a contract artifact", errors)
    names = [a.get("name") for a in art.values()]
    if len(set(names)) != len(names):
        fail("ids.artifact: names must be unique", errors)
    rows = [r for c in (ids.get("checks") or {}).values() for r in c.get("rows") or []]
    if len(set(rows)) != len(rows) or any(r.split("-")[0] in art for r in rows):
        fail("ids.checks: rows must be unique and never look like artifact ids", errors)
    item = re.compile((contract.get("item_id") or {}).get("pattern") or "^$")
    for sample in ("INIT-FX-030", "INIT-SHOP-012", "demo-item-a1b2"):
        if not item.fullmatch(sample):
            fail(f"item_id.pattern rejects {sample!r}", errors)
    fmt = (contract.get("item_id") or {}).get("formats") or {}
    held = set((contract.get("item_id") or {}).get("placeholders") or [])
    code = re.compile((contract.get("item_id") or {}).get("code_pattern") or "^$")
    if "*" not in fmt or set(fmt) - set(contract.get("kinds") or []) - {"*"}:
        fail("item_id.formats: one format per contract kind, plus '*'", errors)
    if held != {"prog", "repo", "issue", "nnn", "KIND"} or not code.fullmatch("SHOP"):
        fail("item_id: placeholders prog, repo, issue, nnn, KIND; code_pattern takes SHOP", errors)
    for kind, f in fmt.items():
        names = re.findall(r"\{([^}]+)\}", f)
        if any(n not in held and not re.fullmatch(r"n{3,}", n) for n in names):
            fail(f"item_id.formats.{kind}: {f!r} names a placeholder outside item_id.placeholders", errors)
        sample = re.sub(r"\{(n+)\}", lambda m: "7".zfill(len(m.group(1))), f)
        sample = sample.replace("{prog}", "SHOP").replace("{repo}", "API").replace("{issue}", "31") \
            .replace("{KIND}", ("DATA-MIGRATION" if kind == "*" else kind.upper()))
        if not item.fullmatch(sample):
            fail(f"item_id.formats.{kind}: {sample!r} does not match item_id.pattern", errors)
    ig = (contract.get("governance") or {})
    if (ig.get("item_ids") or {}).get("default") != "item_id.formats" or \
            (ig.get("programme_code") or {}).get("scope") != "programme" or (ig.get("code") or {}).get("scope") != "repo":
        fail("governance: item_ids (programme, default item_id.formats), programme_code (programme), code (repo)", errors)
    vocab = (contract.get("manifest") or {}).get("vocab") or {}
    # each judge / verdict vocabulary maps to outcomes the workflow node has
    for key, vocab_key, extra, node in (("readiness_outcome", "recommend_action", set(), "run-readiness"),
                                        ("ground_outcome", "ground_verdict", {"prd-findings"}, "ground-prd"),
                                        ("review_outcome", "review_action", set(), "review-spec")):
        mapping = (contract.get("handoff") or {}).get(key) or {}
        if set(mapping) != set(vocab.get(vocab_key) or []) | extra:
            fail(f"handoff.{key} must map every {vocab_key}{' and ' + ', '.join(sorted(extra)) if extra else ''}", errors)
        outcomes = {**((nodes.get(node) or {}).get("outcomes") or {}),
                    **{o: t for st in ((nodes.get(node) or {}).get("stages") or {}).values() for o, t in (st or {}).items()}}
        for k, outcome in mapping.items():
            if outcome not in outcomes:
                fail(f"handoff.{key} {k} maps to outcome {outcome!r} missing from {node}", errors)
    banned = set()
    for name in ("product-terms.txt", "walk-flavour-terms.txt"):
        banned |= {t.strip().lower() for t in (ROOT / "tests" / name).read_text(encoding="utf-8").splitlines()
                   if t.strip() and not t.startswith("#")}
    vocab = ((contract.get("manifest") or {}).get("vocab") or {})
    for key, values in vocab.items():
        for v in values or []:
            if str(v).lower() in banned or any(b in str(v).lower().split("-") for b in banned):
                fail(f"manifest.vocab.{key} value {v!r} is a product or walk term; vocabularies stay domain-neutral", errors)
    for kind in (contract.get("decision_kinds") or {}):
        if kind.lower() in banned:
            fail(f"decision kind {kind!r} is a product or walk term", errors)
    import json
    lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
    missing_graphs = [k for k in lock.get("kinds") or [] if not (lock.get("kind_graphs") or {}).get(k)]
    if missing_graphs:
        fail(f"lock.kind_graphs has no graph for {missing_graphs}", errors)
    import subprocess
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "gen_contract_lock.py"), "--check"],
                         capture_output=True, text=True)
    if res.returncode != 0:
        fail(res.stdout.strip() or "delivery-contract.lock.json is stale", errors)


def prove_gates(contract: dict, workflow: dict, deciders: set, repo_roles: set, roles_: set,
                errors: list[str]) -> None:
    """gates, kind_flows, task_gates, wave_signoff, autonomy and governance agree with each other."""
    gates = contract.get("gates") or {}
    nodes = workflow.get("nodes") or {}
    arts = set(contract.get("artifacts") or {})
    checks = set((((contract.get("bindings") or {}).get("github") or {}).get("policy_checks")) or {})
    labels = {x.get("name") for x in (((contract.get("bindings") or {}).get("github") or {}).get("labels") or [])}
    gate_nodes = {n for n, v in nodes.items() if v.get("type") == "gate"}
    if gate_nodes != set(gates):
        fail(f"workflow gate nodes {sorted(gate_nodes)} != contract gates {sorted(gates)}", errors)
    for gid, g in gates.items():
        check_name("gate", gid, errors)
        if g.get("decider") not in deciders | {"none"}:
            fail(f"gates.{gid}: decider {g.get('decider')!r} is not a decider", errors)
        if g.get("repo_role") not in repo_roles | {"any"}:
            fail(f"gates.{gid}: repo_role {g.get('repo_role')!r}", errors)
        m = g.get("merge")
        if m != "none" and (not isinstance(m, dict) or m.get("into") not in roles_ or m.get("from") not in BRANCH_KINDS):
            fail(f"gates.{gid}.merge is none or {{from: a branch kind, into: a branch role}}", errors)
        if isinstance(m, dict) and m.get("from") not in (((contract.get("branches") or {}).get("roles") or {})
                                                         .get(m.get("into")) or {}).get("accepts", []):
            fail(f"gates.{gid}: {m.get('into')} does not accept {m.get('from')} branches", errors)
        cont = g.get("contains")
        if cont is not None:
            if not isinstance(cont, dict) or not all(cont.get(k) for k in ("rule", "branch", "applies_to", "passes", "refuses")):
                fail(f"gates.{gid}.contains declares rule, branch, applies_to, passes and refuses", errors)
            elif cont["branch"] not in BRANCH_KINDS or not isinstance(m, dict) or cont["applies_to"] != m.get("from"):
                fail(f"gates.{gid}.contains: branch is a branch kind and applies_to is the gate's merge.from", errors)
            elif not re.match(r"^[a-z][a-z-]+: \S", str(cont["refuses"])):
                fail(f"gates.{gid}.contains.refuses is '<code>: <message naming the fix>'", errors)
        for k in g.get("deletes_after_merge") or []:
            if k not in BRANCH_KINDS - {"integration"} or k in ((contract.get("branches") or {}).get("delete_on_merge") or []):
                fail(f"gates.{gid}.deletes_after_merge: {k!r} is a branch kind that does not merge itself", errors)
        for a in g.get("signs") or []:
            if a not in arts:
                fail(f"gates.{gid}: signs {a!r}, not an artifact", errors)
        if g.get("packet") is not None and (g["packet"] not in arts or not any(
                g["packet"] in (n.get("produces") or []) for n in nodes.values())):
            fail(f"gates.{gid}: packet {g['packet']!r} is an artifact a node of the lane produces", errors)
        if g.get("upstream") and g["upstream"] not in gates:
            fail(f"gates.{gid}: upstream {g['upstream']!r} is not a gate", errors)
        if g.get("upstream_else") and (not g.get("upstream") or g["upstream_else"] not in arts
                                       or g["upstream_else"] not in ((contract.get("records") or {}).get("attestation")
                                                                     or {}).get("upstream-heads", {})):
            fail(f"gates.{gid}: upstream_else {g['upstream_else']!r} is an artifact with an upstream-heads entry, "
                 f"beside an upstream gate", errors)
        s = g.get("script")
        if s and not (ROOT / "prayog" / "rules" / (s.replace(".", "/") + ".py")).is_file():
            fail(f"gates.{gid}: script {s} does not exist", errors)
        if g.get("enforced_by") and g["enforced_by"] not in checks:
            fail(f"gates.{gid}: enforced_by {g['enforced_by']!r} is not a policy check", errors)
        if g.get("blocking") and m != "none" and not g.get("enforced_by"):
            fail(f"gates.{gid}: a blocking gate that merges names its policy check", errors)
        want = {f"{gid}/{s_}" for s_ in ("approved", "revised", "stale")}
        if bool(g.get("labels")) != (want <= labels):
            fail(f"gates.{gid}: labels: true exactly when {gid}/approved|revised|stale exist", errors)
    kf = contract.get("kind_flows") or {}
    if set(kf) != set(contract.get("kinds") or []):
        fail("kind_flows covers every kind", errors)
    wkinds = workflow.get("kinds") or {}
    for kind, f in kf.items():
        if f.get("flow") not in FLOWS:
            fail(f"kind_flows.{kind}: flow {f.get('flow')!r} not in {sorted(FLOWS)}", errors)
        builds = "build-task" in str((wkinds.get(kind) or {}).get("graph"))
        if builds != (f.get("flow") != "none"):
            fail(f"kind_flows.{kind}: flow none exactly when the kind builds no code", errors)
        if builds and f.get("integrate_decider") not in deciders:
            fail(f"kind_flows.{kind}: integrate_decider is a decider", errors)
        if f"'{f.get('done_at')}'" not in str((wkinds.get(kind) or {}).get("graph")):
            fail(f"kind_flows.{kind}: done_at {f.get('done_at')!r} is not on the kind's path", errors)
    tg = contract.get("task_gates") or {}
    levels = tg.get("levels") or {}
    if list(levels) != ["open", "verified", "reviewed"] or tg.get("default") != "reviewed":
        fail("task_gates: levels open, verified, reviewed; default reviewed", errors)
    prev: set = set()
    for name, lv in levels.items():
        needs = set(lv.get("needs") or [])
        if not needs <= TASK_NEEDS:
            fail(f"task_gates.{name}: needs {sorted(needs - TASK_NEEDS)} unknown", errors)
        if not (prev - {"approval"}) <= needs:
            fail(f"task_gates.{name}: levels are cumulative", errors)
        prev = needs
    ws = contract.get("wave_signoff") or {}
    if ws.get("options") != ["none", "label", "gate"] or ws.get("default") != "none" \
            or ws.get("label") not in labels or ws.get("gate") not in gates:
        fail("wave_signoff: none | label | gate, default none, a declared label and gate", errors)
    cp = ws.get("closeout_pr") or {}
    if set(cp) != set(ws.get("options") or []) or (cp.get("none") or {}).get("needs") != ["required-checks"] \
            or ws.get("label") not in (cp.get("label") or {}).get("needs", []) \
            or ws.get("gate") not in (cp.get("gate") or {}).get("needs", []) \
            or any((cp.get(o) or {}).get("checked_by") != "policy-gate" for o in ("label", "gate")):
        fail("wave_signoff.closeout_pr: none = required checks; label = wave/accepted, gate = the wave gate, "
             "both checked by policy-gate (a closeout PR never follows task rules)", errors)
    pchecks = (((contract.get("bindings") or {}).get("github") or {}).get("policy_checks")) or {}
    if (pchecks.get("policy-review") or {}).get("applies_to") != "task":
        fail("policy-review applies to task PRs only (a closeout PR passes it n/a)", errors)
    gh = (contract.get("bindings") or {}).get("github") or {}
    wf = gh.get("workflows") or {}
    pol = wf.get("policy") or {}
    trig = set(pol.get("triggers") or {})
    if trig != {"pull_request_target", "issue_comment", "workflow_run"} or pol.get("checks_out_pr_code") is not False:
        fail("bindings.github.workflows.policy: triggers pull_request_target, issue_comment, workflow_run (never pull_request "
             "or pull_request_review) and never checks out PR code", errors)
    if (wf.get("policy-trigger") or {}).get("permissions") != {} or \
            "policy-trigger" not in str(((pol.get("triggers") or {}).get("workflow_run") or {}).get("workflows")):
        fail("bindings.github.workflows.policy-trigger: no permissions; bridged to policy by workflow_run", errors)
    if "task/verified" not in (pol.get("removes_on_synchronize") or []):
        fail("bindings.github.workflows.policy removes task/verified itself on synchronize", errors)
    if set(pol.get("posts") or []) != {"policy-review", "policy-gate", "policy-audit"}:
        fail("bindings.github.workflows.policy posts policy-review, policy-gate, policy-audit", errors)
    if (gh.get("provenance") or {}).get("creator") != "github-actions[bot]" or \
            set((gh.get("provenance") or {}).get("events") or []) != trig:
        fail("bindings.github.provenance: github-actions[bot] from the evaluator on its trusted events", errors)
    src = gh.get("decider_source") or {}
    if src.get("read") != "live" or src.get("on_error") != "fail-closed" or not src.get("token_secret") or \
            (gh.get("policy_json") or {}).get("read_at") != "the commit the evaluator runs from" or \
            not {"schema_version", "org", "task_gate", "independent", "gates", "agents", "autonomy", "verifiers_team",
                 "kind_flows", "token_secret"} <= set((gh.get("policy_json") or {}).get("shape") or {}):
        fail("bindings.github.decider_source reads the teams live with token_secret and fails closed; policy.json is read at "
             "the commit the evaluator runs from, with schema_version, org, task_gate, independent, "
             "gates, agents, autonomy, verifiers_team, kind_flows, token_secret", errors)
    for role in ("integration", "release"):
        if "policy-audit" not in ((((gh.get("rulesets") or {}).get("roles") or {}).get(role) or {}).get("checks") or []):
            fail(f"policy-audit is required on the {role} ruleset", errors)
    if not any(g.get("path") == ".github/" and g.get("decider") in ((contract.get("roles") or {}).get("deciders") or [])
               for g in tg.get("guarded_paths") or []):
        fail("task_gates.guarded_paths: a .github/ change needs a decider approval at every level (guarded path)", errors)
    if not any(g.get("path") == ".prayog/" and g.get("decider") in ((contract.get("roles") or {}).get("deciders") or [])
               for g in tg.get("guarded_paths") or []):
        fail("task_gates.guarded_paths: a change to .prayog/ (the programme's files) needs a decider approval at "
             "every level, in every repo", errors)
    if any("roles" in g for g in tg.get("guarded_paths") or []):
        fail("task_gates.guarded_paths: a guarded path holds in every repo (no roles)", errors)
    if not {"bypass", "repo_visibility"} <= set(contract.get("governance") or {}):
        fail("governance declares bypass and repo_visibility", errors)
    if ((contract.get("governance") or {}).get("autonomy") or {}).get("interview") != "ask":
        fail("governance.autonomy: the setup interview asks it (interview: ask)", errors)
    board = contract.get("board") or {}
    for tt in ("wave", "task"):
        if "{repo}" not in str(((board.get("tickets") or {}).get(tt) or {}).get("key")):
            fail(f"board.tickets.{tt}.key is repo-qualified ({{repo}})", errors)
    au = contract.get("autonomy") or {}
    if set((au.get("default") or {})) != set(au.get("acts") or []) or au.get("values") != ["human", "agent"]:
        fail("autonomy: a default for every act; values human, agent", errors)
    if set((contract.get("agents") or {}).get("types") or []) != {"app", "machine-user"} \
            or (contract.get("agents") or {}).get("unlisted") != "human":
        fail("agents: types app, machine-user; an unlisted identity is human", errors)
    gov = contract.get("governance") or {}
    for key in ("task_gate", "wave_signoff", "required_checks", "verify_independent", "kind_flows",
                "agents", "autonomy", "verifiers"):
        g = gov.get(key) or {}
        if g.get("scope") not in ("repo", "programme") or "default" not in g:
            fail(f"governance.{key}: names its scope and default", errors)
    if (contract.get("stops") or {}).get("board_state") not in ((contract.get("board") or {}).get("states") or []):
        fail("stops.board_state is a board state", errors)
    if (contract.get("hold") or {}).get("label") not in labels:
        fail("hold.label is a declared label", errors)


def main() -> int:
    contract_path = ROOT / "delivery-contract.yaml"
    workflow_path = ROOT / "workflow.yaml"
    errors: list[str] = []
    if not contract_path.is_file():
        fail("delivery-contract.yaml missing", errors)
    if not workflow_path.is_file():
        fail("workflow.yaml missing", errors)
    if errors:
        for item in errors:
            print(f"FAIL  {item}")
        return 1

    contract = load_yaml(contract_path)
    workflow = load_yaml(workflow_path)
    # rc.9 flow/rules split: workflow.yaml holds the flow only; step rules live in the contract's `steps`
    if "nodes" in (workflow or {}):
        fail("workflow.yaml holds the flow only: move `nodes:` into delivery-contract.yaml `steps:`", errors)
    if not contract.get("steps"):
        fail("delivery-contract.yaml has no `steps:` (the step rules)", errors)
    workflow = {**(workflow or {}), "nodes": contract.get("steps") or {}}
    prove_contract(contract, errors)
    prove_workflow(workflow, errors)
    prove_guide(errors)
    prove_front_doors(errors)
    prove_lanes(contract, workflow, errors)

    if errors:
        print("FAIL  v3 contract")
        for item in errors:
            print(f"  {item}")
        return 1
    print("PASS  delivery-contract.yaml is sdd-delivery/v3")
    print("PASS  label registry (source vs projection)")
    print("PASS  artifact paths and stamp fields")
    print("PASS  initiative workflow uses v3 blocks and named skills; build-task → task → close-wave → integrate")
    print("PASS  gates, kind flows, task gates, wave sign-off, autonomy and governance agree")
    print("PASS  docs/guide.md names v3 skills, Claude Code, github")
    print("PASS  README is greenfield v3; no overview doc")
    print("PASS  records field lists and schema fixtures")
    print("PASS  artifact lifecycle walk-time vs keep-on-integration vs evidence-off-tree")
    print("PASS  close is sign-gate, no purge command, no tests of prayog's own")
    print("PASS  lanes, decision ownership, manifest vocabularies, handoff and the lock agree")
    print("PASS  workflow.yaml is flow only; step rules in the contract; graph v2 grammar valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
