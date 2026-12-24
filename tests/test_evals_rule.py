"""A change to a skill or a format must also change evals."""
import unittest

from tests.evals_changed import skills_or_formats_need_evals


class EvalsRule(unittest.TestCase):
    def test_a_skill_change_without_evals_fails(self):
        self.assertFalse(skills_or_formats_need_evals(["skills/review-paper/SKILL.md"]))

    def test_a_format_change_without_evals_fails(self):
        self.assertFalse(skills_or_formats_need_evals(["formats/brief.toml"]))

    def test_a_skill_change_with_evals_passes(self):
        self.assertTrue(skills_or_formats_need_evals([
            "skills/review-paper/SKILL.md",
            "evals/brief/cases/brief-clean.toml",
        ]))

    def test_an_unrelated_change_passes(self):
        self.assertTrue(skills_or_formats_need_evals(["prayog/cli.py"]))


if __name__ == "__main__":
    unittest.main()
