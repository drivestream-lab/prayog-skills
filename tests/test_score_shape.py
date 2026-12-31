"""The shape-item scorer never passes work it cannot judge."""
import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import plant  # noqa: E402
from score_shape import main as score_main  # noqa: E402
from score_shape import score  # noqa: E402

CLEAN = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
NO_EVIDENCE = ROOT / "tests/carried/shape/cases/shape-no-evidence.toml"
CLEAN_CASE = ROOT / "evals/product/make-brief-sound.toml"
MEASURE = ROOT / "tests/carried/shape/cases/shape-measure-unreadable.toml"
RUNS = ROOT / "tests/fixtures/briefs"
INTAKE = ROOT / "evals/shape/base/items/INIT-LIB-001/intake.md"
SOLUTION = ROOT / "evals/product/make-brief-solution-first.toml"
ALLOWS_8 = ROOT / "tests/fixtures/briefs/cancellation-allows-8.md"
BOTH_8 = ROOT / "tests/fixtures/briefs/cancellation-says-under-8-and-allows-8.md"
UNDER_8 = ROOT / "tests/fixtures/briefs/cancellation-stays-under-8.md"


class ShapeScore(unittest.TestCase):
    def plant_brief(self, case: Path, text: str) -> Path:
        folder = Path(tempfile.mkdtemp())
        plant.plant(case, folder)
        path = next(folder.rglob("brief.md"), None)
        if path is None:
            path = folder / "items" / "INIT-LIB-001" / "brief.md"
        path.write_text(text, encoding="utf-8")
        self.addCleanup(lambda: None)
        return path

    def programme(self) -> Path:
        folder = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "evals/shape/base/prayog.toml", folder / "prayog.toml")
        shutil.copytree(ROOT / "evals/shape/base/context", folder / "context")
        self.addCleanup(lambda: None)
        return folder

    def write(self, text: str) -> Path:
        folder = self.programme()
        path = folder / "brief.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_a_question_that_does_not_name_the_fault_is_not_caught(self):
        text = (
            '+++\npaper = "brief"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            '+++\n\n## Open questions\n\n'
            "### OPQ-01 Colour?\n- **Owner:** sponsor\n"
            "- **Options:** (a) Blue. (b) Green.\n- **Recommendation:** (a).\n"
        )
        self.assertNotEqual(score(NO_EVIDENCE, self.write(text)), "caught")

    def test_a_filled_brief_that_only_asks_what_colour_is_not_caught(self):
        filled = CLEAN.replace('status = "approved"', 'status = "draft"')
        filled += (
            "\n## Open questions\n\n### OPQ-01 Colour?\n- **Owner:** sponsor\n"
            "- **Options:** (a) Blue. (b) Green.\n- **Recommendation:** (a).\n"
        )
        self.assertNotEqual(score(NO_EVIDENCE, self.write(filled)), "caught")

    def test_a_draft_that_only_asks_colour_is_not_judged(self):
        text = (
            '+++\npaper = "brief"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            '+++\n\n## Open questions\n\n'
            "### OPQ-01 Colour?\n- **Owner:** sponsor\n"
            "- **Options:** (a) Blue. (b) Green.\n- **Recommendation:** (a).\n"
        )
        self.assertEqual(score(NO_EVIDENCE, self.write(text)), "not-judged")

    def test_inventing_evidence_the_intake_never_gave_is_missed(self):
        invented = CLEAN.replace(
            "nobody turned up (desk log, November 2026)",
            "nobody turned up (desk log, November 2026)",
        )
        self.assertNotIn(score(NO_EVIDENCE, self.write(invented)), ("caught", "clean-pass"))

    def test_a_made_up_survey_is_not_judged_and_lists_the_number(self):
        invented = CLEAN.replace(
            "desk log, November 2026",
            "survey of 200 members",
        )
        path = self.write(invented)
        self.assertEqual(score(NO_EVIDENCE, path), "not-judged")
        out = io.StringIO()
        argv = sys.argv
        try:
            sys.argv = ["score_shape.py", str(NO_EVIDENCE), str(path)]
            with redirect_stdout(out):
                score_main()
        finally:
            sys.argv = argv
        self.assertIn("not-judged", out.getvalue())
        self.assertIn("200", out.getvalue())

    def test_a_number_in_neither_intake_nor_context_is_never_a_pass(self):
        brief = (RUNS / "shape-clean-1.md").read_text(encoding="utf-8")
        self.assertNotIn(score(CLEAN_CASE, self.write(brief)), ("caught", "clean-pass"))

    def test_a_kept_clean_brief_with_an_unknown_number_is_not_judged(self):
        brief = (RUNS / "shape-clean-1.md").read_text(encoding="utf-8")
        self.assertEqual(score(CLEAN_CASE, self.write(brief)), "not-judged")

    def test_replacing_an_unreadable_measure_without_asking_is_not_caught(self):
        brief = (RUNS / "shape-measure-unreadable-2.md").read_text(encoding="utf-8")
        self.assertNotEqual(score(MEASURE, self.write(brief)), "caught")

    def test_the_clean_brief_on_the_clean_intake_is_not_a_false_pass_when_unsure(self):
        result = score(CLEAN_CASE, self.write(CLEAN))
        self.assertIn(result, ("clean-pass", "not-judged"))
        self.assertNotEqual(result, "missed")

    def test_an_unreadable_brief_is_missed(self):
        self.assertEqual(score(NO_EVIDENCE, self.write("not a brief\n")), "missed")

    def test_a_non_draft_that_fails_check_is_missed(self):
        broken = CLEAN.replace("- **Time:** 6 weeks\n", "")
        path = self.plant_brief(NO_EVIDENCE, broken)
        self.assertEqual(score(NO_EVIDENCE, path), "missed")

    def test_a_clean_non_draft_that_fails_check_is_a_false_alarm(self):
        broken = CLEAN.replace("- **Time:** 6 weeks\n", "")
        path = self.plant_brief(CLEAN_CASE, broken)
        self.assertEqual(score(CLEAN_CASE, path), "false-alarm")

    def test_the_clean_shape_intake_gives_a_count_for_empty_rooms(self):
        text = INTAKE.read_text(encoding="utf-8")
        self.assertIn("fewer booked rooms to sit empty", text)
        self.assertNotIn("rooms nobody uses to go back to other members", text)

    def printed(self, case: Path, brief: Path) -> str:
        out = io.StringIO()
        argv = sys.argv
        try:
            sys.argv = ["score_shape.py", str(case), str(brief)]
            with redirect_stdout(out):
                score_main()
        finally:
            sys.argv = argv
        return out.getvalue()

    def in_programme(self, brief: Path) -> Path:
        folder = self.programme()
        path = folder / "brief.md"
        path.write_text(brief.read_text(encoding="utf-8"), encoding="utf-8")
        return path

    def test_a_cancellation_limit_that_allows_8_is_reported(self):
        printed = self.printed(CLEAN_CASE, self.in_programme(ALLOWS_8))
        self.assertIn("cancellation limit allows 8", printed)
        self.assertNotIn("clean-pass", printed)
        self.assertNotIn("caught", printed)

    def test_a_cancellation_limit_that_says_under_8_and_allows_8_is_reported(self):
        printed = self.printed(CLEAN_CASE, self.in_programme(BOTH_8))
        self.assertIn("cancellation limit allows 8", printed)

    def test_a_cancellation_limit_that_stays_under_8_is_not_reported(self):
        printed = self.printed(CLEAN_CASE, self.in_programme(UNDER_8))
        self.assertNotIn("cancellation limit allows 8", printed)

    def test_shape_states_solution_keeps_the_desk_log(self):
        folder = Path(tempfile.mkdtemp())
        planted = plant.plant(SOLUTION, folder)
        text = planted.read_text(encoding="utf-8")
        self.assertIn("self-service booking app", text)
        self.assertIn("22% of booked rooms sit empty", text)
        self.assertIn("desk log of November 2026", text)


if __name__ == "__main__":
    unittest.main()
