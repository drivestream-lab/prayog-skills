"""Step 1.15 round two Part 4: record reads option letters and counts overturns."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

PROGRAMME = '''
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
'''

STDIN = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "answered_from_context": 0,
    "seconds": 1,
    "cost": None,
    "caused_by": None,
}


class RecordLetters(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        (self.root / "items" / "INIT-LIB-001").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def _count(self, answer: str, recommendation: str, status: str = "confirmed") -> int:
        paper = self.root / "items" / "INIT-LIB-001" / "brief.md"
        paper.write_text(
            '+++\npaper = "brief"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            '+++\n\n'
            "## Open questions\n\n### OPQ-01 Limit?\n- **Owner:** sponsor\n"
            "- **Kind:** choice\n- **Options:** (a) Two. (b) Three.\n"
            f"- **Recommendation:** {recommendation}\n"
            f"- **Answer:** {answer}\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-27\n"
            f"- **Status:** {status}\n",
            encoding="utf-8",
        )
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                sys.stdin = io.StringIO(json.dumps(STDIN))
                try:
                    code = main(["record", str(paper), "--json"])
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        self.assertIn(code, (0, 1), err.getvalue())
        if code == 1:
            self.assertIn("answer_lost", out.getvalue())
        runs = sorted((self.root / "runs").rglob("*.json"))
        data = json.loads(runs[-1].read_text())
        return data["recommendations_rejected"]

    def test_a_letter_in_brackets_anywhere_wins(self):
        self.assertEqual(self._count("Only a member may book, so (b)", "(a) Two."), 1)

    def test_a_bare_letter_counts_only_at_the_start(self):
        self.assertEqual(self._count("I want 20 minutes", "(a) Two."), 1)
        self.assertEqual(self._count("b. Three.", "(a) Two."), 1)
        self.assertEqual(self._count("b, Three.", "(a) Two."), 1)
        self.assertEqual(self._count("b: Three.", "(a) Two."), 1)

    def test_an_answer_in_the_owners_own_words_counts_as_rejected(self):
        self.assertEqual(self._count("Keep the desk booking", "(a) Two."), 1)

    def test_an_assumed_answer_replaced_by_the_owners_words_raises_the_total(self):
        self.assertEqual(self._count("(a) Two.", "(a) Two.", status="assumed"), 0)
        self.assertEqual(self._count("Twenty minutes after the start", "(a) Two."), 1)
