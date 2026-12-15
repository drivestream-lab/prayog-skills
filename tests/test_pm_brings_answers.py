"""The PM brings every outside party's answer before the gate (walk 5b, G1). `carried` is only a fact a delivery
role checks in the lane it is carried to; legal's, security's or operations' answer is never carried "as a
planned check" — the PM declares it on their behalf (evidence: declared, declared_by) at /resolve-decisions."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import prd_lint  # noqa: E402

FX = ROOT / "tests" / "fixtures" / "prd" / "bad" / "carried-without-plan" / "INIT-FX-010"


class PmBringsAnswers(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "INIT-FX-010")
        self.prd = self.d / "INIT-FX-010" / "1.md"

    def tearDown(self):
        shutil.rmtree(self.d)

    def asm(self, **fields):
        """ASM-01 with a full plan (if_false, callout) and the given fields."""
        text = self.prd.read_text()
        block = re.search(r"```json\n(.*?)\n```", text, re.S)
        m = json.loads(block.group(1))
        a = next(x for x in m["assumptions"] if x["id"] == "ASM-01")
        a["if_false"] = "the shape is reopened before build"
        a.update(fields)
        m["callouts"] = [{"source": "assumption", "ref": "ASM-01", "what": "checked downstream",
                          "effect": "the shape is reopened if false", "accepted_by": "product-manager"}]
        self.prd.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])
        return [e for e in prd_lint.lint(self.prd) if "ASM-01" in e]

    def test_a_fact_a_delivery_role_checks_downstream_may_be_carried(self):
        self.assertEqual(self.asm(confirm_by={"who": "Platform engineer", "stage": "grounding"}), [])
        self.assertEqual(self.asm(confirm_by={"who": "the tech lead of sapota-rides", "stage": "spike"}), [])

    def test_an_outside_partys_answer_is_never_carried(self):
        for who in ("operations lead", "legal", "security team", "product-manager"):
            errs = self.asm(confirm_by={"who": who, "stage": "spike"})
            self.assertTrue(any(e.startswith(f"carried-to-outside-party: ASM-01 is carried to {who!r}")
                                for e in errs), (who, errs))

    def test_the_pm_declares_it_on_the_partys_behalf_instead(self):
        errs = self.asm(confirm_by={"who": "legal", "stage": "spike"}, status="confirmed", evidence="declared",
                        declared_by="legal", status_note="the PM declared it for legal at /resolve-decisions")
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
