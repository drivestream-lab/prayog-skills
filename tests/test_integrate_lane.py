"""The integrate lane: the wave closeout, the wave and integrate gates, and
escalation questions.

Fixtures: tests/fixtures/close-side/feature (INIT-SHOP-012, two waves, feature flow) and
tests/fixtures/close-side/shortcut (BUG-API-31, one task, shortcut flow). Each case copies a fixture,
edits it, and reads the refusals.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog.commands import check
from prayog.rules.papers import closeout as closeout_lint
from prayog.rules.gates import integrate as integrate_gate
from prayog import manifest as pm
from prayog.rules.papers import questions as questions_lint
from prayog.commands import receipt
from prayog.rules import policy
from prayog.rules.gates import wave as wave_gate
from support import fake_gh_run, git  # noqa: E402

FX = ROOT / "tests" / "fixtures"
ID, BUG = "INIT-SHOP-012", "BUG-API-31"


def codes(errs: list[str]) -> set[str]:
    return {re.match(r"([a-z-]+):", e).group(1) for e in errs if re.match(r"([a-z-]+):", e)}


def edit_manifest(path: Path, fn) -> None:
    """Apply fn to the closeout's manifest json and write it back."""
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    data = json.loads(m.group(1))
    fn(data)
    path.write_text(text[:m.start(1)] + json.dumps(data, indent=2) + text[m.end(1):], encoding="utf-8")


QUESTION = """
## Q1 — The spec says case-sensitive; suggestions must ignore case · round 1, 1 of 1

- question: Spec behaviour BEH-01 (suggest by prefix) says case-sensitive; do we change the spec?
- scenario: building task TSK-W1-01 (suggest endpoint), a request for "Sh" must return "shoes".
- example: GET /suggest?q=Sh returns ["shoes", "shirts"].
- recommendation: A — change the spec, so the signed scope stays true for every later task.
- rests-on: the signed spec names this scope [observed: the spec]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Reopen the spec lane | the spec stays true | one more spec round |
| **B** | Patch it in the code only | fast | the spec and the code disagree |

- raiser: software-engineer
- blocks: true
- kind: spec-change
- answer: {answer}
- round: 1
- applies-to: 1
{by}"""


class Fixture:
    def __init__(self, name: str, repo: str = "shop-api"):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(FX / "close-side" / name, self.tmp / name)
        self.repo = self.tmp / name / repo

    def path(self, iid: str, rel: str) -> Path:
        return self.repo / "docs" / "spec" / iid / rel

    def policy(self, **kv) -> None:
        p = self.repo / ".github" / "prayog" / "policy.json"
        data = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        data.update(kv)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data), encoding="utf-8")

    def close(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)


class CloseoutLintTest(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = Fixture("feature")
        self.w1 = self.fx.path(ID, "closeout/W1.md")

    def tearDown(self) -> None:
        self.fx.close()

    def test_complete_wave_passes_and_names_how_the_wave_closes(self) -> None:
        self.assertEqual(closeout_lint.lint(self.w1), [])
        self.assertEqual(closeout_lint.lint(self.fx.path(ID, "closeout/W2.md")), [])
        r = check.check("close-wave", ID, self.fx.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        for setting, needle in (("none", "merge on the required checks"), ("label", "wave/accepted on the wave ticket "
                                f"{ID}/shop-api/W1"), ("gate", f"/sign-gate wave {ID} (design-decider)")):
            self.fx.policy(wave_signoff=setting)
            self.assertIn(needle, closeout_lint.after_pass(self.w1)[0])
        self.assertIn("/build-task", closeout_lint.after_pass(self.w1)[0])
        self.assertIn("/sign-gate integrate", closeout_lint.after_pass(self.fx.path(ID, "closeout/W2.md"))[0])

    def test_untraced_requirement(self) -> None:
        edit_manifest(self.w1, lambda m: m.update(reqs=[r for r in m["reqs"] if r["req"] != "REQ-02"]))
        errs = closeout_lint.lint(self.w1)
        self.assertIn("untraced-req", codes(errs))
        self.assertTrue(any("REQ-02" in e for e in errs), errs)

    def test_trace_to_a_task_that_does_not_implement_it(self) -> None:
        edit_manifest(self.w1, lambda m: m["reqs"][0].update(tasks=["TSK-W1-02"], **{"pull-requests": [32]}))
        self.assertIn("bad-trace", codes(closeout_lint.lint(self.w1)))

    def test_unverified_task_where_the_level_needs_verification(self) -> None:
        edit_manifest(self.w1, lambda m: m["tasks"][1].pop("verified"))
        self.assertIn("unverified-task", codes(closeout_lint.lint(self.w1)))
        self.fx.policy(task_gate="open")
        self.assertNotIn("unverified-task", codes(closeout_lint.lint(self.w1)))

    def test_unmerged_task(self) -> None:
        edit_manifest(self.w1, lambda m: m["tasks"][0].update(merged=False))
        self.assertIn("unmerged-task", codes(closeout_lint.lint(self.w1)))

    def test_actor_per_act(self) -> None:
        edit_manifest(self.w1, lambda m: m["tasks"][0].update(reviewed={"actor": "x", "actor-type": "robot"}))
        self.assertIn("bad-actor", codes(closeout_lint.lint(self.w1)))
        edit_manifest(self.w1, lambda m: m["tasks"][0].update(
            reviewed={"actor": "shop-agent[bot]", "actor-type": "agent"}))
        self.assertIn("not-independent", codes(closeout_lint.lint(self.w1)))

    def test_leftover_risk_is_required(self) -> None:
        edit_manifest(self.w1, lambda m: m.update(risks=[]))
        self.assertIn("missing-risk", codes(closeout_lint.lint(self.w1)))
        self.w1.write_text(self.w1.read_text(encoding="utf-8").replace("## leftover-risk", "## notes"), encoding="utf-8")
        self.assertIn("missing-section", codes(closeout_lint.lint(self.w1)))

    def test_repo_field_and_closeout_branch(self) -> None:
        edit_manifest(self.w1, lambda m: m.update(repo="shop-web"))
        self.assertIn("wrong-repo", codes(closeout_lint.lint(self.w1)))
        edit_manifest(self.w1, lambda m: (m.update(repo="shop-api"),
                                          m["handoff"]["forge"].update(head_ref="initiative/INIT-SHOP-012")))
        self.assertIn("bad-forge", codes(closeout_lint.lint(self.w1)))

    def test_open_spec_change_blocks_close_wave(self) -> None:
        task = self.fx.path(ID, "tasks/TSK-W1-01.md")
        base = task.read_text(encoding="utf-8")
        task.write_text(base + QUESTION.format(answer="", by=""), encoding="utf-8")
        errs = closeout_lint.lint(self.w1)
        self.assertIn("open-escalation", codes(errs))
        self.assertTrue(any("design-decider team" in e for e in errs), errs)
        task.write_text(base + QUESTION.format(answer="A — reopen the spec lane", by="- answered-by: policy\n"),
                        encoding="utf-8")
        self.assertIn("policy-answered-escalation", codes(closeout_lint.lint(self.w1)))
        task.write_text(base + QUESTION.format(answer="A — reopen the spec lane", by="- answered-by: owner\n"),
                        encoding="utf-8")
        self.assertEqual(closeout_lint.lint(self.w1), [])

    def test_shortcut_closeout_on_the_task_branch(self) -> None:
        fx = Fixture("shortcut")
        try:
            w1 = fx.path(BUG, "closeout/W1.md")
            self.assertEqual(closeout_lint.lint(w1), [])
            line = closeout_lint.after_pass(w1)[0]
            self.assertIn("task PR bug/BUG-API-31-TSK-W1-01 → develop", line)
            self.assertLess(line.index("/commit-workspace"), line.index("/open-pr"))
            edit_manifest(w1, lambda m: m["handoff"]["forge"].update(base_ref="feature/BUG-API-31"))
            self.assertIn("bad-forge", codes(closeout_lint.lint(w1)))
        finally:
            fx.close()
        # a feature-flow item never takes the shortcut
        edit_manifest(self.w1, lambda m: m["handoff"].update(outcome="shortcut", next="task-pr-action"))
        self.assertIn("wrong-flow", codes(closeout_lint.lint(self.w1)))


class GateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = Fixture("feature")

    def tearDown(self) -> None:
        self.fx.close()

    def test_wave_signoff_settings(self) -> None:
        for setting, refused in (("none", True), ("label", True), ("gate", False)):
            self.fx.policy(wave_signoff=setting)
            r = check.check("wave", ID, self.fx.repo)
            self.assertEqual("wave-signoff-not-gate" in {f["code"] for f in r["findings"]}, refused, (setting, r))
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["drop"], [])  # the wave gate drops nothing; integrate drops the closeouts

    def test_default_wave_signoff_is_none(self) -> None:
        (self.fx.repo / ".github" / "prayog" / "policy.json").unlink()
        self.assertEqual(closeout_lint.policy(self.fx.repo)["wave_signoff"], "none")
        self.assertEqual(closeout_lint.policy(self.fx.repo)["task_gate"], "reviewed")

    def test_integrate_passes_and_drops_the_papers(self) -> None:
        r = check.check("integrate", ID, self.fx.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["drop"], [f"docs/spec/{ID}/", f"tests/acceptance/{ID}/"])

    def test_integrate_refuses_an_incomplete_wave(self) -> None:
        self.fx.path(ID, "closeout/W2.md").unlink()
        self.assertIn("missing-closeout", codes(integrate_gate.gate(ID, "initiative", self.fx.repo, "integrate")))
        self.assertEqual(check.check("integrate", ID, self.fx.repo)["drop"], [])  # nothing dropped from a refusal

    def test_integrate_refuses_an_unverified_task_in_any_wave(self) -> None:
        edit_manifest(self.fx.path(ID, "closeout/W1.md"), lambda m: m["tasks"][0].pop("verified"))
        refuse = integrate_gate.gate(ID, "initiative", self.fx.repo, "integrate")
        self.assertTrue(any(e.startswith("closeout-lint: W1.md: unverified-task") for e in refuse), refuse)

    def test_upstream_papers_left_name_the_repair(self) -> None:
        q = self.fx.repo / "docs" / "spec" / ID / "review.md"
        q.write_text("# leftover\n", encoding="utf-8")
        refuse = integrate_gate.gate(ID, "initiative", self.fx.repo, "integrate")
        self.assertIn(f"undropped-papers: docs/spec/{ID}/review.md should have left with the spec gate — repair: "
                      f"/sign-gate spec {ID} --repair", refuse)

    def test_integrate_branch_drift_guard_and_feature_containment(self) -> None:
        """the integrate branch {kind}/{id}-integrate carries the gate. It must contain the
        integration branch (integrate-behind) and the tip of feature/{id} (feature-tip-contained);
        feature/{id} itself is never the head."""
        repo, integ, feat = self.fx.repo, f"initiative/{ID}-integrate", f"feature/{ID}"
        git(repo, "init", "-q", "-b", "develop")
        git(repo, "config", "user.email", "t@t"); git(repo, "config", "user.name", "t")
        git(repo, "remote", "add", "origin", "https://github.com/acme/shop-api.git")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "base")
        git(repo, "checkout", "-qb", feat)
        self.assertEqual(codes(integrate_gate.drift(repo, ID, "initiative")), {"feature-head"})
        self.assertIn(f"git switch -c {integ} origin/{feat}", integrate_gate.drift(repo, ID, "initiative")[0])
        git(repo, "checkout", "-qb", integ)
        self.assertEqual(integrate_gate.drift(repo, ID, "initiative"), [])
        # develop moves: the drift fix is a merge committed on the integrate branch
        git(repo, "checkout", "-q", "develop")
        (repo / "README.md").write_text("another item landed\n", encoding="utf-8")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "other item")
        git(repo, "checkout", "-q", integ)
        refuse = integrate_gate.drift(repo, ID, "initiative")
        self.assertEqual(codes(refuse), {"integrate-behind"})
        self.assertIn(f"{integ} is 1 commit(s) behind develop — git merge develop into {integ}", refuse[0])
        self.assertIn("integrate-behind", {f["code"] for f in check.check("integrate", ID, repo)["findings"]})
        git(repo, "merge", "-q", "--no-edit", "develop")
        self.assertEqual(integrate_gate.drift(repo, ID, "initiative"), [])
        # a late task lands on feature/{id}: the integrate branch no longer holds the feature tip
        git(repo, "checkout", "-q", feat)
        (repo / "late.txt").write_text("late task\n", encoding="utf-8")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "late task")
        git(repo, "checkout", "-q", integ)
        refuse = integrate_gate.drift(repo, ID, "initiative")
        self.assertEqual(codes(refuse), {"feature-not-contained"})
        self.assertIn(f"{integ} does not contain the tip of {feat} (", refuse[0])
        self.assertIn(f"merge {feat} into {integ}", refuse[0])
        git(repo, "merge", "-q", "--no-edit", feat)
        self.assertEqual(check.check("integrate", ID, repo)["verdict"], "PASS")
        # after the integrate merge the feature branch is deleted: nothing left to contain
        git(repo, "branch", "-qD", feat)
        self.assertEqual(integrate_gate.drift(repo, ID, "initiative"), [])

    def test_closeout_carries_the_reviews_learnings(self) -> None:
        """LEARN rows from review-change review blocks land in the closeout, never on the task branch."""
        w1 = self.fx.path(ID, "closeout/W1.md")
        row = {"id": "LEARN-1", "source-event": "review-findings", "artifact": f"docs/spec/{ID}/tasks/TSK-W1-01.md",
               "skill": "build-task", "skill-version": "3.0.0-rc.8", "category": "skill",
               "evidence": "REQ-01 blocking: no test for the empty prefix",
               "human-artifact": "https://github.com/example-org/shop-api/pull/31#pullrequestreview-1"}
        edit_manifest(w1, lambda m: m.update(learnings=[row]))
        self.assertEqual(closeout_lint.lint(w1), [])
        edit_manifest(w1, lambda m: m.update(learnings=[row | {"skill": "review-change"}]))
        self.assertIn("bad-learning", codes(closeout_lint.lint(w1)))
        edit_manifest(w1, lambda m: m.update(learnings=[{"skill": "build-task"}]))
        self.assertIn("bad-learning", codes(closeout_lint.lint(w1)))
        edit_manifest(w1, lambda m: m.pop("learnings"))
        # a closeout without learnings fails, whatever skill-version stamped it
        self.assertIn("bad-manifest", codes(closeout_lint.lint(w1)))

    def test_integrate_is_a_gate_only_walk(self) -> None:
        """no validated step lies between the last wave and integrate; the walk is the gate."""
        self.assertEqual([s for s in pm.walk_steps("initiative", "integrate")
                          if pm.contract()["nodes"][s].get("validator")], [])
        r = check.check("integrate", ID, self.fx.repo, record=True)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["record"]["phase"], "at the integrate gate")
        self.assertIn("gate only", r["record"]["walk"])
        shutil.rmtree(self.fx.path(ID, "closeout"))
        r = check.check("integrate", ID, self.fx.repo, record=True)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertEqual(r["record"]["phase"], "not started")

    def test_fold_acceptance_cli_reads_the_json_area(self) -> None:
        """prayog fold ID folds into the work-manifest's area (a JSON manifest), not core."""
        from prayog.commands import fold_acceptance
        repo = self.fx.repo
        (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        git(repo, "init", "-q"); git(repo, "add", "-A")
        git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "papers")
        # ignored and untracked files are never folded
        acc = repo / "tests" / "acceptance" / ID
        (acc / "__pycache__").mkdir()
        (acc / "__pycache__" / "test_suggest.pyc").write_bytes(b"ignored")
        (acc / "scratch.txt").write_text("untracked", encoding="utf-8")
        self.assertEqual(fold_acceptance.area_from_manifest(repo / "docs" / "spec" / ID / "manifest.yaml"), "search")
        out = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "fold", ID, "--repo", str(repo)],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("folded 1 tracked file(s) into tests/acceptance/search/", out.stdout)
        self.assertIn(f"1 untracked file(s) left behind: tests/acceptance/{ID}/scratch.txt", out.stdout)
        self.assertIn("commit the drop on the integrate branch", out.stdout)
        self.assertTrue((repo / "tests" / "acceptance" / "search" / "test_suggest.py").is_file())
        self.assertFalse((repo / "tests" / "acceptance" / "search" / "__pycache__").exists())
        self.assertFalse((repo / "tests" / "acceptance" / "search" / "scratch.txt").exists())
        self.assertEqual(sorted(p.name for p in acc.rglob("*")), ["scratch.txt"])  # the ignored cache went with it
        (acc / "scratch.txt").unlink(); acc.rmdir()
        self.assertFalse((repo / "tests" / "acceptance" / ID).exists())
        self.assertFalse((repo / "docs" / "spec" / ID).exists())
        # the manifest is gone now: no area, and no silent core
        out = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "fold", ID, "--repo", str(repo)],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 1)
        self.assertIn("pass --area", out.stdout)

    def test_last_wave_next_cuts_the_integrate_branch(self) -> None:
        line = closeout_lint.after_pass(self.fx.path(ID, "closeout/W2.md"))[0]
        self.assertIn(f"cut initiative/{ID}-integrate from the tip of feature/{ID} → /open-pr (integrate PR "
                      f"initiative/{ID}-integrate → develop)", line)

    def test_integrate_next_deletes_the_feature_branch(self) -> None:
        nxt = check._gate_next("integrate", pm.contract()["nodes"]["integrate"], "release", ID, "initiative",
                               self.fx.repo)
        self.assertIn(f"after the merge: delete feature/{ID} (git push origin --delete feature/{ID})", nxt)

    def test_shortcut_integrate_on_the_task_pull_request(self) -> None:
        fx = Fixture("shortcut")
        try:
            r = check.check("integrate", BUG, fx.repo)
            self.assertEqual(r["verdict"], "PASS", r["findings"])
            self.assertEqual(r["drop"], [f"docs/spec/{BUG}/"])
            self.assertIn("shortcut-closeout", codes(wave_gate.gate(BUG, "bug", fx.repo, "wave")))
        finally:
            fx.close()

    def test_mistaken_human_merge_then_the_repair_path(self) -> None:
        """A person merged feature → develop without the integrate sign (admin bypass): the receipt is
        missing and names the repair; the repair pull request is signed with prayog attest and the receipt holds."""
        repo = self.fx.repo
        git(repo, "init", "-q", "-b", "develop")
        git(repo, "config", "user.email", "t@t"); git(repo, "config", "user.name", "t")
        git(repo, "remote", "add", "origin", "https://github.com/acme/shop-api.git")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "feature merged by a person, unsigned")
        merged = git(repo, "rev-parse", "HEAD")
        kind = "initiative"
        refuse = receipt.check("integrate", ID, kind, repo, None, {"number": 40, "headRefOid": merged})
        self.assertEqual(codes(refuse), {"missing-receipt"})
        self.assertIn(f"/sign-gate integrate {ID} --repair", refuse[0])
        # the repair: a pull request from the feature role that drops the papers, then a full sign
        facts = merged
        for d in check.check("integrate", ID, repo)["drop"]:
            git(repo, "rm", "-rq", d)
        git(repo, "commit", "-qm", f"repair: integrate receipt for {ID}")
        head = git(repo, "rev-parse", "HEAD")
        pr = {"headRefOid": head, "isDraft": False, "author": {"login": "lead-a"}, "commits": []}
        out = fake_gh_run(self.fx.tmp, pr, 0, "integrate", ID, "--pr", "41", "--facts-ref", facts, "--signer",
                          "release-lead", "--actor-type", "human", "--repo", str(repo), "--kind", kind,
                          "--upstream", f"acme/shop-api#12@{facts}")
        self.assertEqual(out.returncode, 0, out.stdout)
        att = policy.parse_attestation(out.stdout)
        self.assertIn(f"docs/spec/{ID}/closeout/W1.md", att["digests"])  # signed at facts-head, then dropped
        self.assertEqual(att["stamp"]["role"], "release-decider")
        self.assertEqual(receipt.check("integrate", ID, kind, repo, att, {"number": 41, "headRefOid": head}), [])
        # the same attestation on a head it does not sign is a bypass
        self.assertEqual(codes(receipt.check("integrate", ID, kind, repo, att, {"number": 41, "headRefOid": "f" * 40})),
                         {"bypassed-receipt"})


class EscalationTest(unittest.TestCase):
    def test_capped_loop_question_answered_by_policy_is_refused(self) -> None:
        src = FX / "readiness" / "good-escalation-stop" / "docs" / "readiness" / "INIT-FX-030" / "questions.md"
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "docs" / "readiness" / "INIT-FX-030" / "questions.md"
            log.parent.mkdir(parents=True)
            text = src.read_text(encoding="utf-8")
            self.assertEqual(questions_lint.lint(src), [])
            log.write_text(text.replace("- answered-by: owner", "- answered-by: policy"), encoding="utf-8")
            self.assertIn("policy-answered-escalation", codes(questions_lint.lint(log)))
            # labelled with a routine kind on the capped loop: still an escalation, and the label is refused
            log.write_text(text.replace("- kind: prd-escalation", "- kind: scope"), encoding="utf-8")
            self.assertIn("bad-escalation-kind", codes(questions_lint.lint(log)))

    def test_check_escalation_reads_the_question(self) -> None:
        m = {"escalation": {"q": "Q2", "choice": "stop", "why": "the owner stops it"}}
        fields = {"kind": "scope", "answer": "D — stop", "answered-by": "acting"}
        errs, _ = pm.check_escalation(m, rnd=5, hist=[], cap=5, looping=True, answered={"Q2": fields},
                                      open_critical=[], node="review-spec")
        self.assertEqual(codes(errs), {"bad-escalation-kind", "policy-answered-escalation"})
        self.assertTrue(any("write kind: spec-escalation" in e for e in errs), errs)
        fields.update(kind="spec-escalation", **{"answered-by": "owner"})
        errs, choice = pm.check_escalation(m, rnd=5, hist=[], cap=5, looping=True, answered={"Q2": fields},
                                           open_critical=[], node="review-spec")
        self.assertEqual((errs, choice), ([], "stop"))

    def test_question_kinds_declared(self) -> None:
        dk = pm.contract()["decision_kinds"]
        for kind, mention in (("spec-change", "design-decider"), ("blocked", "design-decider"),
                              ("reclassify", "intent-decider")):
            self.assertTrue(dk[kind]["escalation"], kind)
            self.assertEqual(dk[kind]["mention"], mention)

    def test_answered_by_and_dependency_come_from_the_lock(self) -> None:
        lock = pm.contract()
        self.assertEqual(pm.answered_by(), lock["manifest"]["vocab"]["answered_by"])
        self.assertIn("answered-by", lock["question_fields"])
        self.assertEqual([k for k, v in lock["decision_kinds"].items() if v.get("dependency")], ["blocked"])
        self.assertEqual(pm.dependency_field("blocked"), "blocks")
        self.assertIsNone(pm.dependency_field("scope"))

    def test_blocked_names_its_dependency(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            rec = Path(d) / "docs" / "spec" / ID / "tasks" / "TSK-W1-01.md"
            rec.parent.mkdir(parents=True)
            q = QUESTION.format(answer="", by="").replace("- kind: spec-change", "- kind: blocked")
            rec.write_text("# Task record\n" + q, encoding="utf-8")
            self.assertIn("unnamed-dependency", codes(questions_lint.lint(rec)))
            rec.write_text("# Task record\n" + q.replace("- blocks: true", "- blocks: shop-web#41"), encoding="utf-8")
            self.assertNotIn("unnamed-dependency", codes(questions_lint.lint(rec)))
            self.assertTrue(pm.is_blocking(pm.question_blocks(rec.read_text(encoding="utf-8"))[0]["fields"]))

    def test_ask_refuses_an_escalation_answered_by_policy(self) -> None:
        body = """## Q1 — The spec says case-sensitive; suggestions must ignore case · round 1, 1 of 1

Spec behaviour BEH-01 (suggest by prefix) says case-sensitive; do we change the spec?

**When:** building task TSK-W1-01 (suggest endpoint), a request for "Sh" must return "shoes".

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | Reopen the spec lane | the spec stays true | one more spec round |
| **B** | Patch it in the code only | fast | the spec and the code disagree |

**Example to paste:** GET /suggest?q=Sh returns ["shoes", "shirts"].

**Recommendation:** A
**Why:** the signed scope stays true for every later task, and the reviewer reads one spec.
**Rests on:** the signed spec names this scope [observed: the spec]
**Decision:** spec-change — tech-lead's

<!-- meta
raiser: software-engineer
blocks: true
round: 1
applies-to: 1
answer: A — reopen the spec lane
answered-by: {by}
-->
"""
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "docs" / "spec" / ID / "tasks" / "TSK-W1-01.md"
            log.parent.mkdir(parents=True)
            log.write_text("---\nlane: build\n---\n\n# Task record\n", encoding="utf-8")
            for by, rc in (("policy", 1), ("acting", 1), ("owner", 0)):
                r = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ask", "record", str(log)],
                                   input=body.format(by=by), capture_output=True, text=True)
                self.assertEqual(r.returncode, rc, (by, r.stdout))
                if rc:
                    self.assertIn("policy-answered-escalation", r.stdout)
            self.assertIn("- answered-by: owner", log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


class WaveReviewTest(unittest.TestCase):
    """review-wave: every claimed requirement is judged against the test that proves it."""
    def test_an_unevidenced_claim_needs_findings(self) -> None:
        from prayog.rules.papers import wave_review as wave_review_lint
        fx = Fixture("feature")
        try:
            p = fx.path(ID, "closeout/reviews/W1.md")
            self.assertEqual([e for e in wave_review_lint.lint(p) if not e.startswith("bad-stamp")], [])
            p.write_text(p.read_text().replace('"verdict": "evidenced", "evidence": "its acceptance case ran and passed"',
                                               '"verdict": "unevidenced", "evidence": "no test measures it"', 1))
            self.assertTrue(any(e.startswith("wrong-next-step") for e in wave_review_lint.lint(p)))
        finally:
            fx.close()

    def test_the_wave_loop_is_enforced_and_escalates_in_the_wave_log(self) -> None:
        """#247 U7: the loop contract steps.review-wave.loop declares; its questions are the wave log's."""
        from prayog.rules.papers import wave_review as wave_review_lint
        fx = Fixture("feature")
        try:
            p = fx.path(ID, "closeout/reviews/W1.md")
            head, body = p.read_text().split("```json\n", 1)
            m = json.loads(body.split("\n```", 1)[0])

            def lint(**kv) -> list[str]:
                p.write_text(head + "```json\n" + json.dumps({**m, **kv}) + "\n```\n")
                return sorted({e.split(":")[0] for e in wave_review_lint.lint(p) if not e.startswith("bad-stamp")})

            rows = [dict(r, verdict="FAIL") if r["id"] == "W3" else r for r in m["rows"]]
            hist = [{"round": r, "action": "findings", "failed": ["W3"]} for r in range(1, 5)]
            carried = [{"row": "W3", "status": "still-open"}]
            act = lambda a: {"recommend": {**m["recommend"], "action": a}, "handoff": {**m["handoff"], "outcome": a}}
            self.assertIn("lost-history", lint(round=2, rows=rows, **act("findings")))
            self.assertIn("unescalated-exhaustion", lint(round=5, history=hist, carried=carried, rows=rows,
                                                         **act("findings")))
            log = pm.contract()["artifacts"]["wave-questions"]["path"].replace("{id}", ID).replace("{wave}", "1")
            (fx.repo / log).parent.mkdir(parents=True, exist_ok=True)
            (fx.repo / log).write_text(
                "## Q1 — W3 fails five rounds · round 5, 1 of 1\n\n- question: How does this loop end?\n"
                "- raiser: tech-lead\n- blocks: true\n- kind: wave-escalation\n- answer: D — stop\n"
                "- answered-by: owner\n- round: 5\n")
            esc = {"q": "Q1", "choice": "stop", "why": "the cases cannot run on this wave's stubs"}
            loop = dict(round=5, history=hist, carried=carried, rows=rows, escalation=esc)
            self.assertIn("wrong-next-step", lint(**loop, **act("findings")))
            self.assertEqual(lint(**loop, **act("failed")), [])
        finally:
            fx.close()
