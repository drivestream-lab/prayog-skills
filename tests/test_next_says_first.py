"""N6: next says what to do first and what holds approval."""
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

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]
senior-product = ["agent"]

[limits]
review_rounds = 2
"""

OPEN_Q = """
## Open questions

### OPQ-01 Raise the appetite
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Raise the appetite to 8 weeks. (b) Keep 6 weeks and flex a must.
- **Weighing:**
  (a) Gives: the must expectations can be built. Costs: two more weeks. Example: launch in week 8.
  (b) Gives: the 6-week appetite holds. Costs: a must is flexed. Example: one must ships later.
- **Recommendation:** (a) The must expectations need more than 6 weeks.
- **Reason:** no basis found
"""

ASSUMED = OPEN_Q + """- **Answer:** Raise the appetite to 8 weeks.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""


class NextSaysFirst(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.item = item
        self.brief = item / "brief.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, as_json=False):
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

    def write_brief(self, status, body=""):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        text = text.replace('status = "approved"', f'status = "{status}"')
        self.brief.write_text(text + body, encoding="utf-8")

    def test_ask_first_comes_before_the_step(self):
        self.write_brief("draft", OPEN_Q)
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("ask first", text)
        self.assertLess(text.index("ask first"), text.index("shape-item"))
        self.assertIn("OPQ-01", text)
        self.assertIn("sponsor", text)
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        rows = data.get("ask_first") or []
        self.assertTrue(rows)
        self.assertEqual(rows[0].get("id"), "OPQ-01")
        self.assertEqual(rows[0].get("owner"), "sponsor")

    def test_holds_approval_is_listed_from_the_first_version(self):
        self.write_brief("draft", ASSUMED)
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("holds approval", text)
        self.assertIn("OPQ-01", text)
        self.assertIn("assumed", text.lower())
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        rows = data.get("holds_approval") or []
        self.assertTrue(rows)
        self.assertEqual(rows[0].get("id"), "OPQ-01")
        self.assertTrue(rows[0].get("reason"))

    def test_the_approving_role_is_printed(self):
        self.write_brief("in-review")
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("approver", text.lower())
        self.assertIn("ravi", text)
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        self.assertEqual(data.get("approving_role"), "approver")

    def test_an_open_finding_prints_weight_and_the_first_why_words(self):
        self.write_brief("in-review")
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 The measure has no target\n- **Attribute:** BRF-J01\n"
            "- **Weight:** must fix\n- **Quote:** \"70%\"\n"
            "- **Why:** The measure names no target and no date.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "100000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T10:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief", "round": 1}\n',
            encoding="utf-8",
        )
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("FND-01", text)
        self.assertIn("must fix", text)
        self.assertIn("The measure names no target", text)
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        rows = data.get("open_finding_rows") or data.get("open_findings") or []
        self.assertTrue(rows)
        row = rows[0] if isinstance(rows[0], dict) else {"id": rows[0]}
        self.assertEqual(row.get("id") or rows[0], "FND-01")
        if isinstance(rows[0], dict):
            self.assertEqual(rows[0].get("weight"), "must fix")
            self.assertIn("The measure names no target", rows[0].get("why") or "")

    def test_agent_only_role_is_printed_only_when_that_role_is_next(self):
        self.write_brief("in-review")
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertNotIn("held only by an agent", text)
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 The measure has no target\n- **Attribute:** BRF-J01\n"
            "- **Weight:** must fix\n- **Quote:** \"70%\"\n"
            "- **Why:** The measure names no target and no date.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "100000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T10:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief", "round": 1}\n',
            encoding="utf-8",
        )
        (folder / "110000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T11:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief", "round": 2}\n',
            encoding="utf-8",
        )
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("held only by an agent", text)
        self.assertIn("senior-product", text)
        lowered = text.lower()
        self.assertTrue("person" in lowered or "settle" in lowered)

    def test_the_table_run_line_says_it_holds_the_journey_table(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "100000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T10:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief", "round": 1}\n',
            encoding="utf-8",
        )
        (folder / "110000.write-requirements.prd.json").write_text(
            json.dumps({
                "at": "2026-12-27T11:00:00Z",
                "skill": "write-requirements",
                "item": "INIT-LIB-001",
                "paper": "prd",
                "journey": {"member": {"first": "REQ-01"}},
                "first alone": "nothing",
            }) + "\n",
            encoding="utf-8",
        )
        text = (self.item / "prd.md").read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "in-review"'
        )
        (self.item / "prd.md").write_text(text, encoding="utf-8")
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("journey table", out.lower())
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        self.assertTrue(data.get("table_run"))
