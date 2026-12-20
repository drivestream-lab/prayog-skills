"""A round re-judges what changed: a row that passed last round and fails now names what changed (walk 216, L3)."""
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
REPORT = Path("docs") / "readiness" / "INIT-FX-030" / "report.md"


class RegressionRows(unittest.TestCase):
    def regressions(self, explain: list | None) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(FX, Path(d) / "ws")
            report = Path(d) / "ws" / REPORT
            text = report.read_text(encoding="utf-8").replace(
                '"R2": {\n          "verdict": "PASS"', '"R2": {\n          "verdict": "FAIL"', 1)
            block = re.search(r"```json\n(.*?)\n```", text, re.S)
            m = json.loads(block.group(1))
            if explain is not None:
                m["regressions"] = explain
            report.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):], encoding="utf-8")
            return [e for e in readiness_lint.lint(report) if e.startswith("unexplained-regression")]

    def test_a_row_that_fails_after_passing_names_what_changed(self) -> None:
        errs = self.regressions(None)
        self.assertTrue(any(e.startswith("unexplained-regression: R2") for e in errs), errs)
        self.assertEqual(self.regressions([{"row": "R2", "changed": ["REQ-02"]}]), [])
        self.assertTrue(self.regressions([{"row": "R2", "changed": []}]))


if __name__ == "__main__":
    unittest.main()
