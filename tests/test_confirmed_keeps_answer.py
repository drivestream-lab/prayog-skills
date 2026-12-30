"""N3: a confirmed question keeps the answer, not the discussion."""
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

STDIN = {
    "skill": "write-requirements",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 2,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": {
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
    },
}

OPTIONS = (
    "- **Options:** (a) A member sees only their own bookings. Staff see who booked each room. "
    "The free-room list names no member. (b) Every member sees who booked a room.\n"
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class ConfirmedKeepsAnswer(unittest.TestCase):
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
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.prd = item / "prd.md"
        self.brief = item / "brief.md"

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

    def record(self):
        return self.run_cmd(["record", str(self.prd)], json.dumps(STDIN))

    def latest(self):
        files = sorted((self.root / "runs").rglob("*.json"), key=lambda p: p.name)
        return json.loads(files[-1].read_text(encoding="utf-8"))

    def test_the_clean_prd_confirmed_question_holds_no_options(self):
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        block = text.split("### OPQ-02", 1)[1]
        self.assertNotIn("**Options:**", block)
        self.assertNotIn("**Weighing:**", block)
        self.assertIn("A member sees only their own bookings", block)
        self.assertEqual([f.line() for f in checker.check(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")], [])

    def test_a_confirmed_question_that_still_holds_options_is_reported(self):
        text = self.prd.read_text(encoding="utf-8")
        if "**Options:**" not in text.split("### OPQ-02", 1)[1]:
            text = text.replace(
                "### OPQ-02 Who may see who booked a room?\n- **Owner:** sponsor\n- **Kind:** personal-data\n",
                "### OPQ-02 Who may see who booked a room?\n- **Owner:** sponsor\n- **Kind:** personal-data\n" + OPTIONS,
            )
            self.prd.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(self.prd)}
        self.assertTrue(codes & {"PRD-M49", "BRF-M53"})

    def test_an_assumed_question_keeps_its_options(self):
        text = self.prd.read_text(encoding="utf-8")
        self.assertIn("**Status:** assumed", text)
        block = text.split("### OPQ-01", 1)[1].split("### OPQ-02", 1)[0]
        self.assertIn("**Options:**", block)
        self.assertEqual([f.line() for f in checker.check(self.prd)], [])

    def test_record_keeps_the_four_fields_as_they_stood(self):
        text = self.prd.read_text(encoding="utf-8")
        if OPTIONS.strip() not in text:
            text = text.replace(
                "- **Answer:** A member sees only their own bookings.",
                OPTIONS + "- **Answer:** A member sees only their own bookings.",
            )
            # first record while options still stand, as at the moment of answering
            self.prd.write_text(text, encoding="utf-8")
        self.assertEqual(self.record()[0], 0)
        held = self.latest().get("confirmed_choice") or []
        row = next(item for item in held if item.get("id") == "OPQ-02")
        self.assertIn("(a)", row.get("options") or "")
        time.sleep(1.1)
        clean = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.prd.write_text(clean, encoding="utf-8")
        self.assertEqual(self.record()[0], 0)
        held = self.latest().get("confirmed_choice") or []
        row = next(item for item in held if item.get("id") == "OPQ-02")
        self.assertIn("(a)", row.get("options") or "")

    def test_a_confirmed_answer_that_is_only_a_letter_is_still_reported(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        text += (
            "\n## Open questions\n\n### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Answer:** (a).\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
        )
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(self.brief)}
        self.assertTrue(codes)

    def test_writers_take_the_four_fields_out_once_confirmed(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertNotIn("kept on a question that was asked with them", text)
                self.assertIn("Once a question is confirmed, take Options, Weighing, Recommendation and Reason out", text)
                self.assertIn("never as a letter alone", text)
