"""Q2: a repair that was carried out does not break the review file."""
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

from prayog import checker  # noqa: E402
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


class RepairCarriedOut(unittest.TestCase):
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
            'status = "approved"', 'status = "draft"'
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
        time.sleep(1.1)
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def set_status(self, status):
        text = self.brief.read_text(encoding="utf-8")
        for old in ("draft", "in-review", "approved"):
            text = text.replace(f'status = "{old}"', f'status = "{status}"', 1)
        self.brief.write_text(text, encoding="utf-8")

    def write_review(self, findings, rnd=1, verdict="send-back"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def pair(self, status="open"):
        return (
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n"
            f"- **Status:** {status}\n"
            f"- **Replace:** {OLD}\n- **With:** {NEW}\n"
        )

    def first_version(self):
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.set_status("in-review")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)

    def test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record(self):
        self.first_version()
        self.write_review(self.pair("open"))
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        code, out, err = self.run_cmd(["check", str(self.review)])
        self.assertEqual(code, 0, err + out)
        self.assertEqual([f.line() for f in checker.check(self.review)], [])
        self.write_review(self.pair("fixed"), rnd=2, verdict="pass")
        code, out, err = self.record(
            self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0)
        )
        self.assertEqual(code, 0, err + out)

    def test_an_open_finding_still_needs_replace_once_in_the_paper(self):
        self.first_version()
        self.write_review(
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n"
            "- **Replace:** words that are not in the paper\n"
            f"- **With:** {NEW}\n"
        )
        found = {f.code for f in checker.check(self.review)}
        self.assertIn("REV-M09", found)

    def test_a_fixed_finding_still_needs_both_fields(self):
        self.first_version()
        self.write_review(
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n"
            f"- **Replace:** {OLD}\n"
        )
        found = {f.code for f in checker.check(self.review)}
        self.assertIn("REV-M09", found)
