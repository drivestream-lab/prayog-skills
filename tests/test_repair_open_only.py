"""P1: only the must-fix findings that were open when the review was recorded need the pair."""
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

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

STDIN_BRIEF = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

JOURNEY = {
    "member": {
        "first": "REQ-01",
        "first alone": "nothing",
        "when something changes": "REQ-02",
        "when something changes alone": "nothing",
        "when it is late": "REQ-03",
        "when it is late alone": "nothing",
        "when it is not known": "RUL-04",
        "when it is not known alone": "nothing",
        "when it ends": "REQ-02",
        "when it ends alone": "nothing",
        "when a limit is broken after launch": "REQ-05",
        "when a limit is broken after launch alone": "nothing",
    },
    "staff": {
        "first": "REQ-04",
        "first alone": "nothing",
        "when something changes": "REQ-04",
        "when something changes alone": "nothing",
        "when it is late": "RUL-10",
        "when it is late alone": "nothing",
        "when it is not known": "design",
        "when it is not known alone": "nothing",
        "when it ends": "REQ-04",
        "when it ends alone": "nothing",
        "when a limit is broken after launch": "REQ-06",
        "when a limit is broken after launch alone": "nothing",
    },
}

STDIN_REVIEW = {
    "skill": "review-paper",
    "model": "test-model",
    "outcome": "findings",
    "must_fix": 1,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": JOURNEY,
}


OLD = "because those need a separate policy review."
NEW = "because those need a separate policy review later."


class RepairOpenOnly(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(
            ROOT / "evals/context/base/context/programme.md",
            self.root / "context" / "programme.md",
        )
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def record(self, path, given):
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def write_review(self, findings: str, rnd=1):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def round_one_then_two(self, second_findings: str):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(
            "### FND-01 A first fault\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Problem\"\n- **Why:** A gap.\n"
            "- **Status:** open\n",
            rnd=1,
        )
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(second_findings, rnd=2)
        self.assertEqual(self.record(self.review, {**STDIN_REVIEW, "must_fix": 2})[0], 0)

    def test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair(self):
        self.round_one_then_two(
            "### FND-01 A first fault\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Problem\"\n- **Why:** A gap.\n"
            "- **Status:** fixed\n\n"
            "### FND-02 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n"
            f"- **Replace:** {OLD}\n- **With:** {NEW}\n"
        )
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n",
            "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n",
            1,
        )
        self.review.write_text(review, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("stopped: review_rounds", out)
        self.assertIn("write-requirements (product)", out)

    def test_an_open_finding_without_a_pair_does_not_pass(self):
        self.round_one_then_two(
            "### FND-01 A first fault\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Problem\"\n- **Why:** A gap.\n"
            "- **Status:** fixed\n\n"
            "### FND-02 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n"
            f"- **Replace:** {OLD}\n- **With:** {NEW}\n\n"
            "### FND-03 No pair\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Appetite\"\n- **Why:** A gap.\n"
            "- **Status:** open\n"
        )
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n",
            "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n",
            1,
        )
        self.review.write_text(review, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("write-requirements (product)", out)
        self.assertTrue(
            "stopped: review_rounds" in out or "shape-item (product)" in out,
            out,
        )
