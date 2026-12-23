"""/evaluate-prd (papers.evaluate): the only step that compares the candidates readiness handed over; it refuses a
stale candidate, scores every E row, and promotes only on the PM's answer to the promote question."""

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
from prayog.rules.papers import evaluate  # noqa: E402

ID = "INIT-FX-030"
GOOD = ROOT / "tests" / "fixtures" / "evaluate" / "good"
RD = Path("docs") / "readiness" / ID

STALE = """
## Q3 — Where the list is kept · round 3, 1 of 1

- question: Where does candidate 2 keep the recent list?
- scenario: The rival keeps a site-owned list; a second person on the device sees it.
- example: The list lives on the server, per signed-in visitor.
- recommendation: A — per signed-in visitor keeps the shared screen clean.
- rests-on: candidate 2 keeps a list [observed: docs/prd/INIT-FX-030/2.md]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Per signed-in visitor | shared screen clean | sign-in needed |
| **B** | Per device | no sign-in | the second person sees it |

- raiser: product-manager
- blocks: true
- kind: scope
- answer: A — per signed-in visitor
- answered-by: owner
- round: 3
- applies-to: 2
"""


def edit(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")


class Evaluate(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(GOOD, self.d / "repo")
        self.rd = self.d / "repo" / RD
        self.ev = self.rd / "evaluation.md"

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def codes(self) -> list[str]:
        return evaluate.lint(self.ev)

    def test_the_good_evaluation_passes(self) -> None:
        self.assertEqual(self.codes(), [])

    def test_a_stale_candidate_is_refused_and_sent_to_its_author(self) -> None:
        log = self.rd / "questions.md"
        log.write_text(log.read_text(encoding="utf-8").rstrip("\n") + "\n" + STALE, encoding="utf-8")
        errs = self.codes()
        self.assertTrue(any(e.startswith("stale-candidate: candidate 2 — readiness Q3 (scope)")
                            and "write-prd-red folds it" in e for e in errs), errs)

    def test_a_promote_the_pm_was_not_asked_is_refused(self) -> None:
        edit(self.ev, lambda m: m["promote_decision"].update(q="Q1"))   # Q1 is a scope question
        self.assertTrue(any(e.startswith("promote-unasked: promote_decision names 'Q1'") for e in self.codes()))

    def test_waiting_on_the_promote_question_needs_it_open(self) -> None:
        def wait(m):
            m["promote_decision"] = None
            m["handoff"]["outcome"] = "needs-input"
        edit(self.ev, wait)
        self.assertTrue(any(e.startswith("promote-unasked: no promote decision") for e in self.codes()))
        log = self.rd / "questions.md"
        log.write_text(log.read_text(encoding="utf-8").replace(
            "- answer: A — candidate 1, because the shared screen must stay clean\n", ""), encoding="utf-8")
        self.assertEqual(self.codes(), [])

    def test_two_candidates_score_every_row(self) -> None:
        edit(self.ev, lambda m: m.update(rows=[r for r in m["rows"] if r["id"] != "E3"]))
        self.assertIn("missing-row: E3 (two candidates: every E row compares them)", self.codes())

    def test_a_candidate_readiness_did_not_hand_over_is_not_compared(self) -> None:
        edit(self.rd / "report.md", lambda m: m["candidates"][1].update(handover="no"))
        self.assertTrue(any(e.startswith("unready-candidate: candidate 2") for e in self.codes()))

    def test_the_candidates_are_the_files_on_disk(self) -> None:
        edit(self.ev, lambda m: m.update(candidates=[1]))
        self.assertTrue(any(e.startswith("bad-candidates: candidates [1]") for e in self.codes()))


if __name__ == "__main__":
    unittest.main()
