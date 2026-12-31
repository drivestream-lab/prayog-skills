"""Answered questions stay answered: the planted cases and the chain runner."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import plant  # noqa: E402
from prayog.checker import check  # noqa: E402
from prayog.paper import read  # noqa: E402

PRD_CASE = ROOT / "tests/carried/prd/cases/prd-answered-question.toml"
SHAPE_CASE = ROOT / "evals/product/make-brief-faulty-mend.toml"


class AnsweredCases(unittest.TestCase):
    def test_prd_answered_question_passes_check_and_keeps_the_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(PRD_CASE, Path(tmp) / "w")
            self.assertEqual([f.line() for f in check(target)], [])
            paper = read(target)
            questions = paper.sections["open questions"].items
            self.assertTrue(questions[0].fields.get("Answer"))
            self.assertEqual(questions[0].fields.get("Source"), "owner")
            self.assertEqual(questions[0].fields.get("Status"), "confirmed")
            reqs = " ".join(item.title for item in paper.sections["requirements"].items)
            self.assertIn("missed", reqs.lower())

    def test_shape_answered_plants_a_draft_brief_with_an_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "w"
            plant.plant(SHAPE_CASE, out)
            brief = out / "items" / "INIT-LIB-001" / "brief.md"
            self.assertTrue(brief.is_file())
            paper = read(brief)
            self.assertEqual(paper.header.get("status"), "draft")
            answer = paper.sections["open questions"].items[0].fields.get("Answer", "")
            self.assertTrue(answer)
            self.assertEqual(paper.sections["open questions"].items[0].fields.get("Source"), "owner")
            self.assertEqual(paper.sections["open questions"].items[0].fields.get("Status"), "confirmed")
            self.assertTrue((out / "items" / "INIT-LIB-001" / "intake.md").is_file())


class ChainAnswers(unittest.TestCase):
    def test_the_runner_writes_no_answer(self):
        text = (ROOT / "evals/chain.py").read_text(encoding="utf-8")
        self.assertNotIn("def fill_answers", text)
        self.assertNotIn("- **Answer:**", text)

    def test_the_runner_does_not_remove_an_answer_already_on_the_paper(self):
        text = (ROOT / "evals/chain.py").read_text(encoding="utf-8")
        self.assertIn("answered question came back unanswered", text)


if __name__ == "__main__":
    unittest.main()
