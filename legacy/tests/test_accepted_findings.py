"""A finding its owner knowingly accepts is recorded as accepted, never as a pass or an override: an assumption is
`refuted` or `accepted-risk`; a judge's row is `ACCEPTED`, rests on the owner's own answer, and is copied into the
signed paper's callouts so it outlives the review the gate drops."""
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

from prayog import manifest as pm
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import readiness as readiness_lint

ID = "INIT-XXX-001"
QLOG = """# Plan questions

## Q4 — shop-web switches Cancel on before shop-orders is live · round 1, 1 of 1
- question: P3 fails: shop-web W2 turns Cancel on before shop-orders W1 is live. Accept, fix or stop?
- kind: plan-order
- raiser: review-plan
- blocks: true
- answer: accept — the flag stays off in production until shop-orders W1 deploys
- answered-by: {by}
"""


def set_manifest(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")


class AcceptedRow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.plan = self.repo / "docs" / "plan" / f"{ID}.md"
        self.plan.parent.mkdir(parents=True)
        self.review = self.plan.parent / f"{ID}-review.md"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, by: str = "owner", copied: bool = True, question: str = "Q4") -> list[str]:
        callouts = [{"source": "review-plan", "ref": "P3", "what": "Cancel shows before the provider is live",
                     "effect": "the flag stays off until shop-orders W1 deploys", "accepted_by": "ravi"}]
        self.plan.write_text("# Plan\n\n… shop-web W2: TSK-W2-01 turns cancel_enabled on\n\n## manifest\n```json\n" + json.dumps({"item": ID, "callouts": callouts if copied
                                                                             else []}) + "\n```\n", encoding="utf-8")
        q = self.repo / pm.contract()["artifacts"]["plan-questions"]["path"].replace("{id}", ID)
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(QLOG.format(by=by), encoding="utf-8")
        m = {"item": ID, "sources": [{"artifact": "plan", "path": f"docs/plan/{ID}.md"}],
             "rows": [{"id": f"P{i}", "verdict": "PASS", "quote": "…"} for i in (1, 2, 4, 5, 6)]
             + [{"id": "P3", "verdict": "ACCEPTED", "quote": "shop-web W2: TSK-W2-01 turns cancel_enabled on",
                 "question": question, "reason": "the flag stays off in production until shop-orders W1 deploys"}]}
        return pm.judge_rows(m, ("P1", "P2", "P3", "P4", "P5", "P6"), self.review, "plan", "review-plan")[1]

    def test_an_accepted_row_on_the_owners_answer_copied_into_the_paper_is_clean(self):
        self.assertEqual(self.write(), [])

    def test_an_accepted_row_needs_an_answered_question(self):
        self.assertTrue(any(e.startswith("unanswered-acceptance") for e in self.write(question="Q9")))

    def test_only_its_owner_accepts_in_person(self):
        self.assertTrue(any(e.startswith("policy-answered-acceptance") for e in self.write(by="policy")))

    def test_the_acceptance_is_copied_into_the_signed_paper(self):
        self.assertTrue(any(e.startswith("uncopied-acceptance") for e in self.write(copied=False)))


class AssumptionStatus(unittest.TestCase):
    def lint_with(self, change, fixture="tests/fixtures/prd/INIT-FX-010/1.md") -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            src = ROOT / fixture
            dst = Path(d) / src.relative_to(ROOT)
            shutil.copytree(src.parent, dst.parent)
            set_manifest(dst, change)
            return prd_lint.lint(dst)

    def test_a_refuted_kill_assumption_sends_the_prd_to_reshape(self):
        def refute(doc):
            doc["assumptions"][0].update(status="refuted", status_note="analytics: 3% cancel within 10 minutes")
        self.assertTrue(any(e.startswith("refuted-kill-assumption") for e in self.lint_with(refute)))

    def test_an_accepted_risk_is_named_in_the_callouts(self):
        def accept(doc, copied=False):
            doc["assumptions"][0].update(kills_shape=False, status="accepted-risk",
                                         status_note="launch volume is low; alert at 70%")
            doc["callouts"] = [{"source": "assumption", "ref": doc["assumptions"][0]["id"], "what": "unproven",
                                "effect": "alert at 70%", "accepted_by": "lena"}] if copied else []
        self.assertTrue(any(e.startswith("uncalled-risk") for e in self.lint_with(accept)))
        self.assertFalse(any(e.startswith("uncalled-risk") for e in self.lint_with(lambda d: accept(d, True))))


class ReadinessRoutesARefutedKillToReshape(unittest.TestCase):
    def test_the_judge_must_say_reshape(self):
        with tempfile.TemporaryDirectory() as d:
            base = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2"
            shutil.copytree(base, Path(d) / "repo")
            cands = sorted((Path(d) / "repo" / "docs" / "prd" / "INIT-FX-030").glob("*.md"))
            set_manifest(cands[-1], lambda doc: doc["assumptions"][0].update(
                status="refuted", status_note="the evidence shows it false"))
            report = Path(d) / "repo" / "docs" / "readiness" / "INIT-FX-030" / "report.md"
            errs = readiness_lint.lint(report)
            self.assertTrue(any("wrong-next-step" in e and "reshape" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
