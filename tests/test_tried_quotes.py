"""Q7: a tried case quotes what it was held against."""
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
}

LIMIT_OLD = "Member cancellations stay under 8 in 100 bookings."
LIMIT_NEW = "Member cancellations stay under 6 in 100 bookings."
MEASURE_OLD = "70% of study room bookings are made by members without staff, read 8 weeks after launch."
MEASURE_NEW = "80% of study room bookings are made by members without staff, read 8 weeks after launch."
WORDS = "70% of study room bookings are made by members without staff"


class TriedQuotes(unittest.TestCase):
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

    def first_version_then_send_back(self):
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(
                'status = "draft"', 'status = "in-review"'
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 A limit is short\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Cancellations\"\n- **Why:** The clock is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)

    def row(self, ident, against):
        return {
            "id": ident,
            "case": "A member cancels after the room is already empty.",
            "result": "The count still holds.",
            "against": against,
        }

    def test_record_refuses_an_id_without_the_words_it_was_held_against(self):
        self.first_version_then_send_back()
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF, tried=[self.row("LIM-01", "EXP-01")])
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 2, err + out)
        self.assertIn("EXP-01", err + out)

    def test_record_refuses_words_that_do_not_stand_in_that_item(self):
        self.first_version_then_send_back()
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(
            STDIN_BRIEF,
            tried=[self.row("LIM-01", "EXP-01: members fly to the moon")],
        )
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 2, err + out)
        self.assertIn("EXP-01", err + out)

    def test_record_takes_the_id_and_the_words_that_stand_in_that_item(self):
        self.first_version_then_send_back()
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(
            STDIN_BRIEF,
            tried=[self.row("LIM-01", f"EXP-01: {WORDS}")],
        )
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)

    def test_a_changed_measure_needs_a_tried_row(self):
        self.first_version_then_send_back()
        text = self.brief.read_text(encoding="utf-8").replace(MEASURE_OLD, MEASURE_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 2, err + out)
        self.assertIn("EXP-01", err + out)
        given = dict(
            STDIN_BRIEF,
            tried=[self.row("EXP-01", f"LIM-01: {LIMIT_OLD}")],
        )
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)

    def test_a_repair_put_in_under_a_pair_needs_no_row(self):
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(
                'status = "draft"', 'status = "in-review"'
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** The reason is short.\n- **Status:** open\n"
            f"- **Replace:** {old}\n- **With:** {new}\n",
            encoding="utf-8",
        )
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)
        text = self.brief.read_text(encoding="utf-8").replace(old, new, 1)
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)

    def test_a_semicolon_inside_the_quoted_words_is_not_a_second_entry(self):
        self.first_version_then_send_back()
        quoted = LIMIT_NEW.rstrip(".") + "; the desk counts them."
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, quoted, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(
            STDIN_BRIEF,
            tried=[self.row("LIM-01", f"LIM-01: {quoted}")],
        )
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)

    def test_the_printed_shape_says_a_semicolon_parts_two_entries(self):
        from prayog.record import TRIED_SHAPE
        self.assertIn("semicolon", TRIED_SHAPE.lower())
        self.assertIn("two entries", TRIED_SHAPE.lower())

    def test_the_writers_say_against_holds_the_words(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("words it was held against", text)
