"""A reshape carries readiness answers into the outline (walk 5b, R15): the candidate's decision names where the
answer came from (carried_from: "readiness Q<n>"), so readiness counts it as recorded and never sends the
candidate back only to record the same answer a second time."""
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

FX = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2"
ID = "INIT-FX-030"
SCOPE = """
## Q3 — A history of names · round 2, 2 of 2

- question: Do returning visitors get their past names offered?
- scenario: A visitor comes back to the form.
- example: The form offers the last name this device sent.
- recommendation: A — the visitor saves retyping.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Offer the last name | less typing | one stored name |
| **B** | Offer nothing | nothing stored | more typing |

- raiser: product-manager
- blocks: true
- kind: scope-change
- answer: A — Offer the last name
- answered-by: owner
- round: 2
- applies-to: 1, 2
"""


def edit(path: Path, change) -> None:
    text = path.read_text()
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    m = json.loads(block.group(1))
    change(m)
    path.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])


class CarriedFrom(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "ws")
        self.report = self.d / "ws" / "docs" / "readiness" / ID / "report.md"
        log = self.report.with_name("questions.md")
        log.write_text(log.read_text() + SCOPE)

    def tearDown(self):
        shutil.rmtree(self.d)

    def carry(self, carried_from):
        """Both candidates hold the scope answer as an outline decision (the reshape carried it in)."""
        for n in (1, 2):
            edit(self.d / "ws" / "docs" / "prd" / ID / f"{n}.md", lambda m: next(
                d for d in m["decisions"] if d["id"] == "PDC-92").__setitem__("carried_from", carried_from))

    def lint(self):
        return readiness_lint.lint(self.report)

    def test_an_unrecorded_root_answer_sends_the_candidate_back(self):
        """The guard stays: a scope answer in no candidate is still a revise."""
        self.assertTrue(any("the facts require revise" in e for e in self.lint()), self.lint())

    def test_a_readiness_answer_carried_through_the_outline_counts_as_recorded(self):
        self.carry("readiness Q3")
        self.assertFalse([e for e in self.lint() if "the facts require revise" in e or "carried_from" in e],
                         self.lint())

    def test_carried_from_an_unanswered_question_is_refused(self):
        self.carry("readiness Q7")
        self.assertTrue(any(e.startswith("bad-carried-from: PDC-92 is carried_from readiness Q7") for e in self.lint()),
                        self.lint())

    def test_carried_from_must_name_a_readiness_question(self):
        self.carry("outline Q3")
        self.assertTrue(any(e.startswith("bad-carried-from: PDC-92 carried_from 'outline Q3'") for e in self.lint()),
                        self.lint())


if __name__ == "__main__":
    unittest.main()
