"""A revise does not invent a scope stance: a won't or later item the outline lacks is the PM's (walk 216, L3)."""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog.rules.papers import prd as prd_lint

FX = ROOT / "tests" / "fixtures" / "prd" / "bad" / "scope-grew"
CAND = Path("docs") / "prd" / "INIT-FX-010" / "1.md"
CARRIED = '"wont": [\n      {\n        "what": "anything beyond that job",'


class ScopeStance(unittest.TestCase):
    def stance(self, extra: str) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(FX, Path(d) / "ws")
            cand = Path(d) / "ws" / CAND
            text = cand.read_text(encoding="utf-8")
            self.assertIn(CARRIED, text)
            cand.write_text(text.replace('"wont": [\n', '"wont": [\n' + extra, 1), encoding="utf-8")
            return [e for e in prd_lint.lint(cand) if e.startswith("scope-stance-undecided")]

    def test_the_outlines_stances_carry_without_a_decision(self) -> None:
        self.assertEqual(self.stance(""), [])

    def test_an_invented_stance_is_refused(self) -> None:
        errs = self.stance('      {"what": "no console view for dispatchers", "why": "keeps it small"},\n')
        self.assertTrue(any("no console view" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
