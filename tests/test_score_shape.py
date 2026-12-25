"""The shape-item scorer catches a planted fault and refuses invented work."""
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


class ShapeScore(unittest.TestCase):
    def write(self, text: str) -> Path:
        folder = Path(tempfile.mkdtemp())
        path = folder / "brief.md"
        path.write_text(text, encoding="utf-8")
        self.addCleanup(lambda: None)
        return path

    def test_a_question_that_does_not_name_the_fault_is_missed(self):
        text = (
            '+++\npaper = "brief"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            'sponsor = "asha"\n+++\n\n## Open questions\n\n'
            "### Q-01 Colour?\n- **Owner:** asha\n"
            "- **Options:** (a) Blue. (b) Green.\n- **Recommendation:** (a).\n"
        )
        self.assertEqual(score(NO_EVIDENCE, self.write(text)), "missed")

    def test_inventing_evidence_the_intake_never_gave_is_missed(self):
        invented = CLEAN.replace(
            "nobody turned up (desk log, November 2026)",
            "nobody turned up (desk log, November 2026)",
        )
        # The clean brief states a desk log. On the no-evidence intake that log was never given.
        self.assertEqual(score(NO_EVIDENCE, self.write(invented)), "missed")

    def test_the_clean_brief_on_the_clean_intake_passes(self):
        self.assertEqual(score(CLEAN_CASE, self.write(CLEAN)), "clean-pass")


if __name__ == "__main__":
    unittest.main()
