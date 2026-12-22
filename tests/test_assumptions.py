"""Zero open assumptions by build (references/assumptions.md): each assumption has its kind; a fact a role can check
closes in readiness, only a code fact is handed to a later lane, a bet is accepted with its signal, and a paper
never hands over while an assumption is open and nobody checks it."""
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
from prayog.rules.papers import readiness as readiness_lint  # noqa: E402

FX = ROOT / "tests" / "fixtures" / "readiness" / "good-data-flow"
J = re.compile(r"```json\n(.*?)\n```", re.S)


def edit_manifest(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    block = J.search(text)
    m = json.loads(block.group(1))
    change(m)
    path.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):], encoding="utf-8")


class ReadinessHandover(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        shutil.copytree(FX, self.d / "ws")
        self.report = self.d / "ws" / "docs" / "readiness" / "INIT-FX-030" / "report.md"
        self.cand = self.d / "ws" / "docs" / "prd" / "INIT-FX-030" / "1.md"

    def test_the_fixture_hands_over(self) -> None:
        self.assertEqual(readiness_lint.lint(self.report), [])

    def test_no_handover_while_an_assumption_is_open_and_nobody_checks_it(self) -> None:
        edit_manifest(self.cand, lambda m: m["assumptions"].append(
            {"id": "ASM-09", "assumption": "riders keep the app open", "evidence": "assumed", "kills_shape": False,
             "kind": "fact", "confirm_by": {"who": "", "stage": "readiness"}, "status": "open"}))
        errs = readiness_lint.lint(self.report)
        self.assertTrue(any(e.startswith("unchecked-assumption: candidate 1 hands over while ASM-09 is open and "
                                         "nobody checks it") for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
