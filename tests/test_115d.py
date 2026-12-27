"""Step 1.15 third push Parts 3 and 4: one path, conflict, approved, replaced answer, review."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


class WriterAsking(unittest.TestCase):
    def test_when_next_offers_confirm_the_named_skill_shows_the_assumed_answers(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            top = "\n".join(text.splitlines()[:16]).lower()
            with self.subTest(skill=name):
                self.assertIn("confirm", top)
                self.assertIn("no step", top)
                self.assertIn("one by one", top)
                self.assertIn("check", top)
                self.assertIn("record", top)

    def test_writers_give_each_question_a_kind_and_a_weighing(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("kind", text)
                self.assertIn("weighing", text)

    def test_writers_do_not_ask_whether_a_person_is_there(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertNotIn("person is in the session", text)
                self.assertNotIn("nobody is there", text)
                self.assertNotIn("nobody", text)

    def test_writers_take_one_path(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("assumed", text)
                self.assertIn("recommendation", text)
                self.assertIn("one by one", text)
                self.assertIn("heavy", text)
                self.assertIn("last act", text)
                self.assertIn("already saved", text)
                self.assertIn("source", text)
                self.assertIn("confirmed", text)
                self.assertIn("owner", text)

    def test_writers_never_confirm_without_the_person(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("never", text)
                self.assertIn("confirmed", text)
                self.assertNotIn("never decide an answer", text)

    def test_a_conflict_is_always_a_question(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertIn("conflict:", text)
                self.assertIn("always", text.lower())
                self.assertIn("question", text.lower())
                self.assertNotIn("not on record", text.lower())
                self.assertNotIn("for a person", text.lower())
                self.assertIn("silent choice", text.lower())

    def test_writers_approve_only_after_a_passing_review_newer_than_the_last_overturn(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("approved", text)
                self.assertIn("latest review", text)
                self.assertIn("overturn", text)
                self.assertIn("in-review", text)

    def test_after_a_replaced_answer_the_paper_is_not_approved_in_that_run(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("replaced", text)
                self.assertIn("draft", text)
                self.assertIn("in-review", text)
                self.assertIn("not set to approved", text)

    def test_writers_write_decided_by_as_role_holder_and_date(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertIn("by an agent", text)
                self.assertIn("Decided by", text)

    def test_write_requirements_works_from_a_reviewed_brief(self):
        text = (SKILLS / "write-requirements" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("from an approved brief", text)
        self.assertIn("next", text)

    def test_a_rule_says_brief_only_when_the_brief_says_what_the_rule_says(self):
        text = (SKILLS / "write-requirements" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("brief", text)
        self.assertIn("only when the brief says", text)
        self.assertIn("paper and the question", text)

    def test_review_paper_does_not_treat_an_assumed_answer_as_a_finding(self):
        text = (SKILLS / "review-paper" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("An assumed answer is not a finding in itself. About a question,", text)
        self.assertIn("not a finding", text.lower())

    def test_review_paper_asks_for_a_situation_on_a_contradiction(self):
        text = (SKILLS / "review-paper" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Situation", text)
        self.assertIn("every round", text.lower())
        self.assertIn("note", text.lower())

    def test_review_paper_treats_a_source_that_does_not_say_as_must_fix(self):
        text = (SKILLS / "review-paper" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("source does not say", text)
        self.assertIn("must fix", text)
