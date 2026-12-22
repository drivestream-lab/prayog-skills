"""Handoffs (rc.9): a skill writes {stage, outcome} (+ forge at a pull request); where the outcome leads and the
pull request's branches are the contract's, derived — never typed in a manifest."""
from __future__ import annotations  # noqa: E402
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm

ID = "INIT-TST-001"
import subprocess  # noqa: E402
import tempfile  # noqa: E402
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
FIX = ROOT / "tests" / "fixtures"
def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), *args], capture_output=True, text=True,
                          cwd=cwd)
from unittest import mock  # noqa: E402
from prayog.rules.papers import ground as ground_lint
PRD = ROOT / "tests" / "fixtures" / "board" / "shop-meta" / "docs" / "prd" / "INIT-SHOP-012.md"
SPEC = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
FX_ID = "INIT-FX-030"


class Handoff(unittest.TestCase):
    def test_next_is_derived_and_never_written(self):
        ok = {"handoff": {"stage": "map-impact", "outcome": "pass"}}
        self.assertEqual(pm.check_handoff(ok, "map-impact", "pass"), [])
        wrong = {"handoff": {"stage": "map-impact", "outcome": "pass", "next": "write-solution"}}
        self.assertTrue(any(e.startswith("bad-handoff") for e in pm.check_handoff(wrong, "map-impact", "pass")))

    def test_pull_request_branches_come_from_the_contract(self):
        self.assertEqual(pm.forge_refs("write-solution", "folded", ID, "initiative"),
                         (f"initiative/{ID}-solution", "develop"))
        self.assertEqual(pm.forge_refs("review-solution", "pass", ID, "initiative"), (None, None))  # a judge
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


class HandoffAndIncludableTest(unittest.TestCase):
    def test_validators_print_where_the_handoff_is(self) -> None:
        out = run("lint", "prd", str(FIX / "promote/good-follow/docs/prd/INIT-FX-010.md")).stdout
        self.assertIn("Handoff: ", out)
        self.assertIn("(manifest; prd)", out)
        self.assertEqual(pm.handoff_artifact("write-prd", "pass"), "prd-candidate")
        self.assertEqual(pm.handoff_artifact("review-spec", "pass"), "spec-review")

    def test_includable_is_produced_or_dropped_by_the_next_gate(self) -> None:
        h = {"stage": "write-prd", "outcome": "promoted", "next": "prd-pr-action",
             "forge": {"title": "prd: INIT-X-001", "body-from": "docs/prd/INIT-X-001.md",
                       "includable": ["docs/prd/INIT-X-001.md", "docs/readiness/INIT-X-001/report.md"]}}
        self.assertEqual(pm.check_forge(h, "prd-pr-action"), [])
        h["forge"]["includable"].append("docs/spec/INIT-X-001/spec.md")
        self.assertTrue(any("neither produced" in e for e in pm.check_forge(h, "prd-pr-action")))


class StaleAdviceTest(unittest.TestCase):
    """no `Also: /ground-prd` for a repo already grounded, and no `/open-pr` once it is open."""
    PRD = {"ids": {"contracts": [{"id": "CTR-01", "provider": "acme/fx-api", "consumer": "acme/fx-web"}]}}

    def test_also_skips_a_counterpart_already_grounded(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            web = Path(d) / "fx-web"
            (web / "docs" / "spec" / FX_ID).mkdir(parents=True)
            api = Path(d) / "fx-api"
            api.mkdir()
            prog = ["acme/fx-api", "acme/fx-web"]
            self.assertEqual(pm.other_repos(self.PRD, "acme/fx-api", prog, root=api, iid=FX_ID), ["fx-web"])
            subprocess.run(["git", "init", "-q", str(web)], check=True)
            # grounded on a branch, then dropped at the spec gate: the clone's history still shows it
            g = ["git", "-C", str(web), "-c", "user.name=a", "-c", "user.email=a@example.com"]
            (web / "docs" / "grounding" / FX_ID).mkdir(parents=True)
            (web / "docs" / "grounding" / FX_ID / "report.md").write_text("r\n")
            subprocess.run([*g, "add", "-A"], check=True)
            subprocess.run([*g, "commit", "-qm", "grounding"], check=True)
            subprocess.run([*g, "rm", "-rq", "docs/grounding"], check=True)
            subprocess.run([*g, "commit", "-qm", "drop"], check=True)
            self.assertEqual(pm.other_repos(self.PRD, "acme/fx-api", prog, root=api, iid=FX_ID), [])

    def test_unblock_names_the_open_pull_request(self) -> None:
        sm, rm = {"x": 1}, {"recommend": {"action": "pass"}}
        with mock.patch.object(pm, "open_pr", return_value=(6, "")):
            state, unblock = ground_lint.spec_state(SPEC / "fx-api", FX_ID, [], {"verdict": "in"}, sm, rm)
        self.assertEqual(state, "the spec pull request #6 is open")
        self.assertNotIn("/open-pr", unblock)
        self.assertIn("design-decider approves pull request #6", unblock)
        with mock.patch.object(pm, "open_pr", return_value=(None, "")):
            self.assertIn("/open-pr", ground_lint.spec_state(SPEC / "fx-api", FX_ID, [], {"verdict": "in"}, sm, rm)[1])


if __name__ == "__main__":
    unittest.main()
