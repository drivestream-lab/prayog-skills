"""The harness is the pin: prayog-skills/ is never edited in a programme repo. A change to it, or a branch that
moves its pin, stops every check there (harness-modified) — a defect in the harness is reported upstream."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "protocol.file.allow=always",
                           "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


class HarnessPinTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        upstream = root / "upstream"
        upstream.mkdir()
        git(upstream, "init", "-q", "-b", "main")
        (upstream / "rules.py").write_text("RULE = 1\n")
        git(upstream, "add", "-A")
        git(upstream, "commit", "-qm", "harness")
        (root / "meta" / ".prayog").mkdir(parents=True)   # the programme beside it names develop
        (root / "meta" / ".prayog" / "programme.json").write_text('{"branches": {"integration": "develop"}}')
        self.repo = root / "svc"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "develop")
        git(self.repo, "submodule", "add", "-q", str(upstream), "prayog-skills")
        (self.repo / ".harness").mkdir()
        (self.repo / ".harness" / "profile.yaml").write_text("profile: python-backend\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "apply-harness")
        self.sub = self.repo / "prayog-skills"

    def tearDown(self):
        self.tmp.cleanup()

    def test_the_pin_as_landed_is_clean(self):
        self.assertEqual(pm.harness_problem(self.repo), "")

    def test_a_local_edit_to_the_harness_stops_the_checks(self):
        (self.sub / "rules.py").write_text("RULE = 2\n")
        self.assertTrue(pm.harness_problem(self.repo).startswith("harness-modified"))

    def test_a_branch_that_moves_the_pin_stops_the_checks(self):
        git(self.repo, "switch", "-q", "-c", "initiative/INIT-TST-001-solution")
        (self.sub / "rules.py").write_text("RULE = 2\n")
        git(self.sub, "commit", "-qam", "patch the harness")
        git(self.repo, "commit", "-qam", "bump the harness")
        problem = pm.harness_problem(self.repo)
        self.assertIn("not the pin on develop", problem)

    def test_a_branch_that_edits_the_profile_copy_stops_the_checks(self):
        """An agent once edited .harness/profile.yaml on an owner's say-so: the harness is all the setup lands."""
        git(self.repo, "switch", "-q", "-c", "initiative/INIT-TST-001")
        (self.repo / ".harness" / "profile.yaml").write_text("profile: python-backend\nlayout: {}\n")
        self.assertIn(".harness/profile.yaml", pm.harness_problem(self.repo))
        git(self.repo, "commit", "-qam", "fix the profile")
        self.assertIn("differ from what the setup landed on develop", pm.harness_problem(self.repo))


if __name__ == "__main__":
    unittest.main()
