"""A blocking question another role owns cannot hold the prd gate unasked (walk 216, L10)."""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog.rules.papers import readiness as readiness_lint

FX = ROOT / "tests" / "fixtures" / "readiness" / "good-escalation-stop"
ID = "INIT-FX-030"


class Stranded(unittest.TestCase):
    def stranded(self, required_by: str, ask: bool = False) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(FX, Path(d) / "ws")
            cand = Path(d) / "ws" / "docs" / "prd" / ID / "1.md"
            text = cand.read_text(encoding="utf-8")
            block = re.search(r"```json\n(.*?)\n```", text, re.S)
            m = json.loads(block.group(1))
            m.setdefault("ids", {}).setdefault("open_questions", []).append(
                {"id": "OPQ-09", "owner": "tech-lead", "kind": "interface", "blocking": True,
                 "required_by": required_by, "default": "sanitise at the edge"})
            cand.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):], encoding="utf-8")
            report = Path(d) / "ws" / "docs" / "readiness" / ID / "report.md"
            if ask:
                log = report.with_name("questions.md")
                log.write_text(log.read_text(encoding="utf-8").replace("- question: ", "- question: OPQ-09 (input "
                                                                       "safety) — ", 1).replace("- targets: ", "- targets: OPQ-09, ", 1), encoding="utf-8")
            return [e for e in readiness_lint.lint(report) if e.startswith("stranded-question")]

    def test_another_roles_question_holding_the_prd_gate_is_refused(self) -> None:
        self.assertTrue(any("OPQ-09" in e for e in self.stranded("prd-gate")))

    def test_required_by_its_own_lane_or_brought_by_the_pm_passes(self) -> None:
        self.assertEqual(self.stranded("spec"), [])
        self.assertEqual(self.stranded("prd-gate", ask=True), [])


if __name__ == "__main__":
    unittest.main()
