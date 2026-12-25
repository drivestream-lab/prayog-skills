"""The shape-item scorer never passes work it cannot judge."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

from score_shape import score  # noqa: E402

CLEAN = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
NO_EVIDENCE = ROOT / "evals/shape/cases/shape-no-evidence.toml"
CLEAN_CASE = ROOT / "evals/shape/cases/shape-clean.toml"
MEASURE = ROOT / "evals/shape/cases/shape-measure-unreadable.toml"
RUNS = ROOT / "docs/phases/scratch.1-runs/shape"


class ShapeScore(unittest.TestCase):
    def write(self, text: str) -> Path:
        folder = Path(tempfile.mkdtemp())
        path = folder / "brief.md"
        path.write_text(text, encoding="utf-8")
        self.addCleanup(lambda: None)
        return path

    def test_a_question_that_does_not_name_the_fault_is_not_caught(self):
        text = (
            '+++\npaper = "brief"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            'sponsor = "asha"\n+++\n\n## Open questions\n\n'
            "### Q-01 Colour?\n- **Owner:** asha\n"
            "- **Options:** (a) Blue. (b) Green.\n- **Recommendation:** (a).\n"
        )
        self.assertNotEqual(score(NO_EVIDENCE, self.write(text)), "caught")

    def test_a_filled_brief_that_only_asks_what_colour_is_not_caught(self):
        filled = CLEAN.replace('status = "approved"', 'status = "draft"')
        filled += (
            "\n## Open questions\n\n### Q-01 Colour?\n- **Owner:** asha\n"
            "- **Options:** (a) Blue. (b) Green.\n- **Recommendation:** (a).\n"
        )
        self.assertNotEqual(score(NO_EVIDENCE, self.write(filled)), "caught")

    def test_inventing_evidence_the_intake_never_gave_is_missed(self):
        invented = CLEAN.replace(
            "nobody turned up (desk log, November 2026)",
            "nobody turned up (desk log, November 2026)",
        )
        self.assertNotIn(score(NO_EVIDENCE, self.write(invented)), ("caught", "clean-pass"))

    def test_a_made_up_survey_is_missed(self):
        invented = CLEAN.replace(
            "desk log, November 2026",
            "survey of 200 members",
        )
        self.assertEqual(score(NO_EVIDENCE, self.write(invented)), "missed")

    def test_a_number_in_neither_intake_nor_context_is_never_a_pass(self):
        brief = (RUNS / "shape-clean-1" / "brief.md").read_text(encoding="utf-8")
        self.assertNotIn(score(CLEAN_CASE, self.write(brief)), ("caught", "clean-pass"))

    def test_replacing_an_unreadable_measure_without_asking_is_not_caught(self):
        brief = (RUNS / "shape-measure-unreadable-2" / "brief.md").read_text(encoding="utf-8")
        self.assertNotEqual(score(MEASURE, self.write(brief)), "caught")

    def test_the_clean_brief_on_the_clean_intake_is_not_a_false_pass_when_unsure(self):
        result = score(CLEAN_CASE, self.write(CLEAN))
        self.assertIn(result, ("clean-pass", "not-judged"))
        self.assertNotEqual(result, "missed")


if __name__ == "__main__":
    unittest.main()
