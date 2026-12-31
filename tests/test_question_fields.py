"""Step 1.15 round two Part 2: assumed answers, source pairing, Record, no answers key."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.paper import Unreadable  # noqa: E402

BRIEF_CODES = {
    "brief-owner-not-role": "BRF-M23",
    "brief-question-no-kind": "BRF-M24",
    "brief-question-bad-kind": "BRF-M25",
    "brief-question-no-weighing": "BRF-M26",
    "brief-answer-no-source": "BRF-M27",
    "brief-answer-no-decided-by": "BRF-M28",
    "brief-answer-no-status": "BRF-M29",
    "brief-money-answered-from-context": "BRF-M31",
    "brief-approved-assumed": "BRF-M32",
    "brief-record-bad-value": "BRF-M33",
    "brief-answer-bad-source": "BRF-M34",
    "brief-confirmed-from-recommendation": "BRF-M35",
    "brief-assumed-from-owner": "BRF-M36",
}
PRD_CODES = {
    "prd-owner-not-role": "PRD-M25",
    "prd-question-no-kind": "PRD-M26",
    "prd-question-bad-kind": "PRD-M27",
    "prd-question-no-weighing": "PRD-M28",
    "prd-answer-no-source": "PRD-M29",
    "prd-answer-no-decided-by": "PRD-M30",
    "prd-answer-no-status": "PRD-M31",
    "prd-answer-bad-status": "PRD-M32",
    "prd-money-answered-from-context": "PRD-M33",
    "prd-approved-assumed": "PRD-M34",
    "prd-record-bad-value": "PRD-M35",
    "prd-answer-bad-source": "PRD-M36",
    "prd-confirmed-from-recommendation": "PRD-M37",
    "prd-assumed-from-owner": "PRD-M38",
}


class FormatQuestions(unittest.TestCase):
    def test_brief_and_prd_require_the_question_fields_and_refuse_answers(self):
        for name in ("brief", "prd"):
            fmt = formats.load(name)
            questions = next(s for s in fmt["section"] if s["key"] == "questions")
            for field in ("Owner", "Kind", "Options", "Weighing", "Recommendation"):
                self.assertIn(field, questions["fields"], name)
            self.assertNotIn("answers", fmt)

    def test_an_answers_key_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "formats"
            broken.mkdir()
            for path in (ROOT / "formats").glob("*.toml"):
                text = path.read_text(encoding="utf-8")
                if path.name == "brief.toml":
                    text = text.replace(
                        'skill = "shape-item"',
                        'skill = "shape-item"\nanswers = "answer-questions"',
                        1,
                    )
                (broken / path.name).write_text(text, encoding="utf-8")
            original = formats.FORMATS
            formats.FORMATS = broken
            try:
                with self.assertRaises(Unreadable) as raised:
                    formats.load("brief")
                self.assertEqual(raised.exception.code, "bad-format")
            finally:
                formats.FORMATS = original


class PlantedQuestions(unittest.TestCase):
    def _codes(self, case: Path) -> set[str]:
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            return {f.code for f in checker.check(target)}

    def test_each_new_mechanical_case_gives_its_own_code(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from form_lines import broken
        for folder, mapping in (("brief", BRIEF_CODES), ("prd", PRD_CODES)):
            for name, code in mapping.items():
                with self.subTest(case=name):
                    self.assertIn(code, {f.code for f in checker.check(broken(code))})

    def test_judgement_question_cases_pass_the_command_clean(self):
        for name in (
            "tests/carried/brief/cases/brief-weighing-gains-only.toml",
            "tests/carried/brief/cases/brief-money-as-choice.toml",
            "tests/carried/prd/cases/prd-weighing-gains-only.toml",
            "tests/carried/prd/cases/prd-money-as-choice.toml",
            "tests/carried/review/cases/brief-assumed-clean.toml",
        ):
            with self.subTest(case=name):
                self.assertEqual(self._codes(ROOT / name), set())

    def test_a_brief_over_its_limit_only_because_of_questions_passes(self):
        self.assertEqual(
            self._codes(ROOT / "tests/carried/brief/cases/brief-questions-over-limit.toml"),
            set(),
        )

    def test_the_clean_prd_questions_use_a_role_and_the_new_fields(self):
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.assertIn("- **Owner:** sponsor", text)
        self.assertIn("- **Kind:**", text)
        self.assertIn("- **Weighing:**", text)
        self.assertNotIn("provisional", text)
        self.assertEqual(
            [f.line() for f in checker.check(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")],
            [],
        )

    def test_provisional_is_a_bad_status(self):
        fmt = formats.load("brief")
        status = next(a for a in fmt["attribute"] if a["id"] == "BRF-M30")
        self.assertEqual(status["pattern"], "^(assumed|confirmed|not-known|agreed-open|later)$")
        self.assertNotIn("provisional", status["pattern"])

    def test_not_on_record_is_a_bad_record(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from form_lines import broken
        text = broken("BRF-M33").read_text(encoding="utf-8")
        self.assertIn("Record:", text)
