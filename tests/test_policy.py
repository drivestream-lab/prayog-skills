"""The `prayog` check, offline: every verdict from policy.json (as the setup renders it) and the facts; then the
GitHub adapter against a fake forge."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from prayog.ci import github as pg  # noqa: E402
from prayog.rules import policy as pe  # noqa: E402
from prayog.rules.policy import Facts  # noqa: E402

GOLDEN = ROOT / "tests" / "fixtures" / "setup"
HEAD = "a" * 40
ITEM = "INIT-EX-001"
WORK = f"initiative/{ITEM}"
TASK = f"initiative/{ITEM}-TSK-W1-01"
CLOSEOUT = f"initiative/{ITEM}-W1"
INTEGRATE = f"initiative/{ITEM}-integrate"
CLOSURE = f"initiative/{ITEM}-closure"
FEATURE = f"feature/{ITEM}"
VERIFIED = "task/verified"


def cfg(repo: str = "example-api") -> dict:
    """policy.json exactly as the setup renders it (the golden manifests, tests/test_render_setup.py)."""
    manifest = json.loads((GOLDEN / f"{repo}.json").read_text(encoding="utf-8"))
    return pe.check_config(json.loads(manifest["files"][".github/prayog/policy.json"]))


def facts(head_ref: str, base_ref: str, **kw) -> Facts:
    kw.setdefault("commits", [{"sha": "c" * 40, "author": "dev", "committer": "dev", "parents": ["x"]}])
    return Facts(number=7, head_sha=HEAD, head_ref=head_ref, base_ref=base_ref, opener=kw.pop("opener", "dev"), **kw)


def labelled(label: str, by: str) -> dict:
    return {"labels": [label], "label_events": [{"event": "labeled", "label": label, "actor": by}]}


def codes(v: pe.Verdict) -> set[str]:
    return {n.split(":", 1)[0] for n in v.needs}


# ── routing ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("ref, want", [
    (WORK, {"type": "work", "kind": "initiative", "id": ITEM}),
    (TASK, {"type": "task", "kind": "initiative", "id": ITEM, "task": "TSK-W1-01", "wave": "1"}),
    (CLOSEOUT, {"type": "closeout", "kind": "initiative", "id": ITEM, "wave": "1"}),
    (INTEGRATE, {"type": "integrate", "kind": "initiative", "id": ITEM}),
    (CLOSURE, {"type": "closure", "kind": "initiative", "id": ITEM}),
    (FEATURE, {"type": "feature", "id": ITEM}),
    ("develop", {"type": "integration"}),
])
def test_branches_classify_from_the_contract(ref, want) -> None:
    assert pe.classify(ref, cfg()) == want


def test_a_closure_branch_is_its_own_route_never_guessed_from_the_files() -> None:
    """{kind}/{id}-closure leads to the closure gate; the work branch to the repo's own gate (spec in a service
    repo, prd in meta), a lane branch to its lane's gate in the solution-design repo only, whatever the pull
    request changes."""
    c = cfg()
    assert pe.gates_for(c, pe.classify(CLOSURE, c), "integration") == ["closure"]
    assert pe.gates_for(c, pe.classify(WORK, c), "integration") == ["spec"]
    m = cfg("example-meta")
    assert pe.gates_for(m, pe.classify(CLOSURE, m), "integration") == ["closure"]
    assert pe.gates_for(m, pe.classify(WORK, m), "integration") == ["prd"]
    assert pe.gates_for(m, pe.classify(f"{WORK}-solution", m), "integration") == []
    d = cfg("example-design")
    assert pe.gates_for(d, pe.classify(CLOSURE, d), "integration") == ["closure"]
    assert pe.gates_for(d, pe.classify(f"{WORK}-solution", d), "integration") == ["solution"]
    assert pe.gates_for(d, pe.classify(f"{WORK}-plan", d), "integration") == ["plan"]


@pytest.mark.parametrize("head, base", [
    ("my-fix", "develop"),                         # no branch kind
    (TASK, "develop"),                             # a task merges into its feature branch only
    (FEATURE, "develop"),                          # feature merges through its integrate branch
    (WORK, "main"),                                # main accepts the integration branch only
    ("initiative/INIT-EX-002-TSK-W1-01", FEATURE),  # another item's task
    ("initiative/BUG-API-12", "develop"),          # the id is not an initiative id
])
def test_a_branch_the_base_does_not_accept_is_wrong_branch(head, base) -> None:
    v = pe.evaluate(cfg(), facts(head, base))
    assert not v.ok and codes(v) == {"wrong-branch"}, v.why


def test_an_integrate_head_must_contain_the_feature_tip() -> None:
    c = cfg()
    v = pe.evaluate(c, facts(INTEGRATE, "develop", tips={FEATURE: ("f" * 40, False)}))
    assert codes(v) == {"feature-not-contained"} and "ffffff" in v.why
    assert pe.evaluate(c, facts(INTEGRATE, "develop", tips={FEATURE: ("f" * 40, True)})).ok
    assert pe.evaluate(c, facts(INTEGRATE, "develop", tips={})).ok  # feature/{id} gone: nothing to contain


def test_two_gates_on_one_route_refuse_rather_than_guess() -> None:
    c = cfg()
    c["gates"]["shadow"] = dict(c["gates"]["spec"])
    c["kind_gates"]["initiative"].append("shadow")
    v = pe.evaluate(c, facts(WORK, "develop"))
    assert codes(v) == {"ambiguous-route"} and "spec and shadow" in v.why


def test_an_ungoverned_base_is_not_applicable() -> None:
    v = pe.evaluate(cfg(), facts("anything", "docs-site"))
    assert v.ok and v.why.startswith(pe.NA)


# ── labels ───────────────────────────────────────────────────────────────────


def test_a_task_pr_needs_task_verified() -> None:
    v = pe.evaluate(cfg(), facts(TASK, FEATURE))
    assert codes(v) == {"missing-label"} and VERIFIED in v.why


def test_task_verified_by_someone_who_is_not_an_author_passes() -> None:
    v = pe.evaluate(cfg(), facts(TASK, FEATURE, **labelled(VERIFIED, "qa")))
    assert v.ok and f"{VERIFIED} by qa" in v.why


@pytest.mark.parametrize("by, commits", [
    ("dev", None),                                                            # the opener
    ("co", [{"sha": "c" * 40, "author": "co", "committer": "dev", "parents": ["x"]}]),   # a commit author
    ("ci-bot", [{"sha": "c" * 40, "author": "dev", "committer": "ci-bot", "parents": ["x"]}]),  # a committer
])
def test_a_label_added_by_an_author_is_refused(by, commits) -> None:
    kw = {"commits": commits} if commits else {}
    v = pe.evaluate(cfg(), facts(TASK, FEATURE, **labelled(VERIFIED, by), **kw))
    assert codes(v) == {"label-by-author"}, v.why


def test_a_bot_counts_the_same_as_a_person() -> None:
    """An agent that opened or committed is an author: its label is refused; one that did not, counts."""
    bot = "build-bot[bot]"
    assert codes(pe.evaluate(cfg(), facts(TASK, FEATURE, opener=bot, **labelled(VERIFIED, bot)))) == {"label-by-author"}
    assert pe.evaluate(cfg(), facts(TASK, FEATURE, **labelled(VERIFIED, bot))).ok


def test_a_label_no_event_names_is_refused() -> None:
    v = pe.evaluate(cfg(), facts(TASK, FEATURE, labels=[VERIFIED]))
    assert codes(v) == {"unattributed-label"}


def test_a_commit_with_no_github_author_fails_closed() -> None:
    v = pe.evaluate(cfg(), facts(TASK, FEATURE, commits=[{"sha": "d" * 40, "author": None, "parents": ["x"]}],
                                 **labelled(VERIFIED, "qa")))
    assert codes(v) == {"unattributed-commit"}


def test_a_github_merge_is_no_authorship() -> None:
    merge = {"sha": "e" * 40, "author": "qa", "committer": "web-flow", "github_signed": True, "parents": ["x", "y"]}
    plain = {"sha": "c" * 40, "author": "dev", "committer": "dev", "parents": ["x"]}
    assert pe.evaluate(cfg(), facts(TASK, FEATURE, commits=[plain, merge], **labelled(VERIFIED, "qa"))).ok
    local = dict(merge, committer="qa", github_signed=False)
    assert codes(pe.evaluate(cfg(), facts(TASK, FEATURE, commits=[plain, local], **labelled(VERIFIED, "qa")))) == \
        {"label-by-author"}


def test_the_closeout_needs_wave_accepted_only_when_the_repo_signs_waves_by_label() -> None:
    c = cfg()
    assert pe.evaluate(c, facts(CLOSEOUT, FEATURE)).ok  # wave_signoff none
    c["required_labels"]["closeout"] = ["wave/accepted"]
    assert codes(pe.evaluate(c, facts(CLOSEOUT, FEATURE))) == {"missing-label"}
    assert pe.evaluate(c, facts(CLOSEOUT, FEATURE, **labelled("wave/accepted", "lead"))).ok


# ── papers ───────────────────────────────────────────────────────────────────


def test_a_gate_pr_with_its_papers_still_at_the_head_is_refused() -> None:
    c = cfg()
    report = f"docs/grounding/{ITEM}/report.md"
    assert report in pe.wanted_drops(c, WORK, "develop")
    v = pe.evaluate(c, facts(WORK, "develop", present={report}))
    assert codes(v) == {"undropped-papers"} and report in v.why
    assert pe.evaluate(c, facts(WORK, "develop", present=set())).ok


def test_a_closure_in_the_design_repo_drops_the_design_papers_a_stopped_item_left() -> None:
    """The solution-design repo's closure pull request wants its own role's papers gone (never meta's PRD), and a
    stopped item's leftovers (a candidate, the evaluation) may leave with them: deleting is never refused."""
    d = cfg("example-design")
    want = pe.wanted_drops(d, CLOSURE, "develop")
    assert want == sorted([f"docs/impact/{ITEM}.md", f"docs/solution/{ITEM}.md", f"docs/plan/{ITEM}.md",
                           f"docs/ux/{ITEM}.md", f"docs/ux/{ITEM}/ux-brief.md",
                           f"docs/ux/{ITEM}/prototype-manifest.md", f"docs/ux/{ITEM}/test-plan.md",
                           f"docs/ux/{ITEM}/validation-report.md"])
    assert f"docs/prd/{ITEM}.md" not in want and f"docs/prd/{ITEM}.md" in pe.wanted_drops(cfg("example-meta"),
                                                                                         CLOSURE, "develop")
    gone = [{"filename": p, "status": "removed"} for p in [*want, f"docs/solution/{ITEM}/1.md"]]
    assert pe.evaluate(d, facts(CLOSURE, "develop", files=gone, present=set())).ok
    v = pe.evaluate(d, facts(CLOSURE, "develop", present={f"docs/solution/{ITEM}.md"}))
    assert codes(v) == {"undropped-papers"}


# ── harness ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("path", [".github/workflows/ci.yml", ".prayog/repo.yaml"])
def test_a_harness_path_changes_only_from_a_harness_branch(path) -> None:
    files = [{"filename": path, "status": "modified"}]
    v = pe.evaluate(cfg(), facts(TASK, FEATURE, files=files, **labelled(VERIFIED, "qa")))
    assert codes(v) == {"harness-path"}
    assert pe.evaluate(cfg(), facts("harness/HARNESS-EX-001", "develop", files=files)).ok
    assert pe.evaluate(cfg(), facts("develop", "main", files=files)).ok  # checked where it came in
    assert pe.evaluate(cfg(), facts(TASK, FEATURE, files=[{"filename": "config/app.yml", "status": "added"}],
                                    **labelled(VERIFIED, "qa"))).ok


# ── hold ─────────────────────────────────────────────────────────────────────


def test_the_hold_label_blocks() -> None:
    v = pe.evaluate(cfg(), facts(WORK, "develop", **labelled("hold", "pm")))
    assert codes(v) == {"held"} and "pm added hold" in v.why


# ── configuration and status ─────────────────────────────────────────────────


@pytest.mark.parametrize("doc, said", [({"schema_version": 2}, "an older schema"), ([], "not a JSON object"),
                                       ({"schema_version": 9}, "an unknown schema")])
def test_a_policy_json_of_another_schema_names_the_fix(doc, said) -> None:
    with pytest.raises(pe.ConfigError) as e:
        pe.check_config(doc)
    assert said in str(e.value) and pe.HARNESS_FIX in str(e.value)


def test_status_descriptions_fit_githubs_140_characters() -> None:
    assert len(pe.description("word " * 60)) <= pe.STATUS_MAX


# ── the GitHub adapter ───────────────────────────────────────────────────────


class FakeGitHub(pg.GitHub):
    def __init__(self, tmp: Path, config: dict | None, pr: dict, fail: bool = False) -> None:
        path = tmp / "policy.json"
        if config is not None:
            path.write_text(json.dumps(config), encoding="utf-8")
        super().__init__("token", "example-org/example-api", policy_path=str(path))
        self.pr, self.fail, self.calls, self.posted = pr, fail, [], []

    def req(self, method, path, body=None, params=None):
        self.calls.append((method, path))
        if self.fail and path.endswith("/events"):
            raise RuntimeError("api down")
        if method == "DELETE":
            name = path.rsplit("/", 1)[1].replace("%2F", "/")
            self.pr["labels"] = [lb for lb in self.pr["labels"] if lb["name"] != name]
            return {}
        if method == "POST":
            self.posted.append(body)
            return {}
        if path.endswith(f"/pulls/{self.pr['number']}"):
            return copy.deepcopy(self.pr)
        if path.endswith("/events"):
            return [{"event": "labeled", "label": {"name": VERIFIED}, "actor": {"login": "qa"}}]
        if path.endswith("/commits"):
            return [{"sha": "c" * 40, "author": {"login": "dev"}, "committer": {"login": "dev"}, "parents": [{}]}]
        return []


def pr(labels=(VERIFIED,)) -> dict:
    return {"number": 7, "head": {"sha": HEAD, "ref": TASK}, "base": {"ref": FEATURE}, "user": {"login": "dev"},
            "labels": [{"name": n} for n in labels]}


def test_a_push_removes_task_verified_then_the_check_fails(tmp_path) -> None:
    gh = FakeGitHub(tmp_path, cfg(), pr())
    assert pg.run(gh, {"action": "synchronize", "pull_request": pr()}, "url") == 0
    assert ("DELETE", "/repos/example-org/example-api/issues/7/labels/task%2Fverified") in gh.calls
    assert gh.posted[-1]["state"] == "failure" and gh.posted[-1]["context"] == "prayog"
    assert "missing-label" in gh.posted[-1]["description"]


def test_a_label_event_re_evaluates_and_passes(tmp_path) -> None:
    gh = FakeGitHub(tmp_path, cfg(), pr())
    assert pg.run(gh, {"action": "labeled", "pull_request": pr()}, "url") == 0
    assert not [c for c in gh.calls if c[0] == "DELETE"]
    assert gh.posted[-1]["state"] == "success"


def test_an_error_still_posts_a_failure_naming_the_fix(tmp_path) -> None:
    gh = FakeGitHub(tmp_path, cfg(), pr(), fail=True)
    assert pg.run(gh, {"action": "opened", "pull_request": pr()}, "url") == 1
    assert gh.posted[-1]["state"] == "failure" and pe.HARNESS_FIX in gh.posted[-1]["description"]


def test_an_old_policy_json_posts_a_failure(tmp_path) -> None:
    gh = FakeGitHub(tmp_path, {**cfg(), "schema_version": 2}, pr())
    assert pg.run(gh, {"action": "opened", "pull_request": pr()}, "url") == 1
    assert "older schema" in gh.posted[-1]["description"]


def test_before_policy_json_exists_the_bootstrap_pr_posts_nothing(tmp_path) -> None:
    gh = FakeGitHub(tmp_path, None, pr())
    assert pg.run(gh, {"action": "opened", "pull_request": pr()}, "url") == 0
    assert gh.posted == []


def test_the_adapter_takes_no_mode(capsys) -> None:
    assert pg.main(["github.py", "policy"]) == 2
