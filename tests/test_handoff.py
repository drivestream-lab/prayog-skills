"""Handoffs (rc.9): a skill writes {stage, outcome} (+ forge at a pull request); where the outcome leads and the
pull request's branches are the contract's, derived — never typed in a manifest."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import prayog_manifest as pm  # noqa: E402

ID = "INIT-TST-001"


class Handoff(unittest.TestCase):
    def test_next_may_be_left_out_and_a_written_one_must_agree(self):
        ok = {"handoff": {"stage": "map-impact", "outcome": "pass"}}
        self.assertEqual(pm.check_handoff(ok, "map-impact", "pass"), [])
        wrong = {"handoff": {"stage": "map-impact", "outcome": "pass", "next": "plan-build"}}
        self.assertTrue(any(e.startswith("bad-handoff") for e in pm.check_handoff(wrong, "map-impact", "pass")))

    def test_pull_request_branches_come_from_the_contract(self):
        self.assertEqual(pm.forge_refs("review-solution", "pass", ID, "initiative"),
                         (f"initiative/{ID}-solution", "develop"))
        self.assertEqual(pm.forge_refs("review-contract", "pass", ID, "initiative", {"contract": "CTR-02"}),
                         (f"initiative/{ID}-contract-CTR-02", "develop"))
        self.assertEqual(pm.forge_refs("review-plan", "pass", ID, "initiative"), (f"initiative/{ID}-plan", "develop"))
        self.assertEqual(pm.forge_refs("map-impact", "pass", ID, "initiative"), (None, None))  # not a pull request

    def test_typed_branches_are_refused_where_they_are_derived(self):
        h = {"stage": "review-plan", "outcome": "pass",
             "forge": {"title": f"plan: {ID}", "body-from": f"docs/plan/{ID}.md", "includable": ["docs/plan/"],
                       "head_ref": "x", "base_ref": "y"}}
        errs = pm.check_forge(h, pm.outcome_target("review-plan", "pass"))
        self.assertTrue(any("branches come from the contract" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
