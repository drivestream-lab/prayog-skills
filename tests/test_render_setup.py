"""The setup renderer (prayog render-setup): example facts → golden manifests (tests/fixtures/setup/, which the
setup tool reuses); the manifest's shape keeps its manifest_schema until a rename or removal bumps it; every
refusal names its fix. Regenerate the goldens with PRAYOG_UPDATE_GOLDEN=1."""
from __future__ import annotations

import copy
import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from prayog import delivery
from prayog import manifest as pm
from prayog.commands import render_setup

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "docs" / "examples"
GOLDEN = ROOT / "tests" / "fixtures" / "setup"
FACTS = json.loads((EXAMPLES / "setup-facts.json").read_text(encoding="utf-8"))
UPDATE = os.environ.get("PRAYOG_UPDATE_GOLDEN") == "1"


def shape(node, at: str = "") -> set[str]:
    """The manifest's key paths (a file's path and text are data, not shape)."""
    out: set[str] = set()
    if isinstance(node, dict):
        for k, v in node.items():
            p = f"{at}.{k}" if at else str(k)
            out.add(p)
            if p != "files":
                out |= shape(v, p)
    elif isinstance(node, list):
        for v in node:
            out |= shape(v, f"{at}[]")
    return out


def render(repo: str, facts: dict | None = None, meta: Path = EXAMPLES) -> dict:
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "facts.json"
        f.write_text(json.dumps(facts or FACTS), encoding="utf-8")
        return render_setup.render(f, meta, repo)


@pytest.mark.parametrize("repo", sorted(FACTS["repos"]))
def test_the_manifest_matches_its_golden(repo) -> None:
    got = render(repo)
    path = GOLDEN / f"{repo}.json"
    if UPDATE:
        GOLDEN.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8")
    assert got == json.loads(path.read_text(encoding="utf-8")), f"re-run with PRAYOG_UPDATE_GOLDEN=1 if {repo} changed on purpose"


def test_a_rename_or_removal_in_the_manifest_bumps_manifest_schema() -> None:
    lock = pm.contract()
    now = set().union(*(shape(render(r)) for r in FACTS["repos"]))
    snap_file = GOLDEN / "manifest-shape.json"
    snap = json.loads(snap_file.read_text(encoding="utf-8")) if snap_file.is_file() else {}
    gone = sorted(set(snap.get("paths") or []) - now)
    assert not (gone and snap.get("manifest_schema") == lock["manifest_schema"]), \
        f"the manifest no longer has {gone[:5]}: bump manifest_schema in delivery-contract.yaml"
    if UPDATE:
        snap_file.write_text(json.dumps({"manifest_schema": lock["manifest_schema"], "paths": sorted(now)}, indent=0) + "\n")
    assert snap.get("manifest_schema") == lock["manifest_schema"] and set(snap["paths"]) == now, \
        "the manifest's shape changed: re-run with PRAYOG_UPDATE_GOLDEN=1"


def test_the_meta_repo_carries_programme_json_and_the_lanes_facts() -> None:
    m = render("example-meta")
    prog = json.loads(m["files"][".prayog/programme.json"])
    assert prog["repos"]["example-api"] == {"role": "service", "stack": "python-backend", "status": "live",
                                            "required_checks": {"feature": ["pytest"]}, "check_apps": {}}
    assert prog["branches"]["integration"] == "develop" and ".harness/profile.yaml" not in m["files"]
    api = render("example-api")
    assert ".prayog/programme.json" not in api["files"] and api["skills"]["extra"] == ["test-driven-development"]
    assert json.loads(api["files"][".github/prayog/policy.json"])["deciders"]["release-decider"] == "pe-team"


def test_the_setup_change_request_is_a_branch_the_integration_branch_accepts() -> None:
    """The setup's pull request is a harness work branch: the branch checks accept it into the integration branch
    and the harness gate signs it. A branch of the setup's own (setup/…) is accepted by no role."""
    lock = pm.contract()
    for repo in FACTS["repos"]:
        cr = render(repo)["change_request"]
        policy = json.loads(render(repo)["files"][".github/prayog/policy.json"])
        assert cr == {"kind": "harness", "branch": "harness/{id}"}
        assert "work" in policy["branches"]["accepts"]["integration"] and policy["branches"]["work"] == "{kind}/{id}"
        assert lock["gates"]["harness"]["merge"] == {"from": "work", "into": "integration"}
        assert not any(str(v).startswith("setup/") for v in policy["branches"].values())


def test_the_manual_step_names_only_the_teams_that_approve() -> None:
    """The setup cannot add people: the manifest names the teams whose members approve on the repo (team_access),
    so the setup can say so. A team that decides nothing (backend-devs) is not one; there is no secret."""
    for repo in FACTS["repos"]:
        m = render(repo)
        (members,) = m["manual_steps"]
        assert members["kind"] == "team-members" and members["teams"] == sorted(m["github"]["team_access"])
        assert "backend-devs" not in members["teams"]


def test_each_approving_team_gets_write_access_by_repo_role() -> None:
    """GitHub counts an approval only from someone with write access: each decider team whose gate merges on the
    repo's role gets push (the intent decider approves the prd in meta only)."""
    assert render("example-meta")["github"]["team_access"] == {"pe-team": "push", "pm-team": "push"}
    assert render("example-api")["github"]["team_access"] == {"pe-team": "push"}
    assert render("example-design")["github"]["team_access"] == {"pe-team": "push", "pm-team": "triage"}
    lock = pm.contract()["bindings"]["github"]["team_access"]["roles"]
    assert "intent-decider" in lock["meta"] and "intent-decider" not in lock["service"]
    # the PM team reads the design repo and the design team reads meta; neither approves there
    assert lock["solution-design"]["intent-decider"] == "triage" and lock["meta"]["design-decider"] == "triage"


def test_the_design_repo_holds_the_design_lanes_only() -> None:
    """solution-design is no app: no task or wave labels, no spec, task, wave or integrate gate, no issue forms
    (no item is filed there), its own profile, layout and code owners."""
    m = render("example-design")
    policy = json.loads(m["files"][".github/prayog/policy.json"])
    assert sorted(policy["gates"]) == ["closure", "harness", "plan", "release", "solution", "ux"]
    assert not {"task/verified", "wave/accepted"} & {lab["name"] for lab in m["labels"]}
    assert policy["required_labels"] == {} and policy["repo_role"] == "solution-design"
    assert not [f for f in m["files"] if f.startswith(".github/ISSUE_TEMPLATE/") and f != ".github/ISSUE_TEMPLATE/config.yml"]
    assert m["skills"]["profile"] == "solution-design" and "map-impact" in m["skills"]["skills"]
    assert m["folders"] == ["docs/impact", "docs/solution", "docs/plan", "docs/ux"]
    assert "/docs/plan/ @example-org/pe-team" in m["files"][".github/CODEOWNERS"]
    assert "/docs/ux/ @example-org/pe-team" in m["files"][".github/CODEOWNERS"]       # the design decider's
    meta = render("example-meta")
    assert "map-impact" not in meta["skills"]["skills"]
    assert not {"solution", "plan", "ux"} & set(json.loads(meta["files"][".github/prayog/policy.json"])["gates"])


def test_each_repos_closure_drops_only_its_own_roles_papers() -> None:
    """policy.json gates.closure.drops per repo: meta the PRD, solution-design the impact map, solution, plan and
    the UX lane papers that survive their gate; a service holds nothing to closure (its papers leave at the
    integrate gate)."""
    drops = {r: json.loads(render(r)["files"][".github/prayog/policy.json"])["gates"]["closure"]["drops"]
             for r in ("example-meta", "example-design", "example-api")}
    assert drops == {"example-meta": ["docs/prd/{id}.md"],
                     "example-design": ["docs/impact/{id}.md", "docs/solution/{id}.md", "docs/plan/{id}.md",
                                        "docs/ux/{id}.md", "docs/ux/{id}/ux-brief.md",
                                        "docs/ux/{id}/prototype-manifest.md", "docs/ux/{id}/test-plan.md",
                                        "docs/ux/{id}/validation-report.md",
                                        "docs/reports/{id}-UX-{report_name}-{version}.md"],
                     "example-api": []}
    integrate = json.loads(render("example-api")["files"][".github/prayog/policy.json"])["gates"]["integrate"]["drops"]
    assert "docs/spec/{id}/spec.md" in integrate


def test_a_lane_branch_is_accepted_only_in_the_design_repo() -> None:
    """The branch kinds a repo takes are those its own gates merge from: a lane branch only in solution-design, a
    task or closeout branch only in an app repo; the design repo takes lane and closure branches (and the setup's
    harness work branch)."""
    from prayog.rules import policy as rules
    cfg = {r: json.loads(render(r)["files"][".github/prayog/policy.json"]) for r in FACTS["repos"]}
    lane, task = "initiative/INIT-EX-001-solution", "initiative/INIT-EX-001-TSK-W1-01"
    assert rules.branch_name_verdict(lane, "develop", cfg["example-design"])[0]
    for other in ("example-meta", "example-api"):
        assert not rules.branch_name_verdict(lane, "develop", cfg[other])[0], other
    assert rules.branch_name_verdict(task, "feature/INIT-EX-001", cfg["example-api"])[0]
    for other in ("example-meta", "example-design"):
        assert not rules.branch_name_verdict(task, "feature/INIT-EX-001", cfg[other])[0], other
    assert cfg["example-design"]["branches"]["accepts"]["integration"] == ["work", "lane", "closure"]


def test_no_workflow_approves_a_pull_request() -> None:
    for repo in FACTS["repos"]:
        assert render(repo)["github"]["workflow_permissions"] == {"can_approve_pull_request_reviews": False}


def test_every_ruleset_needs_one_approval_of_the_last_push_and_the_prayog_check() -> None:
    for repo in FACTS["repos"]:
        for rs in render(repo)["github"]["rulesets"]:
            rules = {r["type"]: r.get("parameters") for r in rs["rules"]}
            assert rs["bypass"] == []
            assert {k: rules["pull_request"][k] for k in ("required_approving_review_count", "require_last_push_approval",
                                                          "dismiss_stale_reviews_on_push", "require_code_owner_review",
                                                          "allowed_merge_methods")} == \
                {"required_approving_review_count": 1, "require_last_push_approval": True,
                 "dismiss_stale_reviews_on_push": True, "require_code_owner_review": False,
                 "allowed_merge_methods": ["merge"]}
            assert {"context": "prayog", "app": "github-actions"} in \
                rules["required_status_checks"]["required_status_checks"]


def test_only_the_release_ruleset_names_its_reviewers_the_release_team() -> None:
    for repo in FACTS["repos"]:
        by_role = {rs["name"].rsplit("-", 1)[-1]: {r["type"]: r.get("parameters") for r in rs["rules"]}
                   for rs in render(repo)["github"]["rulesets"]}
        for role in ("integration", "feature"):
            assert "required_reviewers" not in by_role[role]["pull_request"], (repo, role)
        assert by_role["release"]["pull_request"]["required_reviewers"] == \
            [{"team": "pe-team", "file_patterns": ["*"], "minimum_approvals": 1}], repo


def test_one_workflow_on_the_automatic_token() -> None:
    m = render("example-api")
    flows = [p for p in m["files"] if p.startswith(".github/workflows/")]
    assert flows == [".github/workflows/prayog.yml"]
    text = m["files"][flows[0]]
    assert "pull_request_target" in text and "secrets." not in text and "environment:" not in text


def test_a_rendered_file_no_owned_glob_covers_is_refused(monkeypatch) -> None:
    from prayog.setup import github
    real = github.owned
    monkeypatch.setattr(github, "owned", lambda lock, role: [g for g in real(lock, role) if "prayog*" not in g])
    refused("renders .github/workflows/prayog.yml, which no owned glob covers")


def test_wave_signoff_label_makes_the_closeout_require_wave_accepted() -> None:
    with tempfile.TemporaryDirectory() as d:
        meta = Path(d)
        shutil.copytree(EXAMPLES / ".prayog", meta / ".prayog")
        f = meta / ".prayog" / "delivery-example-org.yaml"
        f.write_text(f.read_text().replace("task_gate: verified", "task_gate: verified, wave_signoff: label"))
        m = render("example-api", meta=meta)
    policy = json.loads(m["files"][".github/prayog/policy.json"])
    assert policy["required_labels"] == {"task": ["task/verified"], "closeout": ["wave/accepted"]}


def test_an_unknown_stack_mounts_the_generic_profile_with_a_warning() -> None:
    facts = copy.deepcopy(FACTS)
    facts["repos"]["example-api"]["stack"] = "cobol-batch"
    m = render("example-api", facts)
    assert m["skills"]["profile"] == "generic" and any("cobol-batch" in w for w in m["warnings"])


def test_the_repos_own_ci_checks_are_required_unless_the_delivery_file_sets_them() -> None:
    with tempfile.TemporaryDirectory() as d:
        meta = Path(d)
        shutil.copytree(EXAMPLES / ".prayog", meta / ".prayog")
        f = meta / ".prayog" / "delivery-example-org.yaml"
        f.write_text(f.read_text().replace(", required_checks: {feature: [pytest]}", ""))
        m = render("example-api", meta=meta)
    feature = next(b for b in m["protected_branches"] if b["role"] == "feature")
    assert {"context": "ci", "app": "github-actions"} in feature["required_checks"]


def refused(match: str, facts: dict | None = None, repo: str = "example-api", meta: Path = EXAMPLES) -> None:
    with pytest.raises(delivery.DeliveryError, match=match) as err:
        render(repo, facts, meta)
    assert " — " in str(err.value)


def test_an_unsupported_code_host_is_refused() -> None:
    refused("not supported", {**FACTS, "code_host": "gitlab"})


def test_a_repo_the_facts_do_not_list_is_refused() -> None:
    refused("not a repo of the setup facts", repo="example-web")
    facts = copy.deepcopy(FACTS)
    del facts["repos"]["example-api"]
    refused("services.example-api: is not a repo of the programme", facts, repo="example-meta")
    facts["repos"]["example-api"] = FACTS["repos"]["example-api"]
    with tempfile.TemporaryDirectory() as d:
        meta = Path(d)
        shutil.copytree(EXAMPLES / ".prayog", meta / ".prayog")
        f = meta / ".prayog" / "delivery-example-org.yaml"
        f.write_text(f.read_text().replace("  example-meta: {code: META}", "  example-meta: {code: META}\n  example-web: {code: WEB}"))
        refused("delivery.repos.example-web: is not a repo of the programme", meta=meta)


def test_an_invalid_delivery_key_or_an_unknown_team_is_refused() -> None:
    with tempfile.TemporaryDirectory() as d:
        meta = Path(d)
        shutil.copytree(EXAMPLES / ".prayog", meta / ".prayog")
        f = meta / ".prayog" / "delivery-example-org.yaml"
        f.write_text(f.read_text().replace("task_gate: verified", "task_gate: paired"))
        refused("task_gate: 'paired' is invalid", meta=meta)
    refused("team 'pe-team' is not in the setup facts", {**FACTS, "teams": ["pm-team", "backend-devs"]})


def test_a_stack_skill_the_pin_does_not_carry_is_refused() -> None:
    with tempfile.TemporaryDirectory() as d:
        meta = Path(d)
        shutil.copytree(EXAMPLES / ".prayog", meta / ".prayog")
        f = meta / ".prayog" / "delivery-example-org.yaml"
        f.write_text(f.read_text().replace("skills: [test-driven-development]", "skills: [test-driven-developmnt]"))
        refused("'test-driven-developmnt' is not a community skill this pin carries", meta=meta)


def test_an_external_repo_is_not_set_up() -> None:
    facts = copy.deepcopy(FACTS)
    facts["repos"]["example-api"]["status"] = "external"
    refused("is external", facts)
