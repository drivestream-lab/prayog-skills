"""Step 1.15 third push Part 1: next after an overturn, order from run records, approved papers."""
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

CONFIRMED = QUESTION + '''- **Answer:** (a).
- **Source:** owner
- **Decided by:** sponsor, asha, 2026-12-27
- **Status:** confirmed
'''

REPLACED = QUESTION + '''- **Answer:** (b).
- **Source:** owner
- **Decided by:** sponsor, asha, 2026-12-27
- **Status:** confirmed
'''

BRIEF_HEAD = '''+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "{status}"
sponsor = "Head of library services"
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

PASS_BRIEF = '''+++
paper = "review"
format = 1
of = "brief"
round = 1
verdict = "pass"
reviewer = "agent"
+++

## Findings
'''

PASS_PRD = PASS_BRIEF.replace('of = "brief"', 'of = "prd"')

PRD = '''+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "{status}"
brief = "brief.md"
author = "product"
+++

## Open questions
'''


class NextAfterOverturn(unittest.TestCase):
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

    def item(self) -> Path:
        return self.root / "items" / "INIT-LIB-001"

    def write_brief(self, status: str, body: str):
        (self.item() / "brief.md").write_text(BRIEF_HEAD.format(status=status) + body, encoding="utf-8")

    def write_prd(self, status: str, body: str):
        (self.item() / "prd.md").write_text(PRD.format(status=status) + body, encoding="utf-8")

    def write_run(self, skill: str, paper: str, rejected: int, stamp: str):
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stamp}.{skill}.{paper}.json").write_text(
            json.dumps({
                "at": f"2026-12-27T{stamp[:2]}:{stamp[2:4]}:{stamp[4:6]}Z",
                "skill": skill,
                "item": "INIT-LIB-001",
                "paper": paper,
                "recommendations_rejected": rejected,
            }) + "\n",
            encoding="utf-8",
        )

    def run_next(self, root: Path | None = None):
        root = root or self.root
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["next", "INIT-LIB-001", "--json"])
        finally:
            os.chdir(cwd)
        return code, json.loads(out.getvalue()) if out.getvalue() else {}, err.getvalue()

    def test_mm01_the_whole_path_after_an_overturn(self):
        self.write_brief("in-review", CONFIRMED)
        (self.item() / "brief-review.md").write_text(PASS_BRIEF, encoding="utf-8")
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("review-paper", "brief", 0, "101000")
        self.write_run("shape-item", "brief", 0, "102000")
        self.write_brief("approved", CONFIRMED)
        self.write_prd("in-review", CONFIRMED)
        (self.item() / "prd-review.md").write_text(PASS_PRD, encoding="utf-8")
        self.write_run("write-requirements", "prd", 0, "103000")
        self.write_run("review-paper", "prd", 0, "104000")
        self.write_run("write-requirements", "prd", 0, "105000")
        self.write_prd("approved", CONFIRMED)

        self.write_brief("draft", REPLACED)
        self.write_run("shape-item", "brief", 1, "110000")
        code, data, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertEqual(data["skill"], "shape-item")

        self.write_brief("in-review", REPLACED)
        self.write_run("shape-item", "brief", 1, "111000")
        code, data, err = self.run_next()
        self.assertEqual(data["skill"], "review-paper", data)
        self.assertEqual(data["paper"], "review")

        (self.item() / "brief-review.md").write_text(PASS_BRIEF.replace("round = 1", "round = 2"), encoding="utf-8")
        self.write_run("review-paper", "brief", 0, "112000")
        code, data, err = self.run_next()
        self.assertEqual(data["skill"], "shape-item", data)

        self.write_run("shape-item", "brief", 1, "113000")
        self.write_brief("approved", REPLACED)
        code, data, err = self.run_next()
        self.assertEqual(data["skill"], "write-requirements", data)

        self.write_prd("in-review", REPLACED)
        self.write_run("write-requirements", "prd", 0, "114000")
        code, data, err = self.run_next()
        self.assertEqual(data["skill"], "review-paper", data)
        self.assertNotEqual(data["skill"], "write-requirements")

        (self.item() / "prd-review.md").write_text(PASS_PRD.replace("round = 1", "round = 2"), encoding="utf-8")
        self.write_run("review-paper", "prd", 0, "115000")
        code, data, err = self.run_next()
        self.assertEqual(data["skill"], "write-requirements", data)

        self.write_run("write-requirements", "prd", 0, "116000")
        self.write_prd("approved", REPLACED)
        code, data, err = self.run_next()
        self.assertIsNone(data["skill"], data)
        self.assertTrue(data["skill"] is None and (data.get("confirm") or data.get("paper") is None), data)

    def test_mm02_wrong_file_times_give_the_same_step(self):
        self.write_brief("in-review", CONFIRMED)
        review = self.item() / "brief-review.md"
        review.write_text(PASS_BRIEF, encoding="utf-8")
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("review-paper", "brief", 0, "110000")
        code, before, err = self.run_next()
        self.assertEqual(code, 0, err)
        os.utime(self.item() / "brief.md", (1, 1))
        os.utime(review, (9_999_999_999, 9_999_999_999))
        for path in (self.root / "runs").rglob("*.json"):
            os.utime(path, (2, 2))
        code, after, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertEqual(after["skill"], before["skill"])
        self.assertEqual(after["paper"], before["paper"])

    def test_mm02_a_fresh_clone_of_a_finished_item_gives_the_same_step(self):
        self.write_brief("approved", CONFIRMED)
        (self.item() / "brief-review.md").write_text(PASS_BRIEF, encoding="utf-8")
        self.write_prd("approved", CONFIRMED)
        (self.item() / "prd-review.md").write_text(PASS_PRD, encoding="utf-8")
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("review-paper", "brief", 0, "101000")
        self.write_run("shape-item", "brief", 0, "102000")
        self.write_run("write-requirements", "prd", 0, "103000")
        self.write_run("review-paper", "prd", 0, "104000")
        self.write_run("write-requirements", "prd", 0, "105000")
        code, before, err = self.run_next()
        self.assertEqual(code, 0, err)
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "clone"
            shutil.copytree(self.root, clone)
            for path in clone.rglob("*"):
                if path.is_file():
                    os.utime(path, (1, 1))
            code, after, err = self.run_next(clone)
            self.assertEqual(code, 0, err)
            self.assertEqual(after["skill"], before["skill"])
            self.assertEqual(after.get("confirm"), before.get("confirm"))
            self.assertEqual(after.get("stopped"), before.get("stopped"))

    def test_mm03_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer(self):
        self.write_brief("approved", REPLACED)
        (self.item() / "brief-review.md").write_text(PASS_BRIEF, encoding="utf-8")
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("review-paper", "brief", 0, "101000")
        self.write_run("shape-item", "brief", 1, "110000")
        code, data, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertEqual(data["skill"], "review-paper", data)

    def test_qq02_a_later_brief_overturn_puts_the_approved_prd_behind(self):
        self.write_brief("approved", CONFIRMED)
        (self.item() / "brief-review.md").write_text(PASS_BRIEF, encoding="utf-8")
        self.write_prd("approved", CONFIRMED)
        (self.item() / "prd-review.md").write_text(PASS_PRD, encoding="utf-8")
        self.write_run("shape-item", "brief", 0, "100000")
        self.write_run("review-paper", "brief", 0, "101000")
        self.write_run("shape-item", "brief", 0, "102000")
        self.write_run("write-requirements", "prd", 0, "103000")
        self.write_run("review-paper", "prd", 0, "104000")
        self.write_run("write-requirements", "prd", 0, "105000")

        self.write_prd("draft", REPLACED)
        self.write_run("write-requirements", "prd", 1, "110000")
        self.write_prd("in-review", REPLACED)
        self.write_run("write-requirements", "prd", 1, "111000")
        (self.item() / "prd-review.md").write_text(PASS_PRD.replace("round = 1", "round = 2"), encoding="utf-8")
        self.write_run("review-paper", "prd", 0, "112000")
        self.write_run("write-requirements", "prd", 1, "113000")
        self.write_prd("approved", REPLACED)

        self.write_brief("approved", REPLACED)
        self.write_run("shape-item", "brief", 1, "120000")
        code, data, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIsNotNone(data["skill"], data)
        self.assertNotEqual(data.get("paper"), None)

        (self.item() / "brief-review.md").write_text(PASS_BRIEF.replace("round = 1", "round = 2"), encoding="utf-8")
        self.write_run("review-paper", "brief", 0, "121000")
        self.write_run("shape-item", "brief", 1, "122000")
        self.write_brief("approved", REPLACED)
        code, data, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertEqual(data["skill"], "write-requirements", data)
        self.assertNotEqual(data["skill"], None)

    def test_pp01_approved_with_no_review_offers_the_reviewer(self):
        self.write_brief("approved", CONFIRMED)
        self.write_run("shape-item", "brief", 0, "100000")
        code, data, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertEqual(data["skill"], "review-paper", data)
        self.assertNotEqual(data["skill"], "write-requirements")
