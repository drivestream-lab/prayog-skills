"""A revise folds every answer readiness sent it back with; a carried outline fact keeps its words (walk 216, L7)."""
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
from prayog.rules.papers import prd as prd_lint

FX = ROOT / "tests" / "fixtures" / "readiness" / "bad-kill-refuted-not-reshaped"
ID = "INIT-FX-030"


def edit_manifest(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    m = json.loads(block.group(1))
    change(m)
    path.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):], encoding="utf-8")


class ReviseFolds(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "ws")
        self.cand = self.d / "ws" / "docs" / "prd" / ID / "1.md"
        self.report = self.d / "ws" / "docs" / "readiness" / ID / "report.md"

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def unfolded(self) -> list[str]:
        return [e for e in prd_lint.lint(self.cand) if e.startswith("answer-unfolded")]

    def test_a_revise_with_an_answer_left_out_is_refused(self) -> None:
        edit_manifest(self.report, lambda m: m.__setitem__("recommend", {**m["recommend"], "action": "revise", "n": 1}))
        errs = self.unfolded()
        self.assertTrue(any(e.startswith("answer-unfolded: readiness Q1") for e in errs), errs)
        edit_manifest(self.cand, lambda m: m["decisions"].extend(
            [{"id": "PDC-90", "source_stage": "readiness", "q": "Q1", "kind": "scope"},
             {"id": "PDC-91", "source_stage": "readiness", "q": "Q2", "kind": "assumption"}]))
        self.assertEqual(self.unfolded(), [])

    def test_no_revise_asked_owes_nothing(self) -> None:
        """a handover sends nothing back (a reshape does: tests/test_prd_folds.py StaleAfterReshape)."""
        edit_manifest(self.report, lambda m: m.__setitem__("recommend", {**m["recommend"], "action": "handover"}))
        self.assertEqual(self.unfolded(), [])

    def test_a_carried_fact_keeps_its_words(self) -> None:
        def carry(m):
            m["assumptions"][0]["from_outline"] = "staff are not measured today"
            m["assumptions"][0]["assumption"] = "staff hours are known"
        edit_manifest(self.cand, carry)
        self.assertTrue(any(e.startswith("carried-words-changed: ASM-01") for e in prd_lint.lint(self.cand)))


class RaisedBy(unittest.TestCase):
    """walk 216 (R62, R77): an assumption the PM's answer created was asked again as if new."""

    def unasked(self, raised_by: str | None) -> list[str]:
        from prayog.rules.papers import readiness as readiness_lint
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(FX, Path(d) / "ws")
            cand = Path(d) / "ws" / "docs" / "prd" / ID / "1.md"
            asm = {"id": "ASM-05", "assumption": "pickup takes under 15 minutes", "evidence": "declared",
                   "declared_by": "operations", "kills_shape": False, "kind": "fact", "status": "open",
                   "confirm_by": {"who": "operations", "stage": "readiness"}}
            if raised_by:
                asm["raised_by"] = raised_by
            edit_manifest(cand, lambda m: m["assumptions"].append(asm))
            report = Path(d) / "ws" / "docs" / "readiness" / ID / "report.md"
            return [e for e in readiness_lint.lint(report) if "ASM-05" in e and e.startswith("unasked")]

    def test_an_assumption_an_answer_raised_waits_for_it(self) -> None:
        self.assertTrue(self.unasked(None))
        self.assertEqual(self.unasked("readiness Q1"), [])


if __name__ == "__main__":
    unittest.main()
