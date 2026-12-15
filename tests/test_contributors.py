"""Everyone who wrote a paper is in its stamp: the actor who ran the skill, the person an agent worked for, and
every contributor (a person who edited an agent's paper). git shows who committed; the stamp is warned when it
leaves one out; no contributor signs the paper."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import prayog_manifest as pm  # noqa: E402


def git(repo: Path, *a: str) -> None:
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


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
            self.assertEqual(pm.git_contributors(r, paper), {"claude", "ravi"})
            # the stamp names lena (on-behalf-of) and the agent's commit identity, not ravi: check.py warns
            fm = {"actor": "claude", "on-behalf-of": "lena"}
            self.assertEqual(pm.git_contributors(r, paper) - pm.stamp_people(fm), {"ravi"})


if __name__ == "__main__":
    unittest.main()
