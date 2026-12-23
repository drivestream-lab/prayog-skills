"""A refuted kill assumption reshapes, unless the PM answered its replacement in the same round (walk 5b, R4):
a scope-change or shape answer with `replaces: ASM-nn` decides the new shape inside the same job, so the
candidate is revised instead of going back to the outline. A budget change always goes back."""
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

FX = ROOT / "tests" / "fixtures" / "readiness" / "bad-kill-refuted-not-reshaped"
ID = "INIT-FX-030"


def replacement(kind: str, replaces: str) -> str:
    return f"""
## Q3 — What replaces browser suggestions? · round 1, 3 of 3

- question: Browsers do not offer past entries (assumption ASM-01 refuted); what does the form offer instead?
- scenario: A returning visitor focuses the field and the browser offers nothing.
- example: The form keeps the last name this device sent and offers it.
- recommendation: A — the same job, one stored name on the device.
- rests-on: ASM-01 is refuted [observed: Q2]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | The form keeps the last name on the device | the job still holds | one stored name |
| **B** | Go back to the outline | a fresh shape | a round lost |

- raiser: product-manager
- blocks: true
- kind: {kind}
- replaces: {replaces}
- answer: A — The form keeps the last name on the device
- answered-by: owner
- round: 1
- applies-to: 1
"""


class RefutedReplaced(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "ws")
        self.report = self.d / "ws" / "docs" / "readiness" / ID / "report.md"
        self.log = self.report.with_name("questions.md")
        self.log.write_text(self.log.read_text().replace("round 1, 1 of 2", "round 1, 1 of 3")
                            .replace("round 1, 2 of 2", "round 1, 2 of 3"))

    def tearDown(self):
        shutil.rmtree(self.d)

    def answer(self, kind="scope-change", replaces="ASM-01"):
        self.log.write_text(self.log.read_text() + replacement(kind, replaces))

    def recommend(self, action, n):
        text = self.report.read_text()
        block = re.search(r"```json\n(.*?)\n```", text, re.S)
        m = json.loads(block.group(1))
        m["recommend"]["action"], m["recommend"]["n"] = action, n
        self.report.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])

    def next_step(self):
        errs = readiness_lint.lint(self.report)
        return errs, [e for e in errs if e.startswith("wrong-next-step")]

    def test_refuted_without_a_replacement_reshapes(self):
        self.recommend("revise", 1)
        _, wrong = self.next_step()
        self.assertTrue(any("the facts require reshape" in e for e in wrong), wrong)

    def test_a_replacement_answered_this_round_revises(self):
        self.answer()
        self.recommend("revise", 1)
        errs, wrong = self.next_step()
        self.assertEqual(wrong, [], errs)
        self.assertFalse([e for e in errs if e.startswith("bad-replaces")], errs)

    def test_a_shape_answer_may_replace_too(self):
        self.answer(kind="shape")
        self.recommend("revise", 1)
        errs, wrong = self.next_step()
        self.assertEqual(wrong, [], errs)

    def test_a_refuted_assumption_that_kills_nothing_keeps_its_replacement_link(self):
        """walk 216 (R49): the root answer's link to a refuted, non-kill assumption was refused and dropped by hand."""
        cand = self.report.parents[2] / "prd" / ID / "1.md"
        cand.write_text(cand.read_text().replace('  "assumptions": [\n', '  "assumptions": [\n    {"id": "ASM-07", '
                        '"evidence": "observed", "kills_shape": false, "confirm_by": {"who": "Platform engineer", '
                        '"stage": "readiness"}, "kind": "fact", "status": "refuted"},\n', 1))
        self.answer(replaces="ASM-07")
        self.recommend("reshape", None)
        errs, _ = self.next_step()
        self.assertFalse([e for e in errs if e.startswith("bad-replaces")], errs)

    def test_replaces_must_name_a_refuted_assumption(self):
        self.answer(replaces="ASM-07")
        self.recommend("reshape", None)
        errs, _ = self.next_step()
        self.assertTrue(any(e.startswith("bad-replaces: Q3 replaces ASM-07") for e in errs), errs)

    def test_an_answer_that_changes_an_outline_decision_reshapes(self):
        """walk 216 (L4): an answer voided the outline's states; the outline kept them and the PRD silently departed."""
        self.answer()
        self.log.write_text(self.log.read_text().replace("- applies-to: 1\n", "- applies-to: 1\n- supersedes: outline Q6\n", 1))
        self.recommend("revise", 1)
        _, wrong = self.next_step()
        self.assertTrue(any("the facts require reshape" in e for e in wrong), wrong)
        outline = self.report.parents[2] / "outline" / f"{ID}.md"
        outline.parent.mkdir(parents=True, exist_ok=True)
        outline.write_text('# Outline\n\n## manifest\n\n```json\n{"questions": [{"id": "Q9", "carried_from": '
                           '"readiness Q1"}]}\n```\n')
        errs, wrong = self.next_step()
        self.assertEqual(wrong, [], errs)

    def test_a_reshape_the_outline_has_since_carried_stands(self):
        """walk 1: once the outline carried the reshaping answer, the committed reshape report failed
        wrong-next-step (the facts now said revise) and NEXT sent the item back to /run-readiness."""
        self.answer()
        self.log.write_text(self.log.read_text().replace("- applies-to: 1\n", "- applies-to: 1\n- supersedes: outline Q6\n", 1))
        self.recommend("reshape", None)
        outline = self.report.parents[2] / "outline" / f"{ID}.md"
        outline.parent.mkdir(parents=True, exist_ok=True)
        outline.write_text('# Outline\n\n## manifest\n\n```json\n{"questions": [{"id": "Q9", "carried_from": '
                           '"readiness Q1"}]}\n```\n')
        errs, wrong = self.next_step()
        self.assertEqual(wrong, [], errs)

    def test_a_budget_answer_never_replaces(self):
        self.answer(kind="budget")
        self.recommend("reshape", None)
        errs, wrong = self.next_step()
        self.assertTrue(any(e.startswith("bad-replaces: Q3 is a 'budget' answer") for e in errs), errs)
        self.assertEqual(wrong, [], errs)   # the refuted kill assumption still reshapes


if __name__ == "__main__":
    unittest.main()
