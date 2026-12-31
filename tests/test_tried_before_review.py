"""N1: a changed limit, behaviour, requirement or rule is tried before the review."""
import hashlib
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
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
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

STDIN_PRD = {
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


SHAPE = "each row is id, case, result, against; against holds each id and the words it was held against; a semicolon parts two entries"


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class TriedBeforeReview(unittest.TestCase):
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
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        self.item = item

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

    def latest_run(self):
        files = sorted((self.root / "runs").rglob("*.json"), key=lambda p: p.name)
        return json.loads(files[-1].read_text(encoding="utf-8"))

    def review_brief(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")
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

    def change_limit(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 6 in 100 bookings.",
        )
        self.brief.write_text(text, encoding="utf-8")

    def good_row(self, ident="LIM-01"):
        return {
            "id": ident,
            "case": "A member cancels after the room is already empty.",
            "result": "The cancellation still counts toward LIM-01.",
            "against": "EXP-01: 70% of study room bookings are made by members without staff",
        }







    def test_checklist_prints_the_tried_shape(self):
        code, out, err = self.run_cmd(["checklist", "brief"])
        self.assertEqual(code, 0, err)
        self.assertIn(SHAPE, out)
        code, out, err = self.run_cmd(["checklist", "prd", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["tried"]["shape"], SHAPE)

    def test_both_writers_try_a_new_rule_on_two_cases(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("try it on one ordinary case and one where something changes", text)
                self.assertIn("a clash goes back to that person", text)

    def test_a_rule_that_undoes_a_confirmed_answer_is_a_judgement_case(self):
        path = ROOT / "evals/product/check-brief-contradiction.toml"
        self.assertTrue(path.is_file())
        case = plant.load(path)
        self.assertEqual(case["id"], "check-brief-contradiction")
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(path, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])
            planted = target.read_text(encoding="utf-8")
        self.assertIn("confirmed", planted.lower())

    def test_a_provisional_status_still_reports_brf_m30(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        text += (
            "\n## Open questions\n\n### OPQ-01 Raise the appetite\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Options:** (a) Raise the appetite to 8 weeks. (b) Keep 6 weeks and flex a must.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the must expectations can be built. Costs: two more weeks. Example: launch in week 8.\n"
            "  (b) Gives: the 6-week appetite holds. Costs: a must is flexed. Example: one must ships later.\n"
            "- **Recommendation:** (a) The must expectations need more than 6 weeks.\n"
            "- **Reason:** no basis found\n"
            "- **Answer:** (a).\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-26\n"
            "- **Status:** provisional\n"
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertIn("BRF-M30", {f.code for f in checker.check(self.brief)})

    def test_the_old_bad_status_case_is_gone(self):
        self.assertFalse((ROOT / "evals/brief/cases/brief-answer-bad-status.toml").exists())




