"""The pm lane's owner resolves after promote (/resolve-decisions between write-prd promote and the judgement of the
promoted PRD); a changed answer on the promoted PRD is minor and the fold folds it. And the frontier after a major
judgement and after the return."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_prd_return import ID, Walk, manifest, write_manifest  # noqa: E402

from prayog.commands import frontier  # noqa: E402
from prayog.rules.papers import prd, questions, readiness  # noqa: E402

CHANGED = """
## Q2 — Waiting bound · round 1, 2 of 2

- question: When does waiting become failure?
- scenario: The visitor submits and no reply arrives.
- example: After 10 seconds the page shows the failure notice.
- recommendation: B — a bound the visitor can see beats an undefined end.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | No bound | simple | spec invents the end |
| **B** | 10 seconds then failure | one shared bound | a slow success shows as failure |

- raiser: product-manager
- blocks: true
- kind: scope
- targets: R18
- answer: A — no bound; the spec decides the end
- answered-by: owner
- round: 1
- applies-to: 1
- from: question-log Q1
- provisional: B — 10 seconds then failure
"""


class Owner(Walk):
    @property
    def packet(self) -> Path:
        return self.meta / "docs" / "readiness" / ID / "decisions.md"

    def awaiting(self) -> None:
        """The review entry is still open: the owner has not answered it."""
        t = self.packet.read_text()
        t = t.replace("- status: resolved", "- status: awaiting-owner")
        t = t.replace("- answer: A — the recommendation, accepted\n- answered-by: owner\n", "")
        self.packet.write_text(t)

    def changed(self) -> None:
        """Readiness Q1 was answered for the owner (acting); the owner picked another option in the packet."""
        log = self.meta / "docs" / "readiness" / ID / "questions.md"
        log.write_text(log.read_text().replace("- answer: B — 10 seconds then failure\n",
                                               "- answer: B — 10 seconds then failure\n- answered-by: acting\n", 1))
        self.packet.write_text(self.packet.read_text().replace("round 1, 1 of 1", "round 1, 1 of 2") + CHANGED)


class ResolveAfterPromote(unittest.TestCase):
    def test_the_owner_resolving_before_promote_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            self.assertFalse([e for e in questions.lint(w.packet) if e.startswith("resolve-before-promote")])
            w.live.unlink()   # no promoted PRD: the owner's answer came before promote
            errs = questions.lint(w.packet)
            self.assertTrue(any(e.startswith("resolve-before-promote: Q1") for e in errs), errs)
            # the judge collecting the packet through the loops is never refused for it
            self.assertFalse([e for e in questions.lint(w.packet, review=False)
                              if e.startswith("resolve-before-promote")])

    def test_the_promoted_prd_is_not_judged_while_the_packet_awaits_its_owner(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            self.assertEqual(readiness.lint(w.report), [])
            w.awaiting()
            errs = readiness.lint(w.report)
            self.assertTrue(any(e.startswith("judged-before-resolved: owner-decisions-unresolved") for e in errs),
                            errs)

    def test_the_promoted_prd_is_not_judged_before_the_owner_reviews_it(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            m = manifest(w.live)
            m.pop("review")
            write_manifest(w.live, m)
            errs = readiness.lint(w.report)
            self.assertTrue(any(e.startswith("judged-before-resolved: review-unresolved") for e in errs), errs)

    def test_a_changed_answer_on_the_promoted_prd_is_minor_and_the_fold_folds_it(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            w.changed()
            m, folded = manifest(w.live), manifest(w.live)["handoff"]
            m["handoff"] = {"stage": "write-prd", "outcome": "promoted"}   # resolved before the fold
            write_manifest(w.live, m)
            self.assertEqual(questions.lint(w.packet), [])
            # handover yes on the promoted PRD with a changed answer: minor (pass), never revise
            self.assertEqual(readiness.lint(w.report), [])
            m["handoff"] = folded
            write_manifest(w.live, m)
            errs = prd.lint(w.live)
            self.assertTrue(any(e.startswith("owner-unfolded") and "Q2" in e for e in errs), errs)
            m = manifest(w.live)
            m["decisions"].append({"id": "PDC-06", "kind": "scope", "source_stage": "owner", "q": "Q2"})
            write_manifest(w.live, m)
            self.assertFalse([e for e in prd.lint(w.live) if e.startswith("owner-unfolded")])


IN_SESSION = """
## Q3 — Failure notice wording · round 3, 1 of 1

- question: What does the failure notice tell the visitor to do?
- scenario: The wait passes its bound and the page shows the failure notice.
- example: The notice says the entry was not saved and offers to try again.
- recommendation: A — one clear next step beats a bare error.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Offer to try again | one next step | a second wait |
| **B** | Say it failed only | simple | the visitor is left stuck |

- raiser: product-manager
- blocks: true
- kind: scope
- targets: R18
- answer: A — offer to try again
- answered-by: owner
- round: 3
- applies-to: 1
"""

NEW_CYCLE = """
## Q2 — Failure notice wording · round 2, 1 of 1

- question: What does the failure notice tell the visitor to do?
- scenario: The wait passes its bound and the page shows the failure notice.
- example: The notice says the entry was not saved and offers to try again.
- recommendation: A — one clear next step beats a bare error.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Offer to try again | one next step | a second wait |
| **B** | Say it failed only | simple | the visitor is left stuck |

- raiser: product-manager
- blocks: true
- kind: scope
- targets: R18
- round: 2
- applies-to: 1
- from: question-log Q3
- provisional: A — offer to try again
"""


class InSessionOnThePromotedPrd(unittest.TestCase):
    """A new owner decision on the promoted PRD is asked of the PM in session, never packed in a new cycle; the fold
    folds the answer. The fold applies every answered review edit."""

    def test_a_new_packet_cycle_on_the_promoted_prd_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            t = w.packet.read_text().replace("- status: resolved", "- status: awaiting-owner")
            w.packet.write_text(t.replace("- cycle: 1", "- cycle: 2") + NEW_CYCLE)
            errs = readiness.lint(w.report)
            self.assertTrue(any(e.startswith("promoted-packet-cycle: the decision packet has cycle 2 open") for e
                                in errs), errs)

    def test_a_question_answered_in_session_folds(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            log = w.meta / "docs" / "readiness" / ID / "questions.md"
            log.write_text(log.read_text() + IN_SESSION)
            self.assertFalse([e for e in readiness.lint(w.report) if e.startswith(("wrong-next-step",
                                                                                   "promoted-packet-cycle"))])
            errs = prd.lint(w.live)
            self.assertTrue(any(e.startswith("answer-unfolded: readiness Q3") for e in errs), errs)
            m = manifest(w.live)
            m["decisions"].append({"id": "PDC-07", "kind": "scope", "source_stage": "readiness", "q": "Q3"})
            write_manifest(w.live, m)
            self.assertFalse([e for e in prd.lint(w.live) if e.startswith("answer-unfolded")])

    def test_the_fold_applies_each_answered_review_edit(self):
        with tempfile.TemporaryDirectory() as d:
            w = Owner(Path(d))
            self.assertFalse([e for e in prd.lint(w.live) if e.startswith("review-unfolded")])  # edit: none
            w.packet.write_text(w.packet.read_text().replace("- answer: A — the recommendation, accepted",
                                                             "- answer: B — revise the PRD"))
            errs = prd.lint(w.live)
            self.assertTrue(any(e.startswith("review-unfolded: the owner's review Q1") and "the PRD names the gap"
                                in e for e in errs), errs)
            m = manifest(w.live)
            m["decisions"].append({"id": "PDC-08", "kind": "success", "source_stage": "owner", "q": "Q1"})
            write_manifest(w.live, m)
            self.assertFalse([e for e in prd.lint(w.live) if e.startswith("review-unfolded")])


class FrontierAfterMajor(unittest.TestCase):
    def test_after_a_major_judgement_pending_names_write_prd_not_promote(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            w.commit("major")
            pending = next(ln for ln in w.box().splitlines() if ln.startswith("- Pending"))
            self.assertIn("lane: /write-prd,", pending)
            self.assertNotIn("/write-prd promote", pending)

    def test_after_the_return_the_loop_is_candidate_ones_and_the_why_says_returned(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            w.back()
            w.commit("returned")
            fr = frontier.Frontier(w.meta, ID, "initiative").run()
            loop = next(lp for lp in fr["loops"] if lp["node"] == "run-readiness")
            self.assertEqual((loop["stage"], loop["outcome"], loop["author"]), ("candidate-1", None, "write-prd"))
            # the returned candidate 1 goes through the Delphi panel again before its readiness loop
            box = frontier.render(fr)
            self.assertIn("- Loop: /write-prd ↔ /run-readiness candidate-1", box)
            run = next(ln for ln in box.splitlines() if ln.startswith("- Run /run-delphi"))
            self.assertIn("Why: returned: the promoted PRD was judged major — candidate 1 again", run)
            self.assertNotIn("bad-stage", run)
            done = next(ln for ln in box.splitlines() if ln.startswith("- Done"))
            self.assertNotIn("round so far", done)   # no round of the new pass has run yet
            self.assertNotIn("candidate-1 (", done)


if __name__ == "__main__":
    unittest.main()
