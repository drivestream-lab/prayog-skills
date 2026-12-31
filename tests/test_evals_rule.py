"""A change to a skill or a format must also change evals."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.evals_changed import changed_paths, skills_or_formats_need_evals


class EvalsRule(unittest.TestCase):
    def test_a_skill_change_without_evals_fails(self):
        self.assertFalse(skills_or_formats_need_evals(["skills/review-paper/SKILL.md"]))

    def test_a_format_change_without_evals_fails(self):
        self.assertFalse(skills_or_formats_need_evals(["formats/brief.toml"]))

    def test_a_skill_change_with_evals_passes(self):
        self.assertTrue(skills_or_formats_need_evals([
            "skills/review-paper/SKILL.md",
            "evals/product/check-brief-sound.toml",
        ]))

    def test_an_unrelated_change_passes(self):
        self.assertTrue(skills_or_formats_need_evals(["prayog/cli.py"]))

    def test_a_failed_diff_is_not_an_empty_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            with self.assertRaises(RuntimeError):
                changed_paths(repo, "origin/does-not-exist")


if __name__ == "__main__":
    unittest.main()
