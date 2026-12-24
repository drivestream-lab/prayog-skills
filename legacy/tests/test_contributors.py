"""Everyone who wrote a paper is in its stamp: the actor who ran the skill, the person an agent worked for, and
every contributor (a person who edited an agent's paper). git shows who committed; the stamp is warned when it
leaves one out; no contributor signs the paper."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import manifest as pm


from support import git  # noqa: E402
class Contributors(unittest.TestCase):
    def test_the_stamp_counts_actor_person_and_contributors(self):
        fm = {"actor": "claude-code", "on-behalf-of": "lena", "contributors": "[ravi, Asha]"}
        self.assertEqual(pm.stamp_people(fm), {"claude-code", "lena", "ravi", "asha"})

    def test_git_names_the_committers_by_login(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            git(r, "init", "-q")
            paper = r / "spec.md"
            paper.write_text("v1")
            git(r, "add", "-A")
            git(r, "-c", "user.name=Claude", "-c", "user.email=agent@example.com", "commit", "-qm", "agent writes")
            paper.write_text("v2")
            git(r, "-c", "user.name=Ravi Kumar", "-c", "user.email=42+ravi@users.noreply.github.com",
                "commit", "-qam", "ravi edits")
            self.assertEqual({s for s, _ in pm._checks._commit_identities(r, paper)}, {"claude", "ravi"})
            # the stamp names lena (on-behalf-of) and the agent's commit identity, not ravi: prayog check warns
            fm = {"actor": "claude", "on-behalf-of": "lena"}
            self.assertEqual(pm.uncredited_contributors(r, paper, fm), {"ravi"})

    def test_the_person_an_agent_worked_for_is_credited_under_their_git_name(self):
        """walk 1 (F45): every agent commit warned "kd committed … but its stamp does not name them" — kd is the
        git name of nikd10x, the person the agent worked for (email nikd10x@kd.dev)."""
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            git(r, "init", "-q")
            paper = r / "outline.md"
            paper.write_text("v1")
            git(r, "add", "-A")
            git(r, "-c", "user.name=KD", "-c", "user.email=nikd10x@kd.dev", "commit", "-qm", "agent writes")
            paper.write_text("v2")
            git(r, "-c", "user.name=Ravi Kumar", "-c", "user.email=42+ravi@users.noreply.github.com",
                "commit", "-qam", "ravi edits")
            fm = {"actor": "claude-code", "on-behalf-of": "nikd10x"}
            self.assertEqual(pm.uncredited_contributors(r, paper, fm), {"ravi"})
            self.assertEqual(pm.uncredited_contributors(r, paper, fm | {"contributors": "[ravi]"}), set())


if __name__ == "__main__":
    unittest.main()
