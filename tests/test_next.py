"""next names one step from the formats, the papers and the programme file."""
import io
import json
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

ONE_PERSON = '''
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha"]
reviewer = ["asha"]
approver = ["asha"]

[limits]
review_rounds = 2
'''


class NextStates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "context").mkdir()
        shutil.copy(ROOT / "evals/prd/base/context/programme.md", self.root / "context/programme.md")
        self.item = self.root / "items" / "INIT-LIB-001"
        self.item.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, arg, programme=None):
        if programme:
            (self.root / "prayog.toml").write_text(programme, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            import os
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["next", arg, "--json"])
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def copy_brief(self, status="approved"):
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text()
        text = text.replace('status = "approved"', f'status = "{status}"')
        (self.item / "brief.md").write_text(text, encoding="utf-8")
        if status == "approved":
            self.pass_brief()

    def pass_brief(self):
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "100000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T10:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief"}\n',
            encoding="utf-8",
        )

    def copy_prd(self, status="in-review"):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
        self.pass_brief()
        text = (self.item / "prd.md").read_text().replace('status = "in-review"', f'status = "{status}"')
        (self.item / "prd.md").write_text(text, encoding="utf-8")

    def test_intake_without_a_brief_offers_the_first_writer(self):
        (self.item / "intake.md").write_text("Members want to book rooms.\n", encoding="utf-8")
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "shape-item")
        self.assertTrue(data["output"].endswith("brief.md"))

    def test_a_paper_in_review_offers_its_review(self):
        self.copy_brief("in-review")
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "review-paper")
        self.assertEqual(data["role"], "reviewer")

    def test_approved_brief_and_no_prd_offers_the_prd_writer(self):
        self.copy_brief("approved")
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIn("brief.md", " ".join(data["inputs"]))
        self.assertTrue(data["output"].endswith("prd.md"))

    def test_a_draft_waiting_for_answers(self):
        self.copy_brief("approved")
        (self.item / "prd.md").write_text(
            '+++\npaper = "prd"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            'brief = "brief.md"\nauthor = "Product manager"\n+++\n\n'
            "## Open questions\n\n### OPQ-01 Limit?\n- **Owner:** Head\n"
            "- **Options:** (a) Two. (b) Three.\n- **Recommendation:** (a).\n",
            encoding="utf-8",
        )
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertTrue(data["waiting_for_answers"])

    def test_fixed_findings_offer_the_review_again(self):
        self.copy_prd("in-review")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** fixed\n",
            encoding="utf-8",
        )
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "review-paper")

    def test_findings_offer_the_writer_again(self):
        self.copy_prd("in-review")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "write-requirements")
        joined = " ".join(data["inputs"])
        self.assertIn("prd.md", joined)
        self.assertIn("prd-review.md", joined)

    def test_a_pass_review_offers_the_writer_to_propose_approved(self):
        self.copy_prd("in-review")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "110000.review-paper.prd.json").write_text(
            '{"at": "2026-12-27T11:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "prd"}\n',
            encoding="utf-8",
        )
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIn("prd.md", " ".join(data["inputs"]))

    def test_two_rounds_used_stops_the_item(self):
        self.copy_prd("in-review")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIsNone(data["skill"])
        self.assertEqual(data["stopped"], "review_rounds")

    def test_a_standing_paper_in_review_is_asked_by_path(self):
        path = self.root / "context" / "programme.md"
        text = path.read_text().replace('status = "approved"', 'status = "in-review"')
        path.write_text(text, encoding="utf-8")
        code, out, _ = self.run_next("context/programme.md")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["skill"], "review-paper")

    def test_a_standing_paper_that_passed_review_is_not_offered_again(self):
        path = self.root / "context" / "programme.md"
        text = path.read_text().replace('status = "approved"', 'status = "in-review"')
        path.write_text(text, encoding="utf-8")
        (self.root / "context" / "programme-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "programme"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        code, out, _ = self.run_next("context/programme.md")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIsNone(data["skill"])

    def test_an_unknown_item_is_refused(self):
        code, out, err = self.run_next("INIT-NO-SUCH")
        self.assertEqual(code, 2)
        self.assertIn("no-file", err + out)

    def test_waiting_text_names_the_question_and_its_owner(self):
        self.copy_brief("approved")
        (self.item / "prd.md").write_text(
            '+++\npaper = "prd"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            'brief = "brief.md"\nauthor = "Product manager"\n+++\n\n'
            "## Open questions\n\n### OPQ-01 Limit?\n- **Owner:** Head\n"
            "- **Options:** (a) Two. (b) Three.\n- **Recommendation:** (a).\n",
            encoding="utf-8",
        )
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            import os
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["next", "INIT-LIB-001"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn("OPQ-01", text)
        self.assertIn("Head", text)

    def test_stopped_text_names_the_override(self):
        self.copy_prd("in-review")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        out = io.StringIO()
        cwd = Path.cwd()
        try:
            import os
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["next", "INIT-LIB-001"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        self.assertIn("review_rounds", out.getvalue())
        self.assertIn(".prayog/bin/prayog record", out.getvalue())
        self.assertIn("--override", out.getvalue())
        self.assertIn("prd-review.md", out.getvalue())

    def test_stopped_text_at_the_reviewer_step_names_the_review_path(self):
        self.copy_prd("in-review")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** fixed\n",
            encoding="utf-8",
        )
        out = io.StringIO()
        cwd = Path.cwd()
        try:
            import os
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["next", "INIT-LIB-001"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        self.assertIn("review_rounds", out.getvalue())
        self.assertIn(".prayog/bin/prayog record", out.getvalue())
        self.assertIn("--override", out.getvalue())
        self.assertIn("prd-review.md", out.getvalue())

    def test_the_json_answer_holds_the_section_7_keys(self):
        (self.item / "intake.md").write_text("Members want to book rooms.\n", encoding="utf-8")
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        for key in (
            "skill", "role", "paper", "inputs", "output",
            "capabilities", "waiting_for_answers", "stopped",
        ):
            self.assertIn(key, data)
        self.assertEqual(data["capabilities"], [])
        self.assertFalse(data["waiting_for_answers"])
        self.assertIsNone(data["stopped"])
        self.assertTrue(data["output"].endswith("brief.md"))

    def test_one_person_as_writer_and_approver_is_refused(self):
        (self.item / "intake.md").write_text("Need rooms.\n", encoding="utf-8")
        code, out, err = self.run_next("INIT-LIB-001", programme=ONE_PERSON)
        self.assertEqual(code, 2)
        self.assertIn("bad-programme-file", err + out)


if __name__ == "__main__":
    unittest.main()
