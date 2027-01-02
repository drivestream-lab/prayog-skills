"""GG-01 to GG-05: a proposed rule judged as written, context that holds, and the sample papers."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402

CLEAN_PRD = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")
REVIEW_PRD = (ROOT / "evals/review/base/items/INIT-LIB-001/prd.md")


class FormatRules(unittest.TestCase):
    def test_j13_judges_a_proposed_rule_as_it_is_written(self):
        fmt = formats.load("prd")
        j13 = next(a for a in fmt["attribute"] if a["id"] == "PRD-J13")
        text = j13["statement"].lower()
        self.assertIn("as it is written", text)
        self.assertIn("changes a target", text)
        self.assertNotIn("an option would change", text)

    def test_j05_allows_an_unconfirmed_fact_as_a_proposed_rule(self):
        fmt = formats.load("prd")
        j05 = next(a for a in fmt["attribute"] if a["id"] == "PRD-J05")
        text = j05["statement"].lower()
        self.assertIn("proposed", text)
        self.assertIn("risk", text)
        self.assertIn("open question", text)

    def test_a_brief_measure_window_holds_for_all_and_a_duration_needs_no_date(self):
        fmt = formats.load("brief")
        j01 = next(a for a in fmt["attribute"] if a["id"] == "BRF-J01")
        text = j01["statement"].lower()
        self.assertIn("one window", text)
        self.assertIn("all of them", text)
        self.assertIn("how long one action takes", text)
        self.assertIn("needs no date", text)


class SkillGuidance(unittest.TestCase):
    def test_write_requirements_asks_when_the_rule_it_would_propose_is_costly(self):
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("the rule", text)
        self.assertIn("would propose", text)
        self.assertIn("without a value", text)
        self.assertIn("proposed", text)
        self.assertNotIn("an option would change", text)

    def test_review_paper_drops_what_is_not_a_finding_before_writing_one(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("as it is written", text)
        self.assertIn("already answers", text)
        self.assertIn("refusal is not described", text)
        self.assertIn("one fault is one finding", text)
        self.assertIn("hold for every paper", text)
        self.assertIn("one window", text)
        self.assertIn("needs no date", text)
        self.assertNotIn("an option would change", text)
        self.assertNotIn("prd-j13", text)


class SamplePapers(unittest.TestCase):
    def test_the_clean_prd_is_the_text_the_review_gave(self):
        text = CLEAN_PRD.read_text(encoding="utf-8")
        self.assertEqual(text, REVIEW_PRD.read_text(encoding="utf-8"))
        self.assertIn("Staff cancel or move any booking in under 1 minute", text)
        self.assertIn("counted from the times in", text)
        self.assertIn("counted from the booking records, shows it false", text)
        self.assertIn("A moved booking keeps its length and still meets every rule for a booking.", text)
        self.assertIn("A booking is upcoming until it ends, is cancelled or is released.", text)
        self.assertIn("Only the member who booked confirms arrival, at the branch, from the start and before 15 minutes have passed.", text)
        self.assertIn("Every booking falls within the hours Central is open", text)
        self.assertIn("When the member confirms before the start, they are told it is too early.", text)
        self.assertEqual([f.line() for f in checker.check(CLEAN_PRD)], [])

    def test_the_silent_decision_case_makes_a_reader_ask_whether_names_are_shown(self):
        case = ROOT / "tests/carried/prd/cases/prd-silent-decision.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            self.assertNotIn("### RUL-04", text)
            self.assertNotIn("### OPQ-02", text)
            self.assertNotIn("who may see it and cancel it", text)
            self.assertIn("See every booking of the 6 Central study rooms, then book a free study room.", text)
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_answered_question_case_leaves_hours_and_the_early_confirm_unwritten(self):
        case = ROOT / "tests/carried/prd/cases/prd-answered-question.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            case_text = case.read_text(encoding="utf-8")
            self.assertIn("### RUL-08", case_text)
            self.assertIn("When the member confirms before the start", case_text)
            self.assertNotIn("### RUL-08", text)
            self.assertNotIn("When the member confirms before the start", text)
            self.assertIn("**Answer:** No limit in the first release.", text)
            self.assertIn("**Source:** owner", text)
            self.assertIn("**Status:** confirmed", text)
            self.assertEqual([f.line() for f in checker.check(target)], [])


if __name__ == "__main__":
    unittest.main()
