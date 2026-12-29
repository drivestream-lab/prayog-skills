"""Step 1.15 round two Part 3: next waits, lists unconfirmed, and sees overturns."""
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

QUESTION = '''
### OPQ-01 Raise the appetite
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Raise the appetite to 8 weeks. (b) Keep 6 weeks and flex a must.
- **Weighing:**
  (a) Gives: the must expectations can be built. Costs: two more weeks. Example: launch in week 8.
  (b) Gives: the 6-week appetite holds. Costs: a must is flexed. Example: one must ships later.
- **Recommendation:** (a) The must expectations need more than 6 weeks.
'''

ASSUMED = QUESTION + '''- **Answer:** (a).
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
'''

HEAVY = '''
### OPQ-02 Who may see a booking
- **Owner:** sponsor
- **Kind:** personal-data
- **Options:** (a) Staff only. (b) Every member.
- **Weighing:**
  (a) Gives: privacy. Costs: staff look up the holder. Example: the list names no member.
  (b) Gives: members see holders. Costs: one person's data is shown. Example: a member sees a name.
- **Recommendation:** (a) Staff only.
- **Answer:** (a).
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
'''

APPROVER_Q = '''
### OPQ-03 Keep the first release small
- **Owner:** approver
- **Kind:** choice
- **Options:** (a) Central only. (b) All branches.
- **Weighing:**
  (a) Gives: a small first release. Costs: other branches wait. Example: only Central books.
  (b) Gives: every branch. Costs: more to run. Example: four branches book.
- **Recommendation:** (a) Central only.
- **Answer:** (a).
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
'''

BRIEF_HEAD = '''+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "{status}"
+++

## Problem

Members book through staff.

## Expectations

### EXP-01 Members book themselves
- **Measure:** 70% of bookings without staff.
- **Hold:** must

## Appetite

### APP-01 Six weeks
- **Time:** 6 weeks

## Limits

### LIM-01 Central only
- **Guardrail:** Central only.

## Out of scope

- Other branches, because they need a separate review.

## Open questions
'''

PASS_REVIEW = '''+++
paper = "review"
format = 1
of = "brief"
round = 1
verdict = "pass"
reviewer = "agent"
+++

## Findings

### FND-01 A note the writer left open
- **Attribute:** BRF-J06
- **Weight:** note
- **Quote:** "Other branches"
- **Why:** The writer disagreed.
- **Rule:** Say why each branch stays out.
- **Status:** open
'''

PRD_DRAFT = '''+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "draft"
brief = "brief.md"
author = "product"
+++

## Open questions
'''


class NextUnconfirmed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "context").mkdir()
        (self.root / "items" / "INIT-LIB-001").mkdir(parents=True)
        (self.root / "items" / "INIT-LIB-001" / "intake.md").write_text("Need rooms.\n", encoding="utf-8")
        (self.root / "runs").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write_brief(self, status: str, body: str):
        (self.root / "items" / "INIT-LIB-001" / "brief.md").write_text(
            BRIEF_HEAD.format(status=status) + body, encoding="utf-8"
        )

    def run_next(self, as_json=True):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            argv = ["next", "INIT-LIB-001"] + (["--json"] if as_json else [])
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def write_run(self, skill: str, paper: str, rejected: int, stamp: str):
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stamp}.{skill}.json").write_text(
            json.dumps({
                "at": f"2026-12-27T{stamp[:2]}:{stamp[2:4]}:{stamp[4:6]}Z",
                "skill": skill,
                "item": "INIT-LIB-001",
                "paper": paper,
                "recommendations_rejected": rejected,
            }) + "\n",
            encoding="utf-8",
        )

    def test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper(self):
        for status in ("draft", "in-review"):
            with self.subTest(status=status):
                self.write_brief(status, QUESTION)
                code, out, _ = self.run_next()
                self.assertEqual(code, 0)
                data = json.loads(out)
                self.assertTrue(data["waiting_for_answers"], data)
                self.assertEqual(data["skill"], "shape-item")
                self.assertNotEqual(data["skill"], "write-requirements")
        self.write_brief("approved", QUESTION)
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["stopped"], "unconfirmed")

    def test_unconfirmed_lists_each_paper_and_owner_role(self):
        self.write_brief("in-review", ASSUMED + APPROVER_Q)
        (self.root / "items" / "INIT-LIB-001" / "brief-review.md").write_text(PASS_REVIEW, encoding="utf-8")
        code, out, _ = self.run_next()
        data = json.loads(out)
        papers = {(row["paper"], row["role"]) for row in data["unconfirmed"]}
        self.assertIn(("brief", "sponsor"), papers)
        self.assertIn(("brief", "approver"), papers)

    def test_assumed_answers_do_not_hide_the_next_step(self):
        self.write_brief("draft", ASSUMED + HEAVY)
        code, data_out, _ = self.run_next()
        data = json.loads(data_out)
        self.assertEqual(data["skill"], "shape-item")
        self.assertFalse(data["waiting_for_answers"])
        code, text, _ = self.run_next(as_json=False)
        self.assertIn("shape-item", text)
        self.assertIn("ask first", text)
        self.assertIn("OPQ-01", text)
        self.assertIn("OPQ-02", text)
        self.assertLess(text.find("ask first"), text.find("shape-item"))
        heavy_at = text.find("OPQ-02 brief")
        light_at = text.find("OPQ-01 brief")
        self.assertNotEqual(heavy_at, -1)
        self.assertNotEqual(light_at, -1)
        self.assertLess(heavy_at, light_at)
        self.assertLess(text.find("shape-item"), heavy_at)

    def test_after_a_pass_the_writer_is_offered_once_then_the_prd(self):
        self.write_brief("in-review", ASSUMED)
        review = self.root / "items" / "INIT-LIB-001" / "brief-review.md"
        review.write_text(PASS_REVIEW, encoding="utf-8")
        self.write_run("review-paper", "brief", 0, "110000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["skill"], "shape-item")
        self.write_run("shape-item", "brief", 0, "120000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["skill"], "write-requirements")
        self.assertNotEqual(data["skill"], "shape-item")

    def test_when_only_confirming_is_left_next_waits_for_the_person(self):
        self.write_brief("in-review", ASSUMED)
        (self.root / "items" / "INIT-LIB-001" / "brief-review.md").write_text(PASS_REVIEW, encoding="utf-8")
        self.write_run("review-paper", "brief", 0, "110000")
        self.write_run("shape-item", "brief", 0, "120000")
        prd = PRD_DRAFT.replace('status = "draft"', 'status = "in-review"') + ASSUMED
        (self.root / "items" / "INIT-LIB-001" / "prd.md").write_text(prd, encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "prd-review.md").write_text(
            PASS_REVIEW.replace('of = "brief"', 'of = "prd"'), encoding="utf-8"
        )
        self.write_run("review-paper", "prd", 0, "125000")
        self.write_run("write-requirements", "prd", 0, "130000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertIsNone(data["skill"])
        self.assertEqual(data["confirm"]["skill"], "shape-item")
        self.assertEqual(data["confirm"]["paper"], "brief")
        code, text, _ = self.run_next(as_json=False)
        self.assertIn("person", text.lower())
        self.assertIn("OPQ-01", text)

    def test_an_approved_paper_with_an_assumed_answer_stops_the_item(self):
        self.write_brief("approved", ASSUMED)
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["stopped"], "unconfirmed")

    def test_confirming_with_nothing_replaced_does_not_redo_the_prd(self):
        confirmed = QUESTION + '''- **Answer:** (a).
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-27
- **Status:** confirmed
'''
        self.write_brief("approved", confirmed)
        (self.root / "items" / "INIT-LIB-001" / "brief-review.md").write_text(PASS_REVIEW, encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "prd.md").write_text(
            PRD_DRAFT.replace('status = "draft"', 'status = "in-review"') + confirmed,
            encoding="utf-8",
        )
        (self.root / "items" / "INIT-LIB-001" / "prd-review.md").write_text(
            PASS_REVIEW.replace('of = "brief"', 'of = "prd"'), encoding="utf-8"
        )
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("review-paper", "brief", 0, "105000")
        self.write_run("write-requirements", "prd", 0, "110000")
        self.write_run("review-paper", "prd", 0, "115000")
        self.write_run("write-requirements", "prd", 0, "120000")
        self.write_run("shape-item", "brief", 0, "140000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertNotEqual(data.get("skill"), "write-requirements")

    def test_a_replaced_answer_sends_the_brief_back_then_the_prd(self):
        replaced = QUESTION + '''- **Answer:** (b).
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-27
- **Status:** confirmed
'''
        self.write_brief("draft", replaced)
        (self.root / "items" / "INIT-LIB-001" / "brief-review.md").write_text(PASS_REVIEW, encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "prd.md").write_text(
            PRD_DRAFT.replace('status = "draft"', 'status = "in-review"') + ASSUMED,
            encoding="utf-8",
        )
        (self.root / "items" / "INIT-LIB-001" / "prd-review.md").write_text(
            PASS_REVIEW.replace('of = "brief"', 'of = "prd"'), encoding="utf-8"
        )
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("write-requirements", "prd", 0, "110000")
        self.write_run("shape-item", "brief", 1, "140000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["skill"], "shape-item")
        self.write_brief("in-review", replaced)
        self.write_run("shape-item", "brief", 1, "150000")
        (self.root / "items" / "INIT-LIB-001" / "brief-review.md").write_text(
            PASS_REVIEW.replace("round = 1", "round = 1"), encoding="utf-8"
        )
        self.write_run("review-paper", "brief", 0, "155000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["skill"], "shape-item")
        self.write_run("shape-item", "brief", 1, "160000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertEqual(data["skill"], "write-requirements")

    def test_an_earlier_rejected_recommendation_is_not_a_new_overturn(self):
        rejected = QUESTION + '''- **Answer:** (b).
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-27
- **Status:** confirmed
'''
        self.write_brief("approved", rejected)
        (self.root / "items" / "INIT-LIB-001" / "brief-review.md").write_text(PASS_REVIEW, encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "prd.md").write_text(
            PRD_DRAFT.replace('status = "draft"', 'status = "in-review"') + rejected,
            encoding="utf-8",
        )
        (self.root / "items" / "INIT-LIB-001" / "prd-review.md").write_text(
            PASS_REVIEW.replace('of = "brief"', 'of = "prd"'), encoding="utf-8"
        )
        self.write_run("shape-item", "brief", 1, "100000")
        self.write_run("review-paper", "brief", 0, "105000")
        self.write_run("write-requirements", "prd", 1, "110000")
        self.write_run("review-paper", "prd", 0, "115000")
        self.write_run("write-requirements", "prd", 1, "120000")
        self.write_run("shape-item", "brief", 1, "140000")
        code, out, _ = self.run_next()
        data = json.loads(out)
        self.assertNotEqual(data.get("skill"), "write-requirements")
