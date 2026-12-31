"""N5: the brief holds only what the sponsor judges by."""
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

LATER = """
## Open questions

### OPQ-03 How staff find a booking
- **Owner:** product
- **Kind:** choice
- **Status:** later
"""

ASKED = """
## Open questions

### OPQ-03 How staff find a booking
- **Owner:** product
- **Kind:** choice
- **Options:** (a) By member name. (b) By room and time.
- **Weighing:**
  (a) Gives: staff type a name. Costs: two members can share a name. Example: staff search Asha.
  (b) Gives: the slot names the booking. Costs: staff need the room. Example: staff open Room 2 at 10:00.
- **Recommendation:** (b) The room and time are already on the desk list.
- **Reason:** no basis found
- **Status:** assumed
- **Answer:** By room and time.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-28
"""


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class BriefHoldsSponsor(unittest.TestCase):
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
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        self.prd = item / "prd.md"
        (item / "brief-review.md").write_text(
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

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def test_a_behaviour_whose_source_is_the_writing_role_is_reported(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        ).replace(
            "- **Source:** intake\n",
            "- **Source:** said: product, 2026-12-29\n",
            1,
        )
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(self.brief)}
        self.assertIn("BRF-M55", codes)

    def test_a_question_the_writing_role_owns_must_be_later(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        ) + ASKED
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(self.brief)}
        self.assertIn("BRF-M55", codes)

    def test_a_later_choice_with_title_owner_kind_and_status_passes(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        ) + LATER
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])

    def test_later_on_a_target_is_reported(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        ) + LATER.replace("**Kind:** choice", "**Kind:** target")
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(self.brief)}
        self.assertIn("BRF-M56", codes)

    def test_the_prd_reports_a_later_item_that_carries_does_not_name(self):
        brief = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        self.brief.write_text(brief + LATER, encoding="utf-8")
        codes = {f.code for f in checker.check(self.prd)}
        self.assertIn("PRD-M51", codes)

    def test_the_prd_passes_when_carries_names_the_later_item(self):
        brief = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        self.brief.write_text(brief + LATER, encoding="utf-8")
        text = self.prd.read_text(encoding="utf-8")
        text = text.replace(
            "- **Source:** brief\n",
            "- **Source:** brief\n- **Carries:** OPQ-03\n",
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(self.prd)}
        self.assertNotIn("PRD-M51", codes)

    def test_next_lists_later_items_for_the_requirements_writer(self):
        text = self.brief.read_text(encoding="utf-8") + LATER
        self.brief.write_text(text, encoding="utf-8")
        self.prd.unlink()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("OPQ-03", out)
        self.assertIn("later", out.lower())
        code, blob, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(blob)
        rows = data.get("later") or []
        self.assertTrue(rows)
        self.assertEqual(rows[0].get("id"), "OPQ-03")

    def test_a_behaviour_bad_id_is_still_reported(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        text = text.replace('status = "approved"', 'status = "in-review"')
        text = text.replace(
            "### BHV-01 The member is told when staff move a booking",
            "### BHV-1 The member is told when staff move a booking",
        )
        path = self.root / "items" / "INIT-LIB-001" / "brief.md"
        path.write_text(text, encoding="utf-8")
        codes = {f.code for f in checker.check(path)}
        self.assertEqual(codes, {"BRF-M43"})

    def test_the_new_judgement_case_asks_the_sponsor_what_only_the_prd_needs(self):
        path = ROOT / "tests/carried/brief/cases/brief-asks-prd-only.toml"
        self.assertTrue(path.is_file())
        case = plant.load(path)
        self.assertEqual(case["attribute"], "BRF-J21")
        self.assertIn("requirements", (case.get("fault") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(path, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_old_script_case_is_gone(self):
        self.assertFalse((ROOT / "evals/brief/cases/brief-behaviour-bad-id.toml").is_file())

    def test_shape_item_asks_only_what_the_sponsor_judges_by(self):
        text = skill("shape-item").lower()
        self.assertIn("only if its answer could change an expectation, a limit, or whether to do the work", text)
        self.assertIn("later", text)
        self.assertIn("never only in a later item", text)

    def test_review_raises_nothing_on_later_unless_it_changes_what_the_sponsor_judges_by(self):
        text = skill("review-paper").lower()
        self.assertIn("later", text)
        self.assertIn("raise nothing", text)
        self.assertIn("sponsor judges by", text)
