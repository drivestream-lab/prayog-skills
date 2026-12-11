"""Stamps and identity (#205): identity from the session; agents name who they work for and their model."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import prayog_manifest as pm  # noqa: E402
import stamp                   # noqa: E402

RC9 = "3.0.0-rc.9"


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
        """rc.9 carries no legacy: an agent's stamp names its person whatever skill-version wrote it."""
        fm = {"skill-version": "3.0.0-rc.8", "actor": "x", "actor-type": "agent", "model": "m"}
        self.assertTrue(pm.agent_stamp_problems(fm))

    def test_stamp_people_covers_the_person_an_agent_worked_for(self):
        self.assertEqual(pm.stamp_people({"actor": "claude-code", "on-behalf-of": "NikD10x"}), {"claude-code", "nikd10x"})


class SessionIdentity(unittest.TestCase):
    def test_runtime_detection(self):
        self.assertEqual(stamp.agent_runtime({"AI_AGENT": "claude-code_2-1-333_agent"}), "claude-code")
        self.assertEqual(stamp.agent_runtime({"CURSOR_AGENT": "1"}), "cursor-agent")
        self.assertIsNone(stamp.agent_runtime({}))

    def test_an_agent_without_a_model_is_refused(self):
        s, problem = stamp.identity(Path("."), None, {"AI_AGENT": "claude-code_x"})
        self.assertEqual((s["actor-type"], s["actor"]), ("agent", "claude-code"))
        self.assertIn("model", problem)

    def test_a_person_alone(self):
        s, problem = stamp.identity(Path("."), None, {})
        self.assertEqual((s["actor-type"], s["model"], problem), ("human", "n/a", None))


if __name__ == "__main__":
    unittest.main()


class Unattributed(unittest.TestCase):
    """#184: a commit whose git author has no GitHub login fails independence closed."""

    def test_an_unlinked_author_is_named(self):
        import attest
        pr = {"commits": [{"oid": "a" * 40, "authors": [{"login": "dev-c"}]},
                          {"oid": "b" * 40, "authors": [{"login": ""}]}]}
        self.assertEqual(attest.unattributed(pr), ["b" * 12])
        self.assertEqual(attest.unattributed({"commits": [{"oid": "a" * 40, "authors": [{"login": "x"}]}]}), [])


class PolicyAnswers(unittest.TestCase):
    """#187: a policy never answers a blocking question or an ask-always decision; it is not the owner's."""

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
