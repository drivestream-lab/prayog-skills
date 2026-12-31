"""Step 1.15 round two Part 5: six writer cases."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402

CASES = (
    "answer-fact",
    "answer-choice",
    "answer-silent",
    "answer-money",
    "answer-conflict",
    "answer-already",
)
NEW_CASES = (
    "answer-money-nobody",
    "answer-conflict-question",
)


class WriterCases(unittest.TestCase):
    def test_the_six_writer_cases_exist(self):
        folder = ROOT / "tests/carried/answer/cases"
        found = sorted(p.stem for p in folder.glob("*.toml"))
        self.assertTrue(set(CASES) <= set(found) | {"answer-already"})
        for name in CASES:
            self.assertTrue((folder / f"{name}.toml").is_file(), name)

    def test_the_answering_skill_is_gone(self):
        self.assertFalse((ROOT / "skills" / "answer-questions").exists())

    def test_fact_and_choice_cases_start_from_an_intake(self):
        for name in ("answer-fact", "answer-choice", "answer-silent", "answer-money", "answer-conflict"):
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "w"
                plant.plant(ROOT / f"tests/carried/answer/cases/{name}.toml", out)
                self.assertTrue((out / "items" / "INIT-LIB-001" / "intake.md").is_file())
                self.assertFalse((out / "items" / "INIT-LIB-001" / "brief.md").is_file())

    def test_the_already_case_holds_a_confirmed_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "w"
            plant.plant(ROOT / "tests/carried/answer/cases/answer-already.toml", out)
            text = (out / "items" / "INIT-LIB-001" / "brief.md").read_text(encoding="utf-8")
            self.assertIn("**Status:** confirmed", text)
            self.assertIn("**Answer:**", text)
