"""EE-01 to EE-05: Rules, proposed decisions, the must-fix threshold, and a paper judged by its own job."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402

RULE_CASES = (
    "prd-rules-bad-id",
    "prd-rules-no-source",
)
NEW_CLEAN_BRIEFS = (
    "brief-clean-run1",
    "brief-clean-run2",
)


class PlantedCases(unittest.TestCase):
    def test_each_rules_command_case_reports_only_its_code(self):
        for name, code in (
            ("prd-rules-bad-id", "PRD-M22"),
            ("prd-rules-no-source", "PRD-M23"),
        ):
            case = ROOT / "evals/prd/cases" / f"{name}.toml"
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(case, Path(tmp) / "w")
                codes = {f.code for f in checker.check(target)}
                self.assertEqual(codes, {code})

    def test_a_rule_source_handbook_reports_prd_m24(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "w"
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            (root / "prayog.toml").write_text(
                (ROOT / "evals/prd/base/prayog.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (root / "context").mkdir()
            (root / "context" / "programme.md").write_text(
                (ROOT / "evals/context/base/context/programme.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (item / "brief.md").write_text(
                (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            target = item / "prd.md"
            text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
            target.write_text(text.replace("- **Source:** OPQ-02", "- **Source:** handbook"), encoding="utf-8")
            self.assertEqual({f.code for f in checker.check(target)}, {"PRD-M24"})

    def test_the_proposed_visibility_case_passes_the_command_clean(self):
        case = ROOT / "evals/product/check-prd-owner-bypassed.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_two_new_clean_briefs_pass_the_command_clean(self):
        for name in NEW_CLEAN_BRIEFS:
            case = ROOT / "tests/carried/brief/cases" / f"{name}.toml"
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(case, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_a_prd_without_rules_still_passes_the_command(self):
        case = ROOT / "evals/product/check-prd-sound.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            if "## Rules" in text:
                start = text.index("## Rules")
                end = text.index("## Requirements")
                text = text[:start] + text[end:]
                target.write_text(text, encoding="utf-8")
            self.assertNotIn("## Rules", target.read_text(encoding="utf-8"))
            self.assertEqual([f.line() for f in checker.check(target)], [])


class FormatRules(unittest.TestCase):
    def test_the_prd_format_has_optional_rules_and_the_three_command_checks(self):
        fmt = formats.load("prd")
        rules = next(s for s in fmt["section"] if s["key"] == "rules")
        self.assertEqual(rules["title"], "Rules")
        self.assertEqual(rules["item_id"], "RUL-\\d{2,}")
        self.assertEqual(rules["fields"], ["Source"])
        required = next(a for a in fmt["attribute"] if a["id"] == "PRD-M01")
        self.assertNotIn("rules", required["sections"])
        ids = [a["id"] for a in fmt["attribute"]]
        for code in ("PRD-M22", "PRD-M23", "PRD-M24"):
            self.assertIn(code, ids)
        m22 = next(a for a in fmt["attribute"] if a["id"] == "PRD-M22")
        self.assertEqual(m22["rule"], "item-id")
        self.assertEqual(m22["section"], "rules")
        m23 = next(a for a in fmt["attribute"] if a["id"] == "PRD-M23")
        self.assertEqual(m23["rule"], "item-field")
        self.assertEqual(m23["fields"], ["Source"])
        m24 = next(a for a in fmt["attribute"] if a["id"] == "PRD-M24")
        self.assertEqual(m24["rule"], "field-pattern")
        self.assertEqual(m24["field"], "Source")
        self.assertIn("brief", m24["pattern"])
        self.assertIn("context", m24["pattern"])
        self.assertIn("proposed", m24["pattern"])
        self.assertIn("OPQ-", m24["pattern"])

    def test_j12_reads_otherwise_or_the_rules(self):
        fmt = formats.load("prd")
        j12 = next(a for a in fmt["attribute"] if a["id"] == "PRD-J12")
        text = j12["statement"].lower()
        self.assertIn("otherwise", text)
        self.assertIn("rules", text)
        self.assertIn("what the person sees", text)

    def test_j13_covers_a_proposed_rule_that_should_have_been_a_question(self):
        fmt = formats.load("prd")
        j13 = next(a for a in fmt["attribute"] if a["id"] == "PRD-J13")
        text = j13["statement"].lower()
        self.assertIn("proposed", text)
        self.assertIn("question", text)


class SkillGuidance(unittest.TestCase):
    def test_write_requirements_asks_only_for_the_costly_decisions(self):
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("target", text)
        self.assertIn("limit", text)
        self.assertIn("standing choice", text)
        self.assertIn("costs money", text)
        self.assertIn("one person's data", text)
        self.assertIn("proposed", text)
        self.assertIn("rules", text)
        self.assertNotIn("what a person loses", text)

    def test_review_paper_uses_the_must_fix_threshold(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("must fix only when", text)
        self.assertIn("the only repair is to put a question", text)
        self.assertIn("one person's data", text)
        self.assertIn("every other undecided point is a note", text)
        self.assertIn("not allowed", text)
        self.assertIn("need not repeat", text)
        self.assertNotIn("two different things", text)

    def test_review_paper_judges_a_paper_by_its_own_job(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("its own job", text)
        self.assertIn("next paper", text)

    def test_review_paper_checks_every_proposed_rule(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("proposed", text)
        self.assertIn("standing choice", text)
        self.assertIn("one person's data", text)


class CleanPrd(unittest.TestCase):
    def test_the_clean_prd_books_only_whole_hours_that_have_not_started(self):
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.assertNotIn("remaining time", text)
        self.assertNotIn("at least 30 minutes remain", text)
        self.assertIn("whole hour", text)
        self.assertIn("on the hour", text)
        self.assertIn("## Rules", text)

    def test_the_silent_decision_case_removes_every_line_that_answers_who_sees_a_booking(self):
        case = ROOT / "tests/carried/prd/cases/prd-silent-decision.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8").lower()
            self.assertNotIn("only their own bookings", text)
            self.assertNotIn("does not name who booked", text)
            self.assertNotIn("see who booked", text)


if __name__ == "__main__":
    unittest.main()
