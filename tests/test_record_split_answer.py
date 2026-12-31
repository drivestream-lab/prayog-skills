"""Step 1.19: what walk 8 taught. Tests first. No new planted cases."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
"""

STDIN = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 1,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

DETAIL = "A detail inside a target already set is kind choice, owner product"
CASE_COUNT = 261


def statement(kind: str, code: str) -> str:
    return next(a["statement"] for a in formats.load(kind)["attribute"] if a["id"] == code)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class WalkEightFormats(unittest.TestCase):
    def test_j08_and_prd_j17_hold_who_owns_a_targets_details(self):
        for kind, code in (("brief", "BRF-J08"), ("prd", "PRD-J17")):
            text = statement(kind, code)
            with self.subTest(code=code):
                self.assertIn("detail inside a target already set", text)
                self.assertIn("kind choice", text)
                self.assertIn("owned by product", text)
                self.assertIn("unless the context says otherwise", text)
                self.assertIn("one owner", text.lower())
                self.assertIn("two questions", text)

    def test_j10_names_every_source_and_keeps_its_last_sentence(self):
        text = statement("brief", "BRF-J10")
        self.assertIn("no source gives", text)
        self.assertIn("intake", text)
        self.assertIn("context", text)
        self.assertIn("confirmed answer", text)
        self.assertIn("said:", text)
        self.assertIn("code:", text)
        self.assertIn("writer's own work", text)
        self.assertNotIn("neither the intake nor the context says", text)

    def test_j11_takes_a_said_as_given_unless_context_or_code_contradicts(self):
        text = statement("brief", "BRF-J11")
        self.assertIn("neither the intake nor the context", text)
        self.assertIn("said: role, date", text)
        self.assertIn("taken as given unless the context or the code contradicts it", text)

    def test_j16_and_prd_j20_name_both_clashing_answers(self):
        for kind, code in (("brief", "BRF-J16"), ("prd", "PRD-J20")):
            text = statement(kind, code)
            with self.subTest(code=code):
                self.assertIn("Two confirmed answers that clash", text)
                self.assertIn("names both", text)
                self.assertIn("does not say which holds", text)

    def test_j17_covers_a_result_as_well_as_a_target(self):
        text = statement("brief", "BRF-J17")
        self.assertIn("target or a result", text)
        self.assertIn("never written only as a behaviour item", text)


class WalkEightSkills(unittest.TestCase):
    def test_no_writer_holds_the_detail_owner_sentence(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertNotIn(DETAIL, text)
                self.assertNotIn("owner product, unless the context says otherwise", text)

    def test_a_persons_fact_is_never_taken_out_after_a_fix(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertNotIn("One without is taken out and becomes a question", text)
                self.assertIn("One that you added and no source gives is taken out", text)
                self.assertIn("What a person gave is never taken out", text)
                self.assertIn("said:", text)
                self.assertIn("When you cannot tell who said it, keep it and ask", text)
                self.assertIn("Never guess who", text)

    def test_a_no_change_note_is_accepted_and_changes_nothing(self):
        review = skill("review-paper")
        self.assertIn("List in one note for the approver every `said:`", review)
        self.assertIn("Its Rule is `no change`", review)
        self.assertIn("never as a rule to adopt", review)

    def test_writers_show_two_clashing_confirmed_answers(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("When two confirmed answers clash", text)
                self.assertIn("word for word", text)
                self.assertIn("Recommend only the wording that keeps both", text)
                self.assertIn("the measure stays as it is until the owner replies", text)
                self.assertIn("Do not change the measure before that", text)
                self.assertIn("An answer with two deciders is split into two questions. The one that keeps the id carries the old words in Replaced", text)
                self.assertIn("Never write a decider you know to be wrong", text)

    def test_shape_item_makes_a_result_an_expectation_and_gives_a_limit_todays_figure(self):
        text = skill("shape-item")
        self.assertIn("An ask that is a result is an expectation", text)
        self.assertIn("how the sponsor would judge it", text)
        self.assertIn("A behaviour says what happens in one situation", text)
        self.assertIn("a limit set against today carries today's figure when the context has it", text)


class WalkEightCases(unittest.TestCase):
    def test_the_planted_case_count_did_not_grow(self):
        found = list((ROOT / "evals" / "product").glob("*.toml"))
        self.assertEqual(len(found), 45)

    def test_the_two_clean_cases_hold_a_product_owned_detail_and_stay_clean(self):
        for name in (
            "tests/carried/brief/cases/brief-passed-on-clean.toml",
            "tests/carried/prd/cases/prd-answer-agrees-clean.toml",
        ):
            text = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(case=name):
                self.assertIn("Owner:** product", text)
                self.assertIn("Kind:** choice", text)
                if name.endswith("brief-passed-on-clean.toml"):
                    self.assertIn("Status:** later", text)
                else:
                    self.assertIn("product, by a person", text)
            with tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [], name)

    def test_said_clean_puts_the_said_time_in_the_sum(self):
        text = (ROOT / "tests/carried/brief/cases/brief-said-clean.toml").read_text(encoding="utf-8")
        self.assertIn("about 4 minutes (said: product, 2026-12-20)", text)
        self.assertIn("EXP-03", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-said-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_base_intake_does_not_hold_the_two_open_asks(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md").read_text(encoding="utf-8")
        self.assertNotIn("A member is told at once when their room is released", text)
        self.assertNotIn("Staff find a booking in one place", text)

    def test_open_clean_places_those_asks_in_the_intake(self):
        text = (ROOT / "tests/carried/brief/cases/brief-behaviour-open-clean.toml").read_text(encoding="utf-8")
        self.assertIn("[[place]]", text)
        self.assertIn("A member is told at once when their room is released", text)
        self.assertIn("Staff find a booking in one place", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-behaviour-open-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_opposite_target_case_says_zero_in_the_intake_and_the_sum(self):
        text = (ROOT / "tests/carried/brief/cases/brief-target-invites-opposite.toml").read_text(encoding="utf-8")
        self.assertIn("[[place]]", text)
        self.assertIn("0%", text)
        self.assertIn("Sum:", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(
                ROOT / "tests/carried/brief/cases/brief-target-invites-opposite.toml", Path(tmp) / "w"
            )
            self.assertEqual([f.line() for f in checker.check(target)], [])






if __name__ == "__main__":
    unittest.main()
