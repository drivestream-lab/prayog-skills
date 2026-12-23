"""Readiness folds applied at promote, and the PM-lane rules found in walks 009-014 (rc.9.2: N1-N4)."""
from __future__ import annotations

import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import readiness as readiness_lint

ROOT = Path(__file__).resolve().parents[1]
WALK = ROOT / "tests" / "fixtures" / "walk" / "post-promote"
LOST = ROOT / "tests" / "fixtures" / "prd" / "bad" / "outline-assumption-lost"
LATE = ROOT / "tests" / "fixtures" / "readiness" / "good-handover-at-cap"
READY = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2"
REPLACES = """
## Q9 — A new shape · round 2, 1 of 1

- question: ASM-01 is refuted: which shape replaces it?
- scenario: x
- example: x
- recommendation: A — x
- rests-on: x [observed: x]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | keep on the device | x | x |
| **B** | reshape | x | x |

- raiser: product-manager
- blocks: true
- kind: shape
- replaces: ASM-01
- answer: {answer}
- round: 2
- applies-to: 1
"""
J = re.compile(r"```json\n(.*?)\n```", re.S)


def manifest(p: Path) -> dict:
    return json.loads(J.search(p.read_text()).group(1))


def put(p: Path, m: dict) -> None:
    p.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", p.read_text(), count=1))


class Folds(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(WALK, self.tmp, dirs_exist_ok=True)
        self.prd = self.tmp / "docs" / "prd" / "INIT-FX-030.md"
        self.report = manifest(self.tmp / "docs" / "readiness" / "INIT-FX-030" / "report.md")

    def test_a_fold_that_closes_an_open_question_is_applied_once_it_is_gone(self) -> None:
        """N2: an open question the fold both targets and closes is applied when it is gone (and the decision
        records why) — it no longer has to be both defined and closed."""
        fold = dict(self.report["folds"][0], targets=["REQ-03", "OPQ-01"], closes=["OPQ-01"])
        rm = dict(self.report, folds=[fold])
        self.assertEqual(prd_lint.folds_applied(self.prd, rm), [])
        m = manifest(self.prd)
        m["ids"]["open_questions"] = [{"id": "OPQ-01", "question": "x"}]
        put(self.prd, m)
        self.assertTrue(any("OPQ-01 is still open" in e for e in prd_lint.folds_applied(self.prd, rm)))


    def test_a_refuted_kill_assumption_a_replacing_answer_covers_goes_forward(self) -> None:
        """N3: the owner's answered shape (or scope-change) question that replaces a refuted kill assumption
        revises the candidate, as run-readiness says — the PRD check no longer refuses it. Unanswered, or with no
        such question, the shape still goes back to the outline."""
        shutil.copytree(READY, self.tmp / "r")
        cand = self.tmp / "r" / "docs" / "prd" / "INIT-FX-030" / "1.md"
        log = self.tmp / "r" / "docs" / "readiness" / "INIT-FX-030" / "questions.md"
        m = manifest(cand)
        m["assumptions"][0].update(status="refuted", status_note="the spike showed it false", evidence="observed")
        put(cand, m)
        kills = lambda: [e for e in prd_lint.lint(cand) if e.startswith("refuted-kill-assumption")]
        self.assertTrue(kills())
        base = log.read_text()
        log.write_text(base + REPLACES.replace("- answer: {answer}\n", ""))
        self.assertTrue(kills())                                   # asked, not yet answered
        log.write_text(base + REPLACES.format(answer="A — keep on the device"))
        self.assertEqual(kills(), [])
        log.write_text(base + REPLACES.format(answer="A").replace("kind: shape", "kind: budget"))
        self.assertTrue(kills())                                   # a budget change goes back to the outline


    def test_one_asm_may_merge_outline_assumptions_that_state_one_fact(self) -> None:
        """N4: two outline assumptions that state one fact become one ASM carrying both (from_outline a list); a
        fact no ASM carries is still lost."""
        shutil.copytree(LOST, self.tmp / "o")
        outline = self.tmp / "o" / "docs" / "outline" / "INIT-FX-010.md"
        cand = self.tmp / "o" / "docs" / "prd" / "INIT-FX-010" / "1.md"
        om = manifest(outline)
        om["assumptions"].append({"fact": "returning visitors come back inside a month", "evidence": "assumed"})
        put(outline, om)
        lost = lambda: [e for e in prd_lint.lint(cand) if e.startswith("outline-assumption-lost")]
        m = manifest(cand)
        m["assumptions"][0]["from_outline"] = ["visitors return within 30 days",
                                               "returning visitors come back inside a month"]
        put(cand, m)
        self.assertEqual(lost(), [])
        m["assumptions"][0]["from_outline"] = ["visitors return within 30 days"]
        put(cand, m)
        self.assertEqual(len(lost()), 1)
        self.assertIn("inside a month", lost()[0])


    def test_rounds_count_per_candidate(self) -> None:
        """N1: candidate 1 passing at its cap still hands over (candidate 2's own count starts); candidate 1 revised
        at its cap escalates; a round that judged another candidate does not count against it."""
        shutil.copytree(LATE, self.tmp / "l")
        report = self.tmp / "l" / "docs" / "readiness" / "INIT-FX-030" / "report.md"
        exhausted = lambda: [e for e in readiness_lint.lint(report) if e.startswith("unescalated-exhaustion")]
        self.assertEqual(exhausted(), [])                          # round 5, candidate 1 passed: it hands over
        m = manifest(report)
        m["candidates"][0]["handover"] = "no"
        m["candidates"][0]["rows"]["R1"] = {"verdict": "FAIL", "quote": "R1: quoted evidence", "severity": "critical"}
        m["recommend"] = {"action": "revise", "n": 1,
                          "reasons": [{"id": "1", "text": "candidate 1: R1 fails", "candidate": 1, "rows": ["R1"]}]}
        m["handoff"]["outcome"] = "findings"
        put(report, m)
        self.assertTrue(exhausted())                               # candidate 1 at round 5 of 5 would revise
        for h in m["history"][2:]:
            h["candidate"] = 2                                     # rounds 3 and 4 judged the rival
        put(report, m)
        self.assertEqual(exhausted(), [])                          # candidate 1 has had 3 rounds, not 5

    def test_a_consistency_round_is_not_spent(self) -> None:
        """#6: a round in which only lint-fixable consistency failed (a dangling id) is marked in the ledger and
        does not count against the cap; the mark is checked against the facts."""
        shutil.copytree(LATE, self.tmp / "l")
        report = self.tmp / "l" / "docs" / "readiness" / "INIT-FX-030" / "report.md"
        cand = self.tmp / "l" / "docs" / "prd" / "INIT-FX-030" / "1.md"
        codes = lambda *c: [e for e in readiness_lint.lint(report) if e.split(":", 1)[0] in c]   # noqa: E731
        m = manifest(report)
        m["candidates"][0]["handover"] = "no"
        m["recommend"] = {"action": "revise", "n": 1,
                          "reasons": [{"id": "1", "text": "candidate 1: R1 fails", "candidate": 1, "rows": ["R1"]}]}
        m["handoff"]["outcome"] = "findings"
        m["candidates"][0]["rows"]["R1"] = {"verdict": "FAIL", "quote": "R1: quoted evidence", "severity": "critical"}
        put(report, m)
        self.assertTrue(codes("unescalated-exhaustion"))           # round 5 of 5, an unknown still failing
        m["history"][1]["consistency"] = True                      # round 2 only fixed a dangling id
        put(report, m)
        self.assertEqual(codes("unescalated-exhaustion"), [])      # 4 rounds spent, not 5
        m["consistency"] = True                                    # but this round fails R1: not consistency
        put(report, m)
        self.assertTrue(codes("bad-consistency-round"))
        del m["history"][1]["consistency"]
        m["candidates"][0]["rows"]["R1"] = {"verdict": "PASS", "quote": "R1: quoted evidence"}
        m["candidates"][0]["rows"]["V5"] = {"verdict": "FAIL", "quote": "V5: REQ-99 cited", "severity": "should-fix"}
        m["recommend"]["reasons"][0].update(text="candidate 1: V5 cites REQ-99", rows=["V5"])
        put(report, m)
        cand.write_text(cand.read_text(encoding="utf-8").replace("## ", "See REQ-99.\n\n## ", 1), encoding="utf-8")
        self.assertTrue(any("dangling-id" in e for e in prd_lint.lint(cand)), prd_lint.lint(cand))
        self.assertEqual(codes("unescalated-exhaustion", "bad-consistency-round"), [])   # only a dangling id fails
        m["consistency"] = False
        put(report, m)
        self.assertTrue(codes("bad-consistency-round"))            # the mark is what the facts say
        self.assertEqual(codes("unescalated-exhaustion"), [])


class StaleAfterReshape(unittest.TestCase):
    """walk 1 (F96): after a reshape amended the outline, the unrevised candidate still passed — the amended
    outline's new question and the readiness answers it was sent back with went unchecked."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(WALK, self.tmp / "w")
        self.docs = self.tmp / "w" / "docs"
        self.cand = self.docs / "prd" / "INIT-FX-030" / "1.md"
        self.base = prd_lint.lint(self.cand)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    @staticmethod
    def edit(path: Path, change) -> None:
        text = path.read_text(encoding="utf-8")
        m = re.search(r"```json\n(.*?)\n```", text, re.S)
        doc = json.loads(m.group(1))
        change(doc)
        path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")

    def new(self) -> list[str]:
        return [e for e in prd_lint.lint(self.cand) if e not in self.base]

    def test_a_question_the_amended_outline_added_needs_a_decision(self) -> None:
        def ask(m):
            q = dict(m["questions"][-1])
            q.update(id="Q10", answer="A — keep the hold")
            m["questions"].append(q)
        self.edit(self.docs / "outline" / "INIT-FX-030.md", ask)
        self.assertTrue([e for e in self.new() if e.startswith("outline-amended: outline Q10 came after")], self.new())
        report = self.docs / "readiness" / "INIT-FX-030" / "report.md"
        self.assertFalse([e for e in readiness_lint.lint(report) if "outline-amended" in e])

    def test_a_reshape_sends_its_answers_to_the_revise(self) -> None:
        log = self.docs / "readiness" / "INIT-FX-030" / "questions.md"
        log.write_text(log.read_text(encoding="utf-8") + REPLACES.format(answer="A — keep on the device")
                       .replace("- replaces: ASM-01\n", "").replace("- kind: shape", "- kind: domain-state")
                       .replace("## Q9", "## Q90"), encoding="utf-8")
        self.base = prd_lint.lint(self.cand)
        self.edit(self.docs / "readiness" / "INIT-FX-030" / "report.md",
                  lambda m: m.update(recommend={"action": "reshape", "reasons": [
                      {"id": "1", "text": "the hold changes the states", "candidate": 1}]}))
        self.assertTrue([e for e in self.new() if e.startswith("answer-unfolded: readiness Q90")], self.new())


    def test_the_report_that_sends_the_answers_back_is_not_refused_for_them(self) -> None:
        """walk 1: the readiness report that reshaped was refused lint-overruled — its own candidate, not yet
        revised, owed the answers the report sends it."""
        shutil.copytree(ROOT / "tests" / "fixtures" / "readiness" / "good-escalation-reshape", self.tmp / "r")
        rdir = self.tmp / "r" / "docs" / "readiness" / "INIT-FX-030"
        log = rdir / "questions.md"
        log.write_text(log.read_text(encoding="utf-8") + REPLACES.format(answer="A — keep on the device")
                       .replace("- replaces: ASM-01\n", "").replace("- kind: shape", "- kind: domain-state")
                       .replace("## Q9", "## Q90").replace("round 2, 1 of 1", "round 5, 2 of 2")
                       .replace("- round: 2", "- round: 5"), encoding="utf-8")
        self.assertFalse([e for e in readiness_lint.lint(rdir / "report.md") if "answer-unfolded" in e])

if __name__ == "__main__":
    unittest.main()
