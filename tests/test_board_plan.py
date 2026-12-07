"""board_plan.py decides every ticket from the contract and the validated artifacts."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import board_plan  # noqa: E402

BASE = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
PRD = BASE / "fx-meta" / "docs" / "prd" / "INIT-FX-030.md"
WM = BASE / "fx-api" / "docs" / "spec" / "INIT-FX-030" / "manifest.yaml"


class BoardPlanTest(unittest.TestCase):
    def plan(self, reached, manifests=((WM, "org/fx-api"),), stopped=False):
        return board_plan.plan("INIT-FX-030", PRD, list(manifests), reached, stopped)

    def test_item_ticket_after_the_prd_gate(self) -> None:
        tickets, errs = self.plan(["prd"], manifests=())
        self.assertEqual(errs, [])
        self.assertEqual([(t["key"], t["state"], t["closed"]) for t in tickets], [("INIT-FX-030", "planned", False)])
        self.assertIn("<!-- prayog-board: INIT-FX-030 -->", tickets[0]["body"])
        self.assertEqual(tickets[0]["labels"], ["kind/initiative"])

    def test_wave_tickets_after_the_spec_gate_carry_their_tasks(self) -> None:
        tickets, errs = self.plan(["prd", "spec"])
        self.assertEqual(errs, [])
        wave = next(t for t in tickets if t["kind"] == "wave")
        self.assertEqual((wave["key"], wave["parent"], wave["state"]), ("INIT-FX-030/fx-api/W1", "INIT-FX-030", "planned"))
        self.assertIn("TSK-W1-01", wave["body"])
        self.assertIn("<!-- prayog-board: INIT-FX-030/fx-api/W1 -->", wave["body"])

    def test_states_follow_the_latest_step(self) -> None:
        tickets, _ = self.plan(["prd", "spec", "task-pr-action", "task", "wave", "integrate", "closure"])
        self.assertEqual({t["key"]: (t["state"], t["closed"]) for t in tickets},
                         {"INIT-FX-030": ("done", True), "INIT-FX-030/fx-api/W1": ("done", True)})
        tickets, _ = self.plan(["prd", "spec"], stopped=True)
        self.assertTrue(all(t["state"] == "stopped" and t["closed"] for t in tickets))

    def test_the_same_plan_twice_is_identical(self) -> None:
        self.assertEqual(self.plan(["prd", "spec"]), self.plan(["prd", "spec"]))

    def test_spec_gate_without_a_manifest_and_bad_sources(self) -> None:
        _, errs = self.plan(["prd", "spec"], manifests=())
        self.assertTrue(any(e.startswith("no-ticket") for e in errs))
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "INIT-FX-030.md"
            shutil.copy(PRD, bad)
            bad.write_text(bad.read_text(encoding="utf-8").replace("## summary", "## nothing"), encoding="utf-8")
            _, errs = board_plan.plan("INIT-FX-030", bad, [], ["prd"])
            self.assertTrue(any(e.startswith("bad-source") for e in errs))


if __name__ == "__main__":
    unittest.main()
