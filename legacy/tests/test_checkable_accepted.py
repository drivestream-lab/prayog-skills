"""An accepted risk is a bet only real use settles (walk 5c, G1b). A fact someone can check before the gate is never
accepted "with the check read before signing": the PM brings the answer (confirmed / refuted, declared on the
party's behalf), or the question waits `open`, answered acting, in the decision packet for /resolve-decisions."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from prayog.rules.papers import prd as prd_lint
from test_ask import BODY, META, run  # noqa: E402

PRD = ROOT / "tests" / "fixtures" / "prd" / "bad" / "carried-without-plan" / "INIT-FX-010"
ASM = BODY.replace("**Decision:** scope", "**Decision:** assumption")


def meta(extra: str, answer: str = "A") -> str:
    return META.format(answer=answer).replace(f"answer: {answer}", f"{extra}\nanswer: {answer}")


class QuestionOffers(unittest.TestCase):
    def record(self, extra: str, answer: str = "A"):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            return run("record", str(log), text=ASM + meta(extra, answer))

    def test_a_fact_someone_can_check_is_never_offered_as_an_accepted_risk(self):
        """Walk 5c Q1: the operations lead's desk log, offered as 'accepted risk, the log is read before the gate'."""
        r = self.record("evidence: none\nasked-to: operations lead\ncloses: A=confirmed, B=accepted-risk")
        self.assertIn("checkable-accepted: Q1 is asked to operations lead", r.stdout)

    def test_a_bet_only_release_settles_may_be_accepted(self):
        r = self.record("evidence: assumed\ncloses: A=accepted-risk, B=refuted")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_open_is_the_owner_bringing_the_answer_never_a_policy(self):
        """Walk 5c: the PM said 'I'll bring legal's answer' — that is the owner's answer, `open`, not acting."""
        r = self.record("evidence: none\nasked-to: legal\ncloses: A=confirmed, B=refuted, C=open\nanswered-by: owner", "C")
        self.assertEqual(r.returncode, 0, r.stdout)
        r = self.record("evidence: none\nasked-to: legal\ncloses: A=confirmed, B=refuted, C=open\nanswered-by: policy", "C")
        self.assertIn("unrecorded-policy: Q1", r.stdout)   # an owner decision is never a policy's


class PaperCloses(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(PRD, self.d / "INIT-FX-010")
        self.prd = self.d / "INIT-FX-010" / "1.md"

    def tearDown(self):
        shutil.rmtree(self.d)

    def accept(self, **fields):
        text = self.prd.read_text()
        block = re.search(r"```json\n(.*?)\n```", text, re.S)
        m = json.loads(block.group(1))
        a = next(x for x in m["assumptions"] if x["id"] == "ASM-01")
        a.update({"status": "accepted-risk", "status_note": "the PM goes on knowingly", "kind": "bet", **fields})
        m["callouts"] = [{"source": "assumption", "ref": "ASM-01", "what": "may be false",
                          "effect": "the work stops at the threshold", "accepted_by": "product-manager"}]
        self.prd.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])
        return [e for e in prd_lint.lint(self.prd) if "ASM-01" in e]

    def test_an_accepted_risk_checkable_before_release_is_refused(self):
        errs = self.accept(confirm_by={"who": "operations lead", "stage": "readiness"},
                           shown_false_by="over 50% of waits had no free driver")
        self.assertTrue(any(e.startswith("checkable-accepted: ASM-01 is accepted-risk with confirm_by.stage 'readiness'")
                            for e in errs), errs)

    def test_an_accepted_risk_names_the_measure_that_will_show_it_false(self):
        errs = self.accept(confirm_by={"who": "product-manager", "stage": "release"})
        self.assertTrue(any("and no shown_false_by" in e for e in errs), errs)

    def test_only_a_bet_is_accepted_as_a_risk(self):
        errs = self.accept(kind="fact", confirm_by={"who": "product-manager", "stage": "release"},
                           shown_false_by="dispatchers change over 20% of allocations in the first 2 weeks")
        self.assertTrue(any(e.startswith("unsettled-fact-accepted: ASM-01 is a fact accepted as a risk") for e in errs),
                        errs)

    def test_release_waits_only_for_a_bet(self):
        errs = self.accept(kind="code", confirm_by={"who": "product-manager", "stage": "release"},
                           shown_false_by="dispatchers change over 20% of allocations in the first 2 weeks")
        self.assertTrue(any(e.startswith("release-not-bet: ASM-01 waits for release, but it is a code") for e in errs),
                        errs)

    def test_a_bet_only_release_settles_is_accepted(self):
        errs = self.accept(confirm_by={"who": "product-manager", "stage": "release"},
                           shown_false_by="dispatchers change over 20% of allocations in the first 2 weeks")
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
