"""record writes one run file, and for a paper with a status its item-record file."""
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
    "skill": "write-requirements",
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


class RecordWrites(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        self.prd = item / "prd.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_record(self, argv, stdin=""):
        out, err = io.StringIO(stdin), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        return code, err.getvalue()

    def test_record_writes_a_run_and_the_item_file(self):
        code, err = self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.assertEqual(code, 0, err)
        runs = list((self.root / "runs").rglob("*.json"))
        self.assertEqual(len(runs), 1)
        data = json.loads(runs[0].read_text())
        self.assertEqual(data["paper"], "prd")
        self.assertEqual(data["item"], "INIT-LIB-001")
        records = list((self.root / "items" / "INIT-LIB-001" / "record").glob("*.json"))
        names = {p.name for p in records}
        self.assertIn("item.json", names)
        paper_files = [p for p in records if p.name != "item.json"]
        self.assertEqual(len(paper_files), 1)
        held = json.loads(paper_files[0].read_text())
        self.assertEqual(held["status"], "in-review")

    def test_two_runs_write_two_files(self):
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        runs = list((self.root / "runs").rglob("*.json"))
        self.assertEqual(len(runs), 2)

    def test_override_lets_next_offer_one_more_round(self):
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### F-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        code, err = self.run_record(["record", str(review), "--override", "sponsor asked for one more round"])
        self.assertEqual(code, 0, err)
        out = io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["next", "INIT-LIB-001", "--json"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["skill"], "review-paper")


if __name__ == "__main__":
    unittest.main()
