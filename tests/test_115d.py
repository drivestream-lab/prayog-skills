"""Step 1.15 Part D: writers ask a person and never decide an answer."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


class WriterAsking(unittest.TestCase):
    def test_writers_give_each_question_a_kind_and_a_weighing(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("kind", text)
                self.assertIn("weighing", text)

    def test_writers_ask_a_person_one_question_at_a_time(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("one question at a time", text)
                self.assertIn("source", text)
                self.assertIn("confirmed", text)

    def test_writers_never_decide_an_answer(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("never decide an answer", text)
                self.assertNotIn("never write, change or remove an answer", text)

    def test_writers_show_provisional_answers_together(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("provisional", text)
