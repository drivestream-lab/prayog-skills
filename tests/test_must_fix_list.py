"""HH-01 to HH-04: the must-fix list, an optional Rule field, suggested rules after a pass, and no library card."""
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
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402

CLEAN_PRD = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
REVIEW_PRD = ROOT / "evals/review/base/items/INIT-LIB-001/prd.md"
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


class FormatRules(unittest.TestCase):
    def test_the_review_format_allows_an_optional_rule_field(self):
        fmt = formats.load("review")
        findings = next(s for s in fmt["section"] if s["key"] == "findings")
        self.assertIn("Rule", findings["fields"])
        required = []
        for attr in fmt["attribute"]:
            if attr.get("rule") == "item-field" and attr.get("section") == "findings":
                required.extend(attr.get("fields") or [])
        self.assertNotIn("Rule", required)


class PlantedCases(unittest.TestCase):
    def test_a_review_without_rule_passes_check(self):
        case = ROOT / "tests/carried/review/cases/review-clean.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            self.assertNotIn("**Rule:**", target.read_text(encoding="utf-8"))
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_a_review_with_rule_passes_check(self):
        case = ROOT / "tests/carried/review/cases/review-note-with-rule.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            self.assertIn("**Rule:** A released booking no longer counts toward the limit.", target.read_text(encoding="utf-8"))
            self.assertEqual([f.line() for f in checker.check(target)], [])


class SkillGuidance(unittest.TestCase):
    def test_review_paper_weighs_must_fix_on_the_ask_list_and_other_faults(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("must fix only when", text)
        self.assertIn("the only repair is to put a question", text)
        self.assertIn("standing choice", text)
        self.assertIn("money", text)
        self.assertIn("one person's data", text)
        self.assertIn("does not stop a pass", text)
        self.assertIn("contradiction", text)
        self.assertIn("missed target", text)
        self.assertIn("unconfirmed", text)
        self.assertIn("missing step", text)
        self.assertIn("cannot be tested", text)
        self.assertIn("solution", text)
        self.assertIn("otherwise", text)
        self.assertIn("every other undecided point is a note", text)
        self.assertIn("from round 2", text)
        self.assertIn("unchanged text", text)
        self.assertNotIn("two different things", text)
        self.assertNotIn("a user would notice", text)

    def test_review_paper_puts_a_suggested_rule_on_a_note(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("rule", text)
        self.assertIn("one sentence", text)
        self.assertIn("simplest", text)
        self.assertIn("until the pass", text)

    def test_write_requirements_adds_suggested_rules_after_a_pass(self):
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("suggested rule", text)
        self.assertIn("source", text)
        self.assertIn("proposed", text)
        self.assertIn("accepted", text)
        self.assertIn("disagree", text)
        self.assertIn("open", text)
        self.assertIn("delete none", text)
        self.assertIn("no rule of its own", text)
        self.assertIn("approved", text)
        self.assertNotIn("change only the status to approved", text)


class SamplePapers(unittest.TestCase):
    def test_the_clean_prd_and_its_cases_do_not_name_a_library_card(self):
        for path in (CLEAN_PRD, REVIEW_PRD):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path)):
                self.assertNotIn("library card", text.lower())
                self.assertEqual([f.line() for f in checker.check(path)], [])
        for name in (
            "prd-answered-question",
            "prd-silent-decision",
            "prd-requirements-no-item",
        ):
            case = ROOT / (
                f"evals/prd/cases/{name}.toml"
                if (ROOT / f"evals/prd/cases/{name}.toml").is_file()
                else f"tests/carried/prd/cases/{name}.toml"
            )
            with self.subTest(case=name):
                self.assertNotIn("library card", case.read_text(encoding="utf-8").lower())
            with tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(case, Path(tmp) / "w")
                self.assertNotIn("library card", target.read_text(encoding="utf-8").lower())

    def test_the_clean_prd_does_not_add_a_rule_about_two_rooms_for_the_same_hour(self):
        text = CLEAN_PRD.read_text(encoding="utf-8").lower()
        self.assertNotIn("two rooms", text)
        self.assertNotIn("same hour", text)


class NextAfterPass(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "context").mkdir()
        shutil.copy(ROOT / "evals/prd/base/context/programme.md", self.root / "context/programme.md")
        self.item = self.root / "items" / "INIT-LIB-001"
        self.item.mkdir(parents=True)
        shutil.copy(CLEAN_PRD, self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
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

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, arg):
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

    def test_a_pass_with_open_notes_still_offers_the_writer(self):
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A small undecided point\n- **Attribute:** PRD-J13\n"
            "- **Weight:** note\n- **Quote:** \"A member holds at most 2 upcoming bookings.\"\n"
            "- **Why:** The paper does not say whether a released booking still counts.\n"
            "- **Rule:** A released booking no longer counts toward the limit.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "110000.review-paper.prd.json").write_text(
            '{"at": "2026-12-27T11:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "prd",'
            ' "listed": [{"id": "FND-01", "weight": "note",'
            ' "why": "The paper does not say whether a released booking still counts."}]}\n',
            encoding="utf-8",
        )
        code, out, _ = self.run_next("INIT-LIB-001")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIsNone(data["skill"])
        listed = [row.get("id") for row in data.get("listed") or []]
        self.assertIn("FND-01", listed)

    def test_an_approved_prd_is_done(self):
        text = (self.item / "prd.md").read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "approved"'
        )
        (self.item / "prd.md").write_text(text, encoding="utf-8")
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
        self.assertIsNone(data["skill"])


if __name__ == "__main__":
    unittest.main()
