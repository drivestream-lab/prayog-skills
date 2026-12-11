"""#206 — routes and records the live walks found missing, for every lane."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import prayog_manifest as pm  # noqa: E402

ID = "INIT-TST-001"


class WalkTimeCitations(unittest.TestCase):
    """Rule 4: no artifact cites a paper deleted before it."""
    def test_which_papers_outlive_which(self):
        self.assertTrue(pm.outlived_by("outline", "prd", "initiative"))            # dropped at promote
        self.assertTrue(pm.outlived_by("readiness-report", "prd", "initiative"))   # dropped at the prd gate
        self.assertTrue(pm.outlived_by("impact-questions", "solution", "initiative"))
        self.assertTrue(pm.outlived_by("contract-questions", "contract", "initiative"))  # a contract is kept
        self.assertFalse(pm.outlived_by("change-review", "closeout", "initiative"))      # dropped together
        self.assertFalse(pm.outlived_by("prd", "spec", "initiative"))              # the PRD outlives the spec

    def test_a_source_cell_or_path_to_a_dropped_paper_is_found(self):
        text = "| PDC-01 | shape | outline — Q3 |\nsee docs/readiness/INIT-TST-001/report.md\n## manifest\n{}"
        found = pm.walk_time_citations(text, "prd", ID, "initiative")
        self.assertEqual(len(found), 2)
        self.assertEqual(pm.walk_time_citations("| PDC-01 | shape | PDC-01 (outline Q3, kept in the manifest) |",
                                                "spec", ID, "initiative"), [])


if __name__ == "__main__":
    unittest.main()
