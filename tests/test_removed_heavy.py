"""R3: a removed target or limit needs the owner's word."""
import io
import json
import os
import shutil
import subprocess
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
senior-product = ["meera", "agent"]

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

FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)

EXP_01 = (
    "### EXP-01 Members book a study room themselves\n"
    "- **Measure:** 70% of study room bookings are made by members without staff, read 8 weeks after launch.\n"
    "- **Hold:** must\n"
    "- **Sum:** Today 0 in 100 bookings are made without staff, because every booking goes through staff. The target is 70 in 100, read 8 weeks after launch, so about 168 of 240 bookings a month move to members. LIM-01 allows at most 19 cancellations a month. How many there are today is not known, and it is counted from the first day.\n"
    "- **Rests on:** intake\n"
    "- **Met while the goal fails when:** Staff enter the booking in the member's name, so the count of bookings made without staff rises while members still cannot book a room themselves. Guard: a booking counts only when the member made it.\n\n"
)

LIM_01 = (
    "### LIM-01 Cancellations\n"
    "- **Guardrail:** Member cancellations stay under 8 in 100 bookings.\n\n"
)

APP_01 = (
    "### APP-01 Worth\n"
    "- **Time:** 6 weeks\n"
    "- **Cost:** not given\n\n"
)

NOTE_COVER = {
    "case": "The item is gone.",
    "result": "The paper no longer holds it.",
    "against": "FND-01: The out of scope line is short.",
}

OWNER_COVER = {
    "case": "The item is gone.",
    "result": "The paper no longer holds it.",
    "against": "said: sponsor, 2026-12-29: The owner takes this item out.",
}


class RemovedHeavy(unittest.TestCase):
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
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "meera"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "t@example.test"],
            cwd=self.root, check=True, capture_output=True,
        )
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"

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

    def walk_to_pass(self):
        self.set_status("draft")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.write_review(FINDING, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.write_review(
            FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=2, verdict="pass",
        )
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)

    def remove_and_record(self, block, ident, cover, said=False):
        text = self.brief.read_text(encoding="utf-8").replace(block, "", 1)
        if said:
            text += "\nsaid: sponsor, 2026-12-29. The owner takes this item out.\n"
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [dict(cover, id=ident)]
        return self.record(self.brief, given)

    def test_a_removed_expectation_needs_the_owners_word(self):
        self.walk_to_pass()
        code, out, err = self.remove_and_record(EXP_01, "EXP-01", NOTE_COVER)
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("EXP-01", blob)
        self.assertIn("owner", blob.lower())

    def test_a_removed_limit_needs_the_owners_word(self):
        self.walk_to_pass()
        code, out, err = self.remove_and_record(LIM_01, "LIM-01", NOTE_COVER)
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("LIM-01", blob)

    def test_a_removed_appetite_item_needs_the_owners_word(self):
        self.walk_to_pass()
        code, out, err = self.remove_and_record(APP_01, "APP-01", NOTE_COVER)
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("APP-01", blob)

    def test_the_owners_word_covers_a_removed_expectation(self):
        self.walk_to_pass()
        code, out, err = self.remove_and_record(EXP_01, "EXP-01", OWNER_COVER, said=True)
        self.assertEqual(code, 0, err + out)
