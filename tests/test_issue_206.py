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

    def test_a_path_to_a_dropped_paper_is_found_and_prose_is_left_to_the_judges(self):
        text = "| PDC-01 | shape | outline — Q3 |\nsee docs/readiness/INIT-TST-001/report.md\n## manifest\n{}"
        found = pm.walk_time_citations(text, "prd", ID, "initiative")
        self.assertEqual(len(found), 1)  # the path (a fact); "outline — Q3" is prose: no regex for meaning
        self.assertIn("docs/readiness/INIT-TST-001/report.md", found[0])
        self.assertEqual(pm.walk_time_citations("| PDC-01 | shape | PDC-01 (outline Q3, kept in the manifest) |",
                                                "spec", ID, "initiative"), [])


if __name__ == "__main__":
    unittest.main()


class ItemFromBranch(unittest.TestCase):
    """R2: the item a branch names comes from the contract's branch patterns, never a hand-written shape."""
    def test_every_branch_kind_names_its_item(self):
        for br in ("initiative/INIT-SAP-001", "initiative/INIT-SAP-001-solution",
                   "initiative/INIT-SAP-001-contract-CTR-02", "initiative/INIT-SAP-001-TSK-W1-01",
                   "initiative/INIT-SAP-001-W2", "initiative/INIT-SAP-001-integrate", "feature/INIT-SAP-001"):
            self.assertEqual(pm.item_from_branch(br), "INIT-SAP-001", br)
        self.assertEqual(pm.item_from_branch("bug/BUG-API-31-TSK-W1-01"), "BUG-API-31")
        self.assertIsNone(pm.item_from_branch("develop"))
