#!/usr/bin/env python3
"""Slice 1 oracle: v3 delivery-contract.yaml and initiative workflow.yaml."""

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
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{0,19}$")
V2_LABELS = {
    "impact-map-lgtm",
    "impact-map-pending",
    "impact-map-blocked",
    "impact-map-revised",
    "impact-map-stale",
    "spec-lgtm",
    "spec-pending",
    "spec-blocked",
    "spec-revised",
    "spec-stale",
    "wave-accepted",
}
EXPECTED_GATES = ("prd", "spec", "wave", "release", "rollout", "closure")
EXPECTED_KINDS = (
    "initiative",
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
    "profile",
    "kind",
    "repo",
    "role",
    "lane",
    "model",
)
ALLOWED_LIFECYCLES = ("walk-time", "keep-on-integration", "evidence-off-tree")
# name -> (role, path, lifecycle, drop-at or None)
EXPECTED_ARTIFACTS = {
    "outline": ("meta", "docs/outline/{id}.md", "walk-time", "promote"),
    "prd": ("meta", "docs/prd/{id}.md", "walk-time", "closure"),
    "prd-candidate": ("meta", "docs/prd/{id}/{n}.md", "walk-time", "promote"),
    "readiness-report": (
        "meta",
        "docs/readiness/{id}/report.md",
        "walk-time",
        "prd-gate",
    ),
    "question-log": (
        "meta",
        "docs/readiness/{id}/questions.md",
        "walk-time",
        "prd-gate",
    ),
    "grounding-report": (
        "service",
        "docs/grounding/{id}/report.md",
        "walk-time",
        "spec-gate",
    ),
    "grounding-questions": (
        "service",
        "docs/grounding/{id}/questions.md",
        "walk-time",
        "spec-gate",
    ),
    "finding": ("meta", "docs/spike/{id}.md", "walk-time", "closure"),
    "grounding-prd": ("service", "docs/grounding/{id}/prd.md", "walk-time", "spec-gate"),
    "spec-questions": ("service", "docs/spec/{id}/questions.md", "walk-time", "spec-gate"),
    "spec-review": ("service", "docs/spec/{id}/review.md", "walk-time", "spec-gate"),
    "adr": ("service", "{adr_dir}/adr-{nnnn}-{slug}.md", "keep-on-integration", None),
    "test-cases": ("service", "docs/spec/{id}/test-cases.md", "walk-time", "last-wave"),
    "spec": ("service", "docs/spec/{id}/spec.md", "walk-time", "last-wave"),
    "work-manifest": (
        "service",
        "docs/spec/{id}/manifest.yaml",
        "walk-time",
        "last-wave",
    ),
    "migration-plan": (
        "service",
        "docs/migration/{id}.md",
        "walk-time",
        "last-wave",
    ),
    "tests": ("service", "tests/acceptance/{id}/", "walk-time", "last-wave"),
    "domain-tests": (
        "service",
        "tests/acceptance/{area}/",
        "keep-on-integration",
        None,
    ),
    "learning-log": (
        "any",
        "docs/records/{id}/learnings.yaml",
        "walk-time",
        "harvest",
    ),
    "quarantine": ("service", "tests/quarantine.yaml", "keep-on-integration", None),
    "incident": ("service", "docs/incident/{id}.md", "keep-on-integration", None),
}
WALK_TIME_ON_DEVELOP_FORBIDDEN = (
    "outline",
    "prd",
    "prd-candidate",
    "readiness-report",
    "question-log",
    "grounding-report",
    "grounding-questions",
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
        "options",
        "raiser",
        "blocks",
        "answer",
        "round",
        "applies-to",
        "kind",
    ),
    "deployment": ("commit", "environment", "started-at", "finished-at", "result"),
    "incident": ("detected-at", "restored-at", "severity", "caused-by"),
    "task-context": ("prd-sections", "spec-sections", "adrs", "code-paths"),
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
    "online-signal": (
        "skill",
        "skill-version",
        "kind",
        "repo",
        "model",
        "first-pass",
        "fix-rounds",
        "question-rounds",
        "stale",
        "escaped-defect",
    ),
}
EXPECTED_SKILLS = {
    "write-outline",
    "write-prd",
    "run-readiness",
    "ground-prd",
    "write-spec",
    "write-tests",
    "review-spec",
    "build-wave",
    "review-code",
    "close-wave",
    "sign-gate",
    "check-stale",
    "triage-item",
}
KIND_REQUIRED_SKILLS = {
    "enhancement": ("ground-prd", "write-spec", "write-tests", "build-wave", "sign-gate"),
    "initiative": (
        "write-outline",
        "write-prd",
        "run-readiness",
        "ground-prd",
        "write-spec",
        "write-tests",
        "build-wave",
        "sign-gate",
    ),
    "bug": ("write-tests", "build-wave", "sign-gate"),
    "chore": ("build-wave", "sign-gate"),
    "spike": ("triage-item",),
}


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
    for gate in EXPECTED_GATES:
        for suffix in ("approved", "revised", "stale"):
            labels.add(f"{gate}/{suffix}")
    for kind in EXPECTED_KINDS:
        labels.add(f"kind/{kind}")
    for attr in EXPECTED_ATTRS:
        labels.add(f"attr/{attr}")
    labels.add("hold")
    return labels


def prove_contract(contract: dict, errors: list[str]) -> None:
    if contract.get("id") != "sdd-delivery":
        fail(f"id is {contract.get('id')!r}, want sdd-delivery", errors)
    if contract.get("version") != 3:
        fail(f"version is {contract.get('version')!r}, want 3", errors)
    if contract.get("workflow") != "workflow.yaml":
        fail("workflow must be workflow.yaml", errors)

    for block in EXPECTED_BLOCKS:
        if block not in (contract.get("blocks") or []):
            fail(f"missing block {block}", errors)

    for gate in EXPECTED_GATES:
        check_name("gate", gate, errors)
        if gate not in (contract.get("merge_gates") or {}):
            fail(f"missing merge gate {gate}", errors)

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
    if close.get("fold-from") != "tests":
        fail("close.fold-from must be tests", errors)
    if close.get("fold-into") != "domain-tests":
        fail("close.fold-into must be domain-tests", errors)
    if close.get("area-field") != "area":
        fail("close.area-field must be area", errors)
    if close.get("area-default") != "core":
        fail("close.area-default must be core", errors)
    drop = close.get("drop")
    if not isinstance(drop, dict) or "prd-gate" not in drop:
        fail("close.drop must name prd-gate walk-time papers", errors)
    tests_entry = artifacts.get("tests") or {}
    if tests_entry.get("fold-into") != "domain-tests":
        fail("tests.fold-into must be domain-tests", errors)

    canary = contract.get("canary") or {}
    if canary.get("in-flight") != "keep-stamp":
        fail("canary.in-flight must be keep-stamp", errors)
    if canary.get("new-items") != "recorded-pin":
        fail("canary.new-items must be recorded-pin", errors)

    spec_path = (artifacts.get("spec") or {}).get("path", "")
    manifest_path = (artifacts.get("work-manifest") or {}).get("path", "")
    if Path(spec_path).parent != Path(manifest_path).parent:
        fail("spec and work-manifest must share docs/spec/{id}/", errors)

    github = contract.get("github") or {}
    labels = github.get("labels") or []
    names = {str(item.get("name") or "") for item in labels}
    expected = expected_labels()
    if names != expected:
        fail(
            f"label set mismatch extra={sorted(names - expected)} "
            f"missing={sorted(expected - names)}",
            errors,
        )
    if len(labels) != 32:
        fail(f"label count {len(labels)} != 32", errors)
    overlap = names & V2_LABELS
    if overlap:
        fail(f"v2 labels present: {sorted(overlap)}", errors)
    for item in labels:
        if not item.get("name") or not item.get("color"):
            fail(f"label missing name or color: {item!r}", errors)

    review_roles = github.get("review_roles") or {}
    for gate in EXPECTED_GATES:
        if gate not in review_roles:
            fail(f"missing review_role for {gate}", errors)

    attestation = (contract.get("records") or {}).get("attestation") or {}
    if attestation.get("location") != "approve-review-body":
        fail("attestation.location must be approve-review-body", errors)
    if attestation.get("format") != "yaml":
        fail("attestation.format must be yaml", errors)
    if attestation.get("top-level-key") != "attestation":
        fail("attestation.top-level-key must be attestation", errors)
    if attestation.get("extra-keys") != "closed":
        fail("attestation.extra-keys must be closed", errors)
    if attestation.get("pull-request") != "number":
        fail("attestation.pull-request must be number", errors)
    if attestation.get("gate") != "merge-gate-id":
        fail("attestation.gate must be merge-gate-id", errors)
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

    for gate in ("prd", "spec", "wave", "release", "closure"):
        node = nodes.get(gate) or {}
        if node.get("type") != "gate":
            fail(f"missing gate node {gate}", errors)

    if nodes.get("stop", {}).get("type") != "stop":
        fail("missing stop node", errors)

    for banned in ("prd-mark-ready", "spec-mark-ready", "wave-mark-ready"):
        if banned in nodes:
            fail(f"v3 must not have {banned}", errors)
    for action, gate in (
        ("prd-pr-action", "prd"),
        ("spec-pr-action", "spec"),
        ("wave-pr-action", "wave"),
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
        "REVIEWERS",
        "Cursor",
        "walk-time",
        "tests/acceptance/{area}",
        "initiative closure",
    ):
        if needle not in text:
            fail(f"guide.md missing {needle}", errors)
    if "/eval-skill" not in text or "/review-learnings" not in text:
        fail("guide.md missing /eval-skill or /review-learnings", errors)
    if "new items" not in text.lower() and "new items only" not in text.lower():
        fail("guide.md must say skill bumps canary new items only", errors)
    for banned in V2_LABELS:
        if banned in text:
            fail(f"guide.md still names v2 {banned}", errors)
    for banned in ("/purge", "purge-initiative"):
        if banned in text:
            fail(f"guide.md must not name {banned}", errors)


def prove_front_doors(errors: list[str]) -> None:
    """README and overview are greenfield v3; v2 lives only on docs/v2-to-v3.md."""
    delta = ROOT / "docs" / "v2-to-v3.md"
    if not delta.is_file():
        fail("docs/v2-to-v3.md missing", errors)
        return
    delta_text = delta.read_text(encoding="utf-8")
    if "v0.5.6" not in delta_text or "/prd-think" not in delta_text:
        fail("v2-to-v3.md must name the v2 pin and /prd-think", errors)
    if "tag `v0.5.6`" not in delta_text and "tag v0.5.6" not in delta_text:
        fail("v2-to-v3.md must say frozen packages live on tag v0.5.6", errors)
    if "/write-outline" not in delta_text or "No purge skill" not in delta_text:
        fail("v2-to-v3.md must name the v3 walk and no purge skill", errors)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for needle in ("sdd-delivery/v3", "/write-outline", "Claude Code", "docs/v2-to-v3.md"):
        if needle not in readme:
            fail(f"README.md missing {needle}", errors)
    for banned in V2_LABELS:
        if banned in readme:
            fail(f"README.md still names v2 {banned}", errors)
    for banned in ("/prd-think", "/spec-draft", "/pre-implement", "/purge"):
        if banned in readme:
            fail(f"README.md must stay greenfield (found {banned})", errors)

    overview = (ROOT / "docs" / "overview.md").read_text(encoding="utf-8")
    if "skills/{name}" not in overview and "skills/{name}/" not in overview:
        fail("overview.md must name skills/{name}/", errors)
    if "human-checkpoint" in overview or "wave-accepted" in overview:
        fail("overview.md must stay greenfield v3", errors)


def prove_lanes(contract: dict, workflow: dict, errors: list[str]) -> None:
    """Lanes reuse roles; ownership stays inside lanes; workflow and lock agree."""
    roles = set((contract.get("roles") or {}).get("core") or []) | set((contract.get("roles") or {}).get("optional") or [])
    lanes = contract.get("lanes") or {}
    if set(lanes) != {"pm", "spec", "implement", "ops"}:
        fail(f"lanes are {sorted(lanes)}, expected pm, spec, implement, ops", errors)
    skill_dirs = {p.parent.name for p in (ROOT / "skills").rglob("SKILL.md")}
    lane_of: dict[str, str] = {}
    for lane, spec in lanes.items():
        check_name("lane", lane, errors)
        for persona in spec.get("personas") or []:
            if persona not in roles:
                fail(f"lane {lane} persona {persona!r} is not a contract role", errors)
        for skill in spec.get("skills") or []:
            if skill not in skill_dirs:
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
    points = close.get("drop_points") or {}
    for key in set(close.get("drop") or {}) | {a.get("drop-at") for a in (contract.get("artifacts") or {}).values()
                                                 if a.get("drop-at")}:
        dp = points.get(key)
        if not isinstance(dp, dict):
            fail(f"drop point {key!r} names no workflow step (close.drop_points)", errors)
        elif dp.get("outcome") not in ((nodes.get(dp.get("node")) or {}).get("outcomes") or {}):
            fail(f"drop point {key!r} → {dp.get('node')}/{dp.get('outcome')} is not a workflow outcome", errors)
    # programme structure: branches, repo layout, reviewers, rulesets
    roles_ = set((contract.get("branches") or {}).get("roles") or {})
    if roles_ != {"integration", "release"}:
        fail("branches.roles must be integration and release", errors)
    for gate, g in (contract.get("merge_gates") or {}).items():
        into = str(g.get("merge", "")).rsplit("-into-", 1)[-1]
        if into not in roles_:
            fail(f"merge_gates.{gate}.merge must merge into a branch role, not {into!r}", errors)
    if "{kind}" not in str((contract.get("branches") or {}).get("work")) or "{id}" not in str((contract.get("branches") or {}).get("work")):
        fail("branches.work names {kind} and {id}", errors)
    repo_roles = set(contract.get("repo_roles") or [])
    deciders = set((contract.get("roles") or {}).get("deciders") or [])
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
    gh = contract.get("github") or {}
    revs = gh.get("reviewers") or {}
    if set(revs) != repo_roles:
        fail("github.reviewers covers every repo role", errors)
    for r, rules in revs.items():
        for rule in rules or []:
            if rule.get("decider") not in deciders:
                fail(f"github.reviewers.{r}: {rule.get('decider')!r} is not a decider", errors)
            if rule.get("mode") not in ("blocking", "advisory"):
                fail(f"github.reviewers.{r}: mode is blocking or advisory", errors)
            if rule.get("path") == "*" and rule.get("mode") == "blocking":
                fail(f"github.reviewers.{r}: a catch-all is advisory only", errors)
            pth = str(rule.get("path"))
            if pth not in ("*", ".github/workflows/") and not any(p.startswith(pth) for p in art_paths.get(r, [])):
                fail(f"github.reviewers.{r}: {pth} is no artifact's home for that role", errors)
    rs = gh.get("rulesets") or {}
    if set(rs) - {"common"} != set(contract.get("enforcement_profiles") or []):
        fail("github.rulesets has one entry per enforcement profile plus common", errors)
    if set((rs.get("common") or {}).get("role_checks") or {}) != roles_:
        fail("github.rulesets.common.role_checks names the required checks of every branch role", errors)
    for prof in contract.get("enforcement_profiles") or []:
        for k in ("required_approvals", "require_code_owner_reviews", "required_status_checks"):
            if k not in (rs.get(prof) or {}):
                fail(f"github.rulesets.{prof} needs {k}", errors)
    # loops (#89): every judge declares its own loop; defaults carry no max-rounds
    for lane, spec in (contract.get("lanes") or {}).items():
        j = spec.get("judge")
        if j and lane in ("pm", "spec") and not ((workflow.get("nodes") or {}).get(j) or {}).get("loop"):
            fail(f"workflow node {j} (judge of {lane}) declares its own loop", errors)
    if "max-rounds" in (contract.get("defaults") or {}) or "max-rounds" in (workflow.get("defaults") or {}):
        fail("defaults carry no max-rounds: every author-judge loop declares its own loop", errors)
    # reviewer semantics per profile (#90)
    if set(((contract.get("github") or {}).get("reviewer_met_by")) or {}) != set(contract.get("enforcement_profiles") or []):
        fail("github.reviewer_met_by says how a blocking line is met for every enforcement profile", errors)
    # handoff_from (#92): every pm / spec step names the artifact carrying its handoff
    arts = set(contract.get("artifacts") or {})
    for name, n in (workflow.get("nodes") or {}).items():
        if n.get("type") == "skill" and n.get("lane") in ("pm", "spec"):
            hf = n.get("handoff_from")
            vals = list(hf.values()) if isinstance(hf, dict) else [hf]
            if not hf or any(v not in arts for v in vals):
                fail(f"workflow node {name} names handoff_from artifact(s) of the contract", errors)
            if isinstance(hf, dict) and not set(hf) <= set(n.get("outcomes") or {}):
                fail(f"workflow node {name}: handoff_from keys are its outcomes", errors)
    # forge actions and the board
    actions = set(contract.get("forge_actions") or [])
    used = {n["forge"]["action"] for n in (workflow.get("nodes") or {}).values()
            if isinstance(n.get("forge"), dict) and n["forge"].get("action")}
    if not used <= actions:
        fail(f"workflow forge actions {sorted(used - actions)} are not in forge_actions", errors)
    board = contract.get("board") or {}
    syncing = {name for name, n in (workflow.get("nodes") or {}).items()
               if isinstance(n.get("forge"), dict) and n["forge"].get("sync_board")}
    if syncing and "sync_board" not in actions:
        fail("steps carry sync_board but forge_actions lacks it", errors)
    states = list(board.get("states") or [])
    if not set(board.get("closed") or []) <= set(states):
        fail("board.closed must be board states", errors)
    for kind, t in (board.get("tickets") or {}).items():
        if t.get("repo_role") not in repo_roles:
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
    for sample in ("INIT-FX-030", "INIT-ORANGE-023", "demo-item-a1b2"):
        if not item.fullmatch(sample):
            fail(f"item_id.pattern rejects {sample!r}", errors)
    vocab = (contract.get("manifest") or {}).get("vocab") or {}
    # each judge / verdict vocabulary maps to outcomes the workflow node has
    for key, vocab_key, extra, node in (("readiness_outcome", "recommend_action", set(), "run-readiness"),
                                        ("ground_outcome", "ground_verdict", {"prd-findings"}, "ground-prd"),
                                        ("review_outcome", "review_action", set(), "review-spec")):
        mapping = (contract.get("handoff") or {}).get(key) or {}
        if set(mapping) != set(vocab.get(vocab_key) or []) | extra:
            fail(f"handoff.{key} must map every {vocab_key}{' and ' + ', '.join(sorted(extra)) if extra else ''}", errors)
        outcomes = (nodes.get(node) or {}).get("outcomes") or {}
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
    import subprocess
    res = subprocess.run([sys.executable, str(ROOT / "scripts" / "gen_contract_lock.py"), "--check"],
                         capture_output=True, text=True)
    if res.returncode != 0:
        fail(res.stdout.strip() or "delivery-contract.lock.json is stale", errors)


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
    print("PASS  32 derived labels, no v2 names")
    print("PASS  artifact paths and stamp fields")
    print("PASS  initiative workflow uses v3 blocks and named skills")
    print("PASS  docs/guide.md names v3 skills, Claude Code, github, REVIEWERS")
    print("PASS  README and overview are greenfield v3; delta is docs/v2-to-v3.md")
    print("PASS  records field lists and schema fixtures")
    print("PASS  artifact lifecycle walk-time vs keep-on-integration vs evidence-off-tree")
    print("PASS  close is sign-gate, no purge command, fold tests into domain-tests")
    print("PASS  lanes, decision ownership, manifest vocabularies, handoff and the lock agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
