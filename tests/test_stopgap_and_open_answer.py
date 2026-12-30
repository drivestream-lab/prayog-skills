"""Q8: what a stopgap and an open answer must hold."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

WRITERS = ("shape-item", "write-requirements")
SKILLS = WRITERS + ("review-paper",)

LINES = (
    "meanwhile says who does what, from when",
    "if it goes against another owner's recorded words, that owner says yes too",
    "not-known holds the owner's reply",
    "a question that has not been put yet is asked",
    "when several questions hang on one fact, ask that fact first",
    "before the first answer is written, ask who replies, a person or an agent, once",
    "an answer holds only the owner's words",
    "the writer's reading of it stands beside it, marked as such",
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class StopgapAndOpenAnswer(unittest.TestCase):
    def test_each_writing_skill_and_the_review_skill_hold_the_six_lines(self):
        for name in SKILLS:
            text = skill(name).lower()
            with self.subTest(skill=name):
                for line in LINES:
                    self.assertIn(line, text, line)

    def test_the_reviewer_weighs_a_stopgap_that_names_nobody(self):
        text = skill("review-paper").lower()
        self.assertIn("meanwhile", text)
        self.assertIn("must fix", text)
        self.assertIn("who does what", text)

    def test_the_reviewer_asks_the_other_owner_when_a_stopgap_goes_against_them(self):
        text = skill("review-paper").lower()
        self.assertIn("another owner's recorded words", text)
        self.assertIn("ask", text)
