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
from prayog import manifest as pm  # noqa: E402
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


def entry(**kw) -> dict:
    return {"id": "ASM-01", "assumption": "the queue keeps order", "kind": "code", "evidence": "observed",
            "kills_shape": False, "confirm_by": {"who": "tech-lead", "stage": "spec"}, "status": "confirmed",
            "status_note": "tech-lead read src/queue.py:12", **kw}


class Register(unittest.TestCase):
    """A2: one register shape in every lane's paper, one close rule, and the ledger across the item's papers."""

    def codes(self, entries, lane="solution") -> list[str]:
        return [e.split(":", 1)[0] for e in pm.register_problems(entries, lane, "the paper")]

    def test_a_closed_entry_passes(self) -> None:
        self.assertEqual(self.codes([entry()]), [])
        self.assertEqual(self.codes(None), [])

    def test_each_close_rule_refuses(self) -> None:
        for bad, code in (({"assumption": ""}, "bad-register"), ({"kind": "guess"}, "bad-register"),
                          ({"status_note": ""}, "bad-register"), ({"evidence": "assumed"}, "unchecked-close"),
                          ({"status": "carried", "kind": "fact", "if_false": "x"}, "carried-not-code"),
                          ({"status": "carried", "confirm_by": {"who": "tech-lead", "stage": "impact"},
                            "if_false": "x"}, "carried-backwards"),
                          ({"status": "accepted-risk", "kind": "fact", "confirm_by": {"who": "pm", "stage": "release"}},
                           "unsettled-fact-accepted")):
            with self.subTest(code=code, bad=bad):
                self.assertIn(code, self.codes([entry(**bad)]))
        self.assertEqual(self.codes([entry(status="carried", confirm_by={"who": "tech-lead", "stage": "plan"},
                                           if_false="the order changes")]), [], "a code fact handed on, later")

    def test_what_was_handed_is_closed_in_the_lanes_own_register(self) -> None:
        handed = pm.handed_to("spec", [("the solution", {"assumptions": [
            entry(status="carried", confirm_by={"who": "tech-lead", "stage": "spec"}, if_false="x")]})])
        self.assertEqual(len(handed), 1)
        self.assertTrue(pm.unclosed("spec", handed, []), "never named")
        self.assertTrue(pm.unclosed("spec", handed, [entry(status="open")]), "named, still open")
        self.assertTrue(pm.unclosed("spec", handed, [entry(status="carried", confirm_by={"who": "x", "stage": "impact"})]),
                        "handed backwards")
        self.assertEqual(pm.unclosed("spec", handed, [entry()]), [])
        self.assertEqual(pm.unclosed("spec", handed, [entry(status="carried", confirm_by={"who": "x", "stage": "plan"})]),
                         [], "handed on to plan")

    def test_a_spike_names_the_entries_it_closes(self) -> None:
        m = {"assumptions": [entry(status="open")], "spikes": [{"id": "SPK-1", "closes": ["ASM-01"]}]}
        self.assertEqual(pm.spike_problems(m), [])
        for spikes in ([{"id": "SPK-1"}], [{"id": "SPK-1", "closes": ["ASM-09"]}]):
            with self.subTest(spikes=spikes):
                self.assertTrue(pm.spike_problems(dict(m, spikes=spikes))[0].startswith("unlinked-spike: SPK-1"))


if __name__ == "__main__":
    unittest.main()
