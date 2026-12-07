"""rc.7 tickets #83-#92: gate re-runs at a ref, the board-plan interface, the printed handoff, includable."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import prayog_manifest as pm  # noqa: E402

FIX = ROOT / "tests" / "fixtures"


def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=cwd)


class GateAtRefTest(unittest.TestCase):  # #86
    def test_prd_gate_rereads_the_attested_head_after_the_drop(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "x-meta"
            shutil.copytree(FIX / "gate" / "good", repo)
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True)  # noqa: E731
            g("init", "-q"); g("add", "-A")
            g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "papers")
            signed = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            shutil.rmtree(repo / "docs" / "readiness")
            g("add", "-A"); g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "drop")
            gate = str(ROOT / "scripts" / "prd_gate.py")
            self.assertIn("FAIL  prd gate", run(gate, str(repo / "docs"), "INIT-FX-010").stdout)
            self.assertIn("PASS  prd gate", run(gate, str(repo / "docs"), "INIT-FX-010", "--ref", signed).stdout)


class BoardPlanInterfaceTest(unittest.TestCase):  # #91, #114
    def test_versioned_shape(self) -> None:
        board = FIX / "board"
        out = run(str(ROOT / "scripts" / "board_plan.py"), "--id", "INIT-SHOP-012", "--kind", "initiative",
                  "--meta", "org/shop-meta", "--facts", str(board / "INIT-SHOP-012.facts.json"),
                  "--prd", str(board / "shop-meta/docs/prd/INIT-SHOP-012.md"),
                  "--manifest", str(board / "shop-api/docs/spec/INIT-SHOP-012/manifest.yaml"), "--repo", "org/shop-api",
                  "--manifest", str(board / "shop-web/docs/spec/INIT-SHOP-012/manifest.yaml"), "--repo", "org/shop-web",
                  ).stdout
        plan = json.loads(out)
        self.assertEqual((plan["schema_version"], plan["id"], plan["kind"]), (2, "INIT-SHOP-012", "initiative"))
        self.assertEqual(set(plan), {"schema_version", "id", "kind", "flow", "held", "repos", "tickets"})
        self.assertEqual(set(plan["tickets"][0]), {"key", "kind", "repo_role", "repo", "adopt", "title", "body",
                                                    "labels", "parent", "state", "closed", "held", "link",
                                                    "attributes", "progress"})


class HandoffAndIncludableTest(unittest.TestCase):  # #92, #85
    def test_validators_print_where_the_handoff_is(self) -> None:
        out = run(str(ROOT / "scripts" / "prd_lint.py"), str(FIX / "promote/good-follow/docs/prd/INIT-FX-010.md")).stdout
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


if __name__ == "__main__":
    unittest.main()
