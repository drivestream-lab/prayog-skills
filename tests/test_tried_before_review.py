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

import plant  # noqa: E402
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

    def test_record_keeps_a_checksum_for_each_limit_and_behaviour(self):
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        data = self.latest_run()
        held = data.get("item_sha") or {}
        self.assertIn("LIM-01", held)
        self.assertIn("BHV-01", held)
        self.assertEqual(len(held["LIM-01"]), 64)

    def test_a_first_version_needs_no_tried_row(self):
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)

    def test_an_unchanged_item_needs_no_row_after_a_review(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.review_brief()
        time.sleep(1.1)
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)

    def test_a_changed_limit_after_a_review_needs_a_tried_row(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.review_brief()
        time.sleep(1.1)
        self.change_limit()
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 2, err + out)
        self.assertIn("LIM-01", err + out)
        self.assertIn("tried", (err + out).lower())

    def test_every_tried_fault_is_named_at_once(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.review_brief()
        time.sleep(1.1)
        self.change_limit()
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace(
            "### BHV-01 The member is told when staff move a booking\n"
            "- **Says:** When staff move a booking, the member is told.\n",
            "### BHV-01 The member is told when staff move a booking\n"
            "- **Says:** When staff move a booking, the member is told the new room.\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [
            {"id": "LIM-01", "case": "", "result": "It holds.", "against": "OPQ-99: nowhere"},
        ]
        code, out, err = self.record(self.brief, given)
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("LIM-01", blob)
        self.assertIn("BHV-01", blob)
        self.assertIn("case", blob.lower())
        self.assertIn("OPQ-99", blob)

    def test_a_complete_tried_row_is_kept(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.review_brief()
        time.sleep(1.1)
        self.change_limit()
        given = dict(STDIN_BRIEF)
        given["tried"] = [self.good_row()]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.latest_run()["tried"][0]["id"], "LIM-01")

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
        path = ROOT / "evals/brief/cases/brief-rule-undoes-answer.toml"
        self.assertTrue(path.is_file())
        case = plant.load(path)
        self.assertEqual(case["id"], "brief-rule-undoes-answer")
        self.assertEqual(case["attribute"], "BRF-J16")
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

    def test_words_put_in_as_an_exact_repair_need_no_tried_row(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        old = "Member cancellations stay under 8 in 100 bookings."
        new = "Member cancellations stay under 8 in 100 bookings, counted from the booking records."
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 The count is missing\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Cancellations\"\n"
            "- **Why:** OPQ-01 already settles the count.\n"
            "- **Status:** open\n"
            f"- **Replace:** {old}\n"
            f"- **With:** {new}\n",
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.brief.write_text(text.replace(old, new), encoding="utf-8")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)

    def test_a_changed_requirement_after_a_review_needs_a_tried_row(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        prd = self.item / "prd.md"
        self.assertEqual(self.record(prd, STDIN_PRD)[0], 0)
        time.sleep(1.1)
        review = self.item / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\n'
            'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 A party is missing\n- **Attribute:** PRD-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        self.assertEqual(self.record(review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        text = prd.read_text(encoding="utf-8").replace(
            "A member holds at most 2 upcoming bookings (FCT-02).",
            "A member holds at most 3 upcoming bookings (FCT-02).",
        )
        prd.write_text(text, encoding="utf-8")
        code, out, err = self.record(prd, STDIN_PRD)
        self.assertEqual(code, 2, err + out)
        self.assertIn("RUL-03", err + out)


class ItemChecksum(unittest.TestCase):
    def test_the_checksum_is_sha256_of_the_item_words(self):
        from prayog.record import item_checksums
        from prayog.paper import read
        paper = read(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md")
        held = item_checksums(paper)
        self.assertIn("LIM-01", held)
        blob = "LIM-01 Cancellations\nGuardrail: Member cancellations stay under 8 in 100 bookings."
        self.assertEqual(held["LIM-01"], hashlib.sha256(blob.encode()).hexdigest())
