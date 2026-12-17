"""Stamps and identity: identity from the session; agents name who they work for and their model."""
from __future__ import annotations  # noqa: E402
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm
from prayog.commands import stamp
from prayog import session

RC9 = "3.0.0-rc.9"
import io  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
from contextlib import redirect_stdout  # noqa: E402
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog.commands import board_plan
from prayog.rules.papers import prd as prd_lint
PRD = ROOT / "tests" / "fixtures" / "board" / "shop-meta" / "docs" / "prd" / "INIT-SHOP-012.md"
def stamped(dst: Path, version: str, act: str) -> Path:
    """A copy of the board fixture's PRD stamped by write-prd at `version` with `act`."""
    shutil.copytree(PRD.parents[2], dst)
    prd = dst / "docs" / "prd" / PRD.name
    text = prd.read_text(encoding="utf-8").replace("skill-version: 3.0.0-rc.6",
                                                   f"skill-version: {version}\nact: {act}")
    prd.write_text(text, encoding="utf-8")
    return prd


class AgentStamp(unittest.TestCase):
    def test_an_agent_names_the_person_and_its_model(self):
        fm = {"skill-version": RC9, "actor": "claude-code", "actor-type": "agent", "model": "n/a"}
        errs = pm.agent_stamp_problems(fm)
        self.assertTrue(any("on-behalf-of" in e for e in errs))
        self.assertTrue(any("model" in e for e in errs))

    def test_a_complete_agent_stamp_passes(self):
        fm = {"skill-version": RC9, "actor": "claude-code", "actor-type": "agent", "on-behalf-of": "nikd10x",
              "model": "claude-opus-5-5"}
        self.assertEqual(pm.agent_stamp_problems(fm), [])

    def test_a_human_needs_neither(self):
        self.assertEqual(pm.agent_stamp_problems({"actor": "nikd10x", "actor-type": "human", "model": "n/a"}), [])

    def test_older_stamps_fail_too(self):
        """an agent's stamp names its person whatever skill-version wrote it."""
        fm = {"skill-version": "3.0.0-rc.8", "actor": "x", "actor-type": "agent", "model": "m"}
        self.assertTrue(pm.agent_stamp_problems(fm))

    def test_stamp_people_covers_the_person_an_agent_worked_for(self):
        self.assertEqual(pm.stamp_people({"actor": "claude-code", "on-behalf-of": "NikD10x"}), {"claude-code", "nikd10x"})


class SessionIdentity(unittest.TestCase):
    def test_runtime_detection(self):
        self.assertEqual(session.agent_runtime({"AI_AGENT": "claude-code_2-1-333_agent"}), "claude-code")
        self.assertEqual(session.agent_runtime({"CURSOR_AGENT": "1"}), "cursor-agent")
        self.assertIsNone(session.agent_runtime({}))

    def test_an_agent_without_a_model_is_refused(self):
        s, problem = stamp.identity(Path("."), None, {"AI_AGENT": "claude-code_x"})
        self.assertEqual((s["actor-type"], s["actor"]), ("agent", "claude-code"))
        self.assertIn("model", problem)

    def test_a_person_alone(self):
        s, problem = stamp.identity(Path("."), None, {})
        self.assertEqual((s["actor-type"], s["model"], problem), ("human", "n/a", None))


class StampVocabularyTest(unittest.TestCase):
    """a stamp-vocabulary change never fails an artifact stamped before it (stamp.since)."""

    def test_an_rc7_write_prd_act_fails_too(self) -> None:
        """an older stamp fails the same rule a new one does."""
        with tempfile.TemporaryDirectory() as d:
            prd = stamped(Path(d) / "meta", "3.0.0-rc.7", "write-prd")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = prd_lint.main(["prayog lint prd", str(prd)])
            self.assertEqual(rc, 1, buf.getvalue())
            self.assertIn("bad-stamp: act 'write-prd'", buf.getvalue())
            # board_plan reads the same PRD as its source: no bad-source
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, [])
            self.assertEqual(errs, [])

    def test_a_new_stamp_still_fails(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            prd = stamped(Path(d) / "meta", "3.0.0-rc.8", "write-prd")
            self.assertIn("bad-stamp: act 'write-prd'; write-prd records the act 'author' (stamp.acts)",
                          prd_lint.lint(prd))
            # the board reads a merged PRD's id and title only: prd_lint belongs to the prd gate
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, [])
            self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()


class Unattributed(unittest.TestCase):
    """a commit whose git author has no GitHub login fails independence closed."""

    def test_an_unlinked_author_is_named(self):
        from prayog.facts import pr as pr_facts
        from prayog.rules import policy
        lost = lambda pr: policy.unattributed({}, pr_facts.to_facts(pr))  # noqa: E731
        pr = {"commits": [{"oid": "a" * 40, "authors": [{"login": "dev-c"}]},
                          {"oid": "b" * 40, "authors": [{"login": ""}]}]}
        self.assertEqual(lost(pr), ["b" * 7])
        self.assertEqual(lost({"commits": [{"oid": "a" * 40, "authors": [{"login": "x"}]}]}), [])


class PolicyAnswers(unittest.TestCase):
    """a policy never answers a blocking question or an ask-always decision; it is not the owner's."""

    def test_unrecorded_policy(self):
        f = {"answered-by": "policy", "blocks": "true", "kind": "user-visible", "skill-version": "3.0.0-rc.9"}
        self.assertTrue(any(e.startswith("unrecorded-policy") for e in pm.policy_problems(f, "Q1")))
        f = {"answered-by": "policy", "blocks": "false", "kind": "red-team-skip", "skill-version": "3.0.0-rc.9"}
        self.assertTrue(pm.policy_problems(f, "Q4"))
        self.assertEqual(pm.policy_problems({"answered-by": "owner", "blocks": "true"}, "Q1"), [])

    def test_a_policy_answer_is_not_the_owners_decision(self):
        d = {"source_stage": "readiness", "q": "Q4", "kind": "red-team-skip"}
        self.assertTrue(pm.owner_decided(d))
        self.assertFalse(pm.owner_decided(d, {"Q4": "policy"}))
        self.assertTrue(pm.owner_decided(d, {"Q4": "owner"}))


class EmptyStampField(unittest.TestCase):
    """Walk 5 M2: the questions log's stamp had `repo:` blank, and no lint refused it."""

    def test_an_empty_stamp_field_is_refused_on_any_paper(self) -> None:
        stamp = {"contract-version": "3", "skill": "write-outline", "skill-version": pm.pin_version(), "kind": "initiative",
                 "repo": "", "role": "pm", "lane": "pm", "act": "author", "actor": "a", "actor-type": "human",
                 "model": "n/a"}
        errs = [e for e in pm.check_stamp(stamp, "write-outline") if e.startswith("bad-stamp: repo")]
        self.assertEqual(len(errs), 1, pm.check_stamp(stamp, "write-outline"))
        self.assertFalse([e for e in pm.check_stamp({**stamp, "repo": "o/r"}, "write-outline") if "empty" in e])
