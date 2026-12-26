"""Step 1.15 Part C: six answering cases exist before the skill."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import plant  # noqa: E402
from prayog.paper import read  # noqa: E402

CASES = (
    "answer-fact",
    "answer-choice",
    "answer-silent",
    "answer-money",
    "answer-conflict",
    "answer-already",
)


class AnsweringCases(unittest.TestCase):
    def test_the_six_answering_cases_exist(self):
        folder = ROOT / "evals/answer/cases"
        found = sorted(p.stem for p in folder.glob("*.toml"))
        self.assertEqual(found, sorted(CASES))

    def test_each_case_plants_a_draft_with_a_question(self):
        for name in CASES:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "w"
                plant.plant(ROOT / f"evals/answer/cases/{name}.toml", out)
                brief = out / "items" / "INIT-LIB-001" / "brief.md"
                self.assertTrue(brief.is_file())
                paper = read(brief)
                self.assertEqual(paper.header.get("status"), "draft")
                self.assertTrue(paper.sections["open questions"].items)
