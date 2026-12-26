"""Answered questions stay answered: the planted cases and the chain runner."""
import datetime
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

PRD_CASE = ROOT / "evals/prd/cases/prd-answered-question.toml"
SHAPE_CASE = ROOT / "evals/shape/cases/shape-answered.toml"


class AnsweredCases(unittest.TestCase):
    def test_prd_answered_question_passes_check_and_keeps_the_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(PRD_CASE, Path(tmp) / "w")
            self.assertEqual([f.line() for f in check(target)], [])
            paper = read(target)
            questions = paper.sections["open questions"].items
            self.assertTrue(questions[0].fields.get("Answer"))
            self.assertIn("Answered by", questions[0].fields["Answer"])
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
            self.assertIn("Answered by", answer)
            self.assertTrue((out / "items" / "INIT-LIB-001" / "intake.md").is_file())


class ChainAnswers(unittest.TestCase):
    def test_the_runner_writes_who_answered_and_the_date(self):
        from chain import fill_answers

        folder = Path(tempfile.mkdtemp())
        paper = folder / "prd.md"
        paper.write_text(
            "## Open questions\n\n"
            "### OPQ-01 When to confirm arrival\n"
            "- **Owner:** Head of library services\n"
            "- **Options:** (a) 10 minutes (b) 15 minutes\n"
            "- **Recommendation:** (b) 15 minutes after the booking starts.\n",
            encoding="utf-8",
        )
        given = fill_answers(paper)
        text = paper.read_text(encoding="utf-8")
        today = datetime.date.today().isoformat()
        self.assertTrue(given)
        self.assertIn(
            f"- **Answer:** (b). Answered by Head of library services on {today}.",
            text,
        )

    def test_the_runner_does_not_remove_an_answer_already_on_the_paper(self):
        from chain import fill_answers

        folder = Path(tempfile.mkdtemp())
        paper = folder / "prd.md"
        kept = "- **Answer:** (b). Answered by the Head of library services on 2026-12-25."
        paper.write_text(
            "## Open questions\n\n"
            "### OPQ-01 When to confirm arrival\n"
            "- **Owner:** Head of library services\n"
            "- **Options:** (a) 10 minutes (b) 15 minutes\n"
            "- **Recommendation:** (b) 15 minutes after the booking starts.\n"
            f"{kept}\n",
            encoding="utf-8",
        )
        fill_answers(paper)
        self.assertIn(kept, paper.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
