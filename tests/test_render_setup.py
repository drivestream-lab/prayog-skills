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
    assert json.loads(api["files"][".github/prayog/policy.json"])["gates"]["integrate"]["decider_team"] == "pe-team"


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


def test_the_manual_steps_name_the_token_secret_and_only_the_decider_teams() -> None:
    """The setup cannot set an org secret or add people: the manifest names both, so the setup can say so and check
    them. The teams are the ones policy.json reads; a team that decides nothing (backend-devs) is not one."""
    for repo in FACTS["repos"]:
        m = render(repo)
        secret, members = m["manual_steps"]
        assert secret["kind"] == "secret" and secret["name"] == pm.contract()["bindings"]["github"]["decider_source"]["token_secret"]
        policy = json.loads(m["files"][".github/prayog/policy.json"])
        assert members["kind"] == "team-members"
        assert set(members["teams"]) == {g["decider_team"] for g in [*policy["gates"].values(), *policy["guarded_paths"]]}
        assert "backend-devs" not in members["teams"]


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
