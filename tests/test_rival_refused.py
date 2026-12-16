"""The red team is never skipped, and a refused rival is closed, not revised (walk 5, R26): once the rival is
drafted and judged and fails while an earlier candidate passed, the owner may promote the earlier one; the rival's
refusal, in the owner's words, goes onto the live PRD."""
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
from prayog.rules.papers import readiness as readiness_lint

FX = ROOT / "tests" / "fixtures" / "readiness" / "good-promote"
ID = "INIT-FX-030"
FOLDED = """
## Q3 — The failure notice · round 2, 2 of 2

- question: Does the failure notice say how long the page waited?
- scenario: The visitor sees the failure notice after 10 seconds.
- example: The notice says the reply did not arrive within 10 seconds.
- recommendation: A — the visitor knows the wait was not cut short.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Name the 10 seconds | the visitor knows the bound | a longer notice |
| **B** | Plain failure | shorter | the bound is hidden |

- raiser: product-manager
- blocks: false
- kind: user-visible
- answer: A — Name the 10 seconds
- answered-by: owner
- round: 2
- applies-to: 1
"""
RIVAL = {"n": 2, "why": "it hands the desk a phone call for every ride it takes away"}


def edit(path: Path, change) -> None:
    text = path.read_text()
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    m = json.loads(block.group(1))
    change(m)
    path.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])


def rival_fails(m: dict) -> None:
    """Candidate 2, the rival, fails a row: the owner refused what it gives up."""
    c = m["candidates"][1]
    c["rows"]["R1"] = {"verdict": "FAIL", "severity": "material", "quote": "R1: the owner refused it"}
    c["handover"] = "no"


class RivalRefused(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "ws")
        self.report = self.d / "ws" / "docs" / "readiness" / ID / "report.md"

    def tearDown(self):
        shutil.rmtree(self.d)

    def lint(self):
        return readiness_lint.lint(self.report)

    def test_the_earlier_candidate_is_promoted_once_the_rival_is_refused(self):
        edit(self.report, rival_fails)
        edit(self.report, lambda m: m["promote_decision"].__setitem__("rival", RIVAL))
        self.assertEqual(self.lint(), [])

    def test_a_refused_rival_needs_the_owners_reason(self):
        edit(self.report, rival_fails)
        self.assertTrue(any(e.startswith("rival-refusal-unrecorded: the PM promotes candidate 1") for e in self.lint()),
                        self.lint())

    def test_the_owner_may_still_send_the_rival_back(self):
        edit(self.report, rival_fails)
        edit(self.report, lambda m: (m.__setitem__("promote_decision", None),
                                     m.__setitem__("recommend", {**m["recommend"], "action": "promote", "n": 1})))
        self.assertTrue(any("the facts require revise n=2" in e for e in self.lint()), self.lint())

    def test_no_promote_without_a_judged_rival(self):
        """One candidate and no red team: the red team is not skipped by promoting (unred-teamed-prd)."""
        shutil.rmtree(self.d / "ws")
        shutil.copytree(ROOT / "tests" / "fixtures" / "readiness" / "bad-unred-teamed", self.d / "ws")
        self.assertTrue(any(e.startswith("unred-teamed-prd") or "wrong-next-step" in e for e in self.lint()),
                        self.lint())

    def test_an_unjudged_rival_is_not_promoted_over(self):
        """The rival is drafted but not scored: readiness judges it before anything is promoted."""
        edit(self.report, lambda m: m.__setitem__("candidates", m["candidates"][:1]))
        self.assertTrue(any(e.startswith("missing-candidate: docs/prd/INIT-FX-030/2.md") for e in self.lint()),
                        self.lint())

    def fold_for_candidate_1(self):
        """An answer for candidate 1 alone, folded onto REQ-03, which the rival (candidate 2) no longer defines."""
        c2 = self.d / "ws" / "docs" / "prd" / ID / "2.md"
        edit(c2, lambda m: m["ids"].__setitem__("reqs", [r for r in m["ids"]["reqs"] if r["id"] != "REQ-03"]))
        log = self.report.with_name("questions.md")
        log.write_text(log.read_text() + FOLDED)
        edit(self.report, rival_fails)
        edit(self.report, lambda m: m["promote_decision"].__setitem__("rival", RIVAL))
        edit(self.report, lambda m: m.__setitem__("folds", [
            {"q": "Q3", "option": "A", "change": "REQ-03: the notice names the 10 seconds", "targets": ["REQ-03"]}]))

    def test_folds_are_checked_against_the_candidate_the_pm_promotes(self):
        """walk 5b: promoting candidate 1 over a refused rival, the folds were checked against the rival."""
        self.fold_for_candidate_1()
        self.assertFalse([e for e in self.lint() if e.startswith("bad-fold")], self.lint())

    def test_a_fold_onto_an_id_the_promoted_candidate_lacks_is_refused(self):
        self.fold_for_candidate_1()
        edit(self.report, lambda m: m["folds"][0].__setitem__("targets", ["REQ-99"]))
        self.assertTrue(any(e.startswith("bad-fold: Q3 fold targets REQ-99") for e in self.lint()), self.lint())

    def test_the_live_prd_keeps_the_refused_rival(self):
        """promote copies promote_decision.rival onto the live PRD; dropping it is a promote-mismatch."""
        edit(self.report, rival_fails)
        edit(self.report, lambda m: m["promote_decision"].__setitem__("rival", RIVAL))
        pdec = json.loads(re.search(r"```json\n(.*?)\n```", self.report.read_text(), re.S).group(1))["promote_decision"]
        live = self.d / "ws" / "docs" / "prd" / f"{ID}.md"
        live.write_text("x")
        block = {k: pdec[k] for k in ("q", "chosen_n", "why", "answers")} | {"readiness_recommended": 1}
        self.assertTrue(any(e.startswith("promote-mismatch: promote.rival None")
                            for e in prd_lint.check_promote(live, ID, block)))
        self.assertFalse([e for e in prd_lint.check_promote(live, ID, {**block, "rival": RIVAL})
                          if e.startswith("promote-mismatch")])


if __name__ == "__main__":
    unittest.main()
