"""The scorer for reviewer runs."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import score  # noqa: E402

CASES = ROOT / "evals/prd/cases"
HEAD = '+++\npaper = "review"\nformat = 1\nid = "INIT-LIB-001"\nof = "prd.md"\nround = 1\nverdict = "{v}"\nreviewer = "R"\n+++\n\n## Findings\n'
FINDING = '\n### F-01 x\n- **Attribute:** {a}\n- **Weight:** {w}\n- **Quote:** "{q}"\n- **Why:** because.\n- **Status:** open\n'


class Score(unittest.TestCase):
    def review(self, tmp, verdict, findings=""):
        path = Path(tmp) / "prd-review.md"
        path.write_text(HEAD.format(v=verdict) + findings, encoding="utf-8")
        return path

    def test_caught_missed_and_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            hit = self.review(tmp, "send-back", FINDING.format(a="PRD-J03", w="must fix", q="Affects: Staff."))
            self.assertEqual(score.score(CASES / "prd-missing-party.toml", hit), "caught")
            wrong = self.review(tmp, "send-back", FINDING.format(a="PRD-J01", w="must fix", q="Affects: Staff."))
            self.assertEqual(score.score(CASES / "prd-missing-party.toml", wrong), "missed")
            self.assertEqual(score.score(CASES / "prd-clean.toml", wrong), "false-alarm")
            clean = self.review(tmp, "pass")
            self.assertEqual(score.score(CASES / "prd-clean.toml", clean), "clean-pass")
            self.assertEqual(score.score(CASES / "prd-missing-party.toml", clean), "missed")
            note = self.review(tmp, "pass", FINDING.format(a="PRD-J07", w="note", q="x"))
            self.assertEqual(score.score(CASES / "prd-clean.toml", note), "clean-pass")

    def test_a_review_that_breaks_its_format_scores_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = self.review(tmp, "maybe")
            self.assertEqual(score.score(CASES / "prd-clean.toml", bad), "invalid-review")


if __name__ == "__main__":
    unittest.main()
