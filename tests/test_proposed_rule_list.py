"""FF-01 to FF-07: one stop per PRD, a narrower ask list, late findings, and the sample papers."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402

CONTEXT_BASES = (
    "evals/shape/base/context/programme.md",
    "evals/prd/base/context/programme.md",
    "evals/review/base/context/programme.md",
    "evals/brief/base/context/programme.md",
    "evals/context/base/context/programme.md",
)
HOURS = "Central is open to members Monday to Saturday, 09:00 to 18:00"


class FormatRules(unittest.TestCase):
    def test_j12_says_an_unwritten_refusal_is_not_a_gap(self):
        fmt = formats.load("prd")
        j12 = next(a for a in fmt["attribute"] if a["id"] == "PRD-J12")
        text = j12["statement"].lower()
        self.assertIn("unless the paper says otherwise", text)
        self.assertIn("changes nothing", text)
        self.assertIn("told why", text)
        self.assertIn("need not repeat", text)

    def test_j13_finds_a_proposed_rule_only_on_the_narrow_list(self):
        fmt = formats.load("prd")
        j13 = next(a for a in fmt["attribute"] if a["id"] == "PRD-J13")
        text = j13["statement"].lower()
        self.assertIn("proposed", text)
        self.assertIn("as it is written", text)
        self.assertIn("target", text)
        self.assertIn("limit", text)
        self.assertIn("standing choice", text)
        self.assertIn("money", text)
        self.assertIn("one person's data", text)
        self.assertNotIn("what a person loses", text)
        self.assertNotIn("an option would change", text)

    def test_a_brief_measure_needs_what_is_counted_the_target_and_by_when(self):
        fmt = formats.load("brief")
        j01 = next(a for a in fmt["attribute"] if a["id"] == "BRF-J01")
        text = j01["statement"].lower()
        self.assertIn("what is counted", text)
        self.assertIn("target", text)
        self.assertIn("by when", text)
        self.assertIn("nothing else", text)

    def test_item_ids_stay_as_the_formats_already_specify(self):
        brief = formats.load("brief")
        prd = formats.load("prd")
        review = formats.load("review")
        context = formats.load("context")
        self.assertEqual(next(s for s in brief["section"] if s["key"] == "expectations")["item_id"], "EXP-\\d{2,}")
        self.assertEqual(next(s for s in prd["section"] if s["key"] == "requirements")["item_id"], "REQ-\\d{2,}")
        self.assertEqual(next(s for s in prd["section"] if s["key"] == "rules")["item_id"], "RUL-\\d{2,}")
        self.assertEqual(next(s for s in prd["section"] if s["key"] == "risks")["item_id"], "RSK-\\d{2,}")
        self.assertEqual(next(s for s in review["section"] if s["key"] == "findings")["item_id"], "FND-\\d{2,}")
        self.assertEqual(next(s for s in context["section"] if s["key"] == "facts")["item_id"], "FCT-\\d{2,}")


class SkillGuidance(unittest.TestCase):
    def test_write_requirements_asks_once_and_only_on_the_narrow_list(self):
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("asks once", text)
        self.assertIn("standing choice", text)
        self.assertIn("costs money", text)
        self.assertIn("one person's data", text)
        self.assertIn("complete", text)
        self.assertIn("simplest rule", text)
        self.assertIn("never fill a gap quietly", text)
        self.assertNotIn("what a person loses", text)
        self.assertNotIn("never fills a gap quietly", text)

    def test_review_paper_uses_the_narrow_proposed_list_and_late_finding_rule(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("standing choice", text)
        self.assertIn("one person's data", text)
        self.assertIn("from round 2", text)
        self.assertIn("unchanged text", text)
        self.assertIn("contradict", text)
        self.assertIn("need not repeat", text)
        self.assertIn("what is counted", text)
        self.assertIn("next paper", text)
        self.assertNotIn("what a person loses", text)


class SamplePapers(unittest.TestCase):
    def test_the_chain_and_prd_contexts_name_central_opening_hours(self):
        for rel in CONTEXT_BASES:
            text = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(path=rel):
                self.assertIn(HOURS, text)
                target = ROOT / rel
                self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_clean_prd_holds_the_three_proposed_rules(self):
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.assertIn("A moved booking keeps its length and still meets every rule for a booking.", text)
        self.assertIn("upcoming until it ends, is cancelled or is released", text)
        self.assertIn("confirms arrival, at the branch, from the start and before 15 minutes have passed", text)
        self.assertIn("**Source:** proposed", text)
        review = (ROOT / "evals/review/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.assertEqual(text, review)

    def test_the_silent_decision_case_does_not_cite_a_removed_rule(self):
        case = ROOT / "tests/carried/prd/cases/prd-silent-decision.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            self.assertNotIn("RUL-04 holds", text)
            self.assertNotIn("### RUL-04", text)
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_proposed_visibility_case_does_not_keep_the_answered_question(self):
        case = ROOT / "evals/product/check-prd-owner-bypassed.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            self.assertIn("Every member sees who booked a room", text)
            self.assertNotIn("### OPQ-02", text)
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_length_contradiction_case_passes_the_command_clean(self):
        case = ROOT / "tests/carried/prd/cases/prd-contradicts-length.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            self.assertIn("14:00 to 17:00", text)
            self.assertIn("1 or 2 whole hours", text)
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_first_brief_of_after_ee_run_3_passes_the_command_clean(self):
        case = ROOT / "tests/carried/brief/cases/brief-clean-run3.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


if __name__ == "__main__":
    unittest.main()
