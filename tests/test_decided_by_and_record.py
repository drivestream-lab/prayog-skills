"""Step 1.15 third push Part 2: Record, Decided by, rule Source, Situation."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402
from prayog.paper import Unreadable  # noqa: E402

CASES = {
    "evals/brief/cases/brief-record-outside-question.toml": "BRF-M37",
    "evals/brief/cases/brief-decided-by-agent.toml": "BRF-M38",
    "evals/brief/cases/brief-decided-by-skill.toml": "BRF-M38",
    "evals/brief/cases/brief-decided-by-no-date.toml": "BRF-M38",
    "evals/prd/cases/prd-record-outside-question.toml": "PRD-M39",
    "evals/prd/cases/prd-decided-by-agent.toml": "PRD-M40",
    "evals/prd/cases/prd-decided-by-skill.toml": "PRD-M40",
    "evals/prd/cases/prd-decided-by-no-date.toml": "PRD-M40",
    "evals/review/cases/review-contradiction-no-situation.toml": "REV-M06",
}


class FormatChecks(unittest.TestCase):
    def _codes(self, case: Path) -> set[str]:
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            return {f.code for f in checker.check(target)}

    def test_each_new_mechanical_case_gives_its_own_code(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from form_lines import broken
        for name, code in CASES.items():
            with self.subTest(case=name):
                self.assertIn(code, {f.code for f in checker.check(broken(code))})

    def test_a_rule_source_may_name_the_brief_and_a_question(self):
        self.assertEqual(
            self._codes(ROOT / "tests/carried/prd/cases/prd-source-brief-question.toml"),
            set(),
        )

    def test_decided_by_refuses_a_digit_name_and_a_name_with_a_space(self):
        want = {
            "evals/brief/cases/brief-decided-by-digit.toml": "BRF-M38",
            "evals/brief/cases/brief-decided-by-space.toml": "BRF-M38",
            "evals/prd/cases/prd-decided-by-digit.toml": "PRD-M40",
            "evals/prd/cases/prd-decided-by-space.toml": "PRD-M40",
        }
        sys.path.insert(0, str(ROOT / "tests"))
        from form_lines import broken
        for name, code in want.items():
            with self.subTest(case=name):
                self.assertIn(code, {f.code for f in checker.check(broken(code))})

    def test_the_round_two_conflict_brief_is_a_finding_not_a_pass(self):
        path = ROOT / (
            "docs/phases/scratch.1-runs/after-115-r2/answer/"
            "answer-conflict-1/items/INIT-LIB-001/brief.md"
        )
        try:
            codes = {f.code for f in checker.check(path)}
        except Unreadable as err:
            self.fail(f"check refused {err.code}: {err.message}")
        self.assertIn("BRF-M37", codes)
