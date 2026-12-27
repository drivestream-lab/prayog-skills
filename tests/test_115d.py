"""Step 1.15 round two Parts 5 and 5b: writers assume, review-paper, Record."""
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

    def test_with_nobody_there_writers_assume_the_recommendation(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("assumed", text)
                self.assertIn("recommendation", text)
                self.assertIn("nobody", text)

    def test_writers_never_confirm_without_the_person(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("never", text)
                self.assertIn("confirmed", text)
                self.assertNotIn("never decide an answer", text)

    def test_writers_leave_record_out_except_for_a_conflict(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertIn("conflict:", text)
                self.assertNotIn("not on record", text.lower())
                self.assertNotIn("for a person", text.lower())

    def test_writers_show_assumed_answers_together_heavy_first(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("assumed", text)
                self.assertIn("heavy", text)

    def test_writers_approve_only_when_no_answer_is_assumed(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("approved", text)
                self.assertIn("assumed", text)

    def test_write_requirements_works_from_a_reviewed_brief(self):
        text = (SKILLS / "write-requirements" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("from an approved brief", text)
        self.assertIn("next", text)

    def test_review_paper_does_not_treat_an_assumed_answer_as_a_finding(self):
        text = (SKILLS / "review-paper" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("assumed", text)
        self.assertIn("not a finding", text)
