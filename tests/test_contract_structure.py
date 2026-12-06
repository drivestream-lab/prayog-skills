"""The contract's programme structure (branches, repo layout, reviewers, rulesets) is checked."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import prove_contract  # noqa: E402

CONTRACT = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8"))
WORKFLOW = yaml.safe_load((ROOT / "workflow.yaml").read_text(encoding="utf-8"))


def errors_for(mutate) -> list[str]:
    c = copy.deepcopy(CONTRACT)
    mutate(c)
    errs: list[str] = []
    prove_contract.prove_lanes(c, WORKFLOW, errs)
    return errs


class ContractStructureTest(unittest.TestCase):
    def test_the_contract_passes(self) -> None:
        self.assertEqual(errors_for(lambda c: None), [])

    def test_bad_structures_fail(self) -> None:
        cases = {
            "merge into a branch role": lambda c: c["merge_gates"]["prd"].update(merge="meta-into-develop"),
            "catch-all is advisory only": lambda c: c["github"]["reviewers"]["meta"].append(
                {"path": "*", "decider": "intent-decider", "mode": "blocking"}),
            "is not a decider": lambda c: c["github"]["reviewers"]["service"].__setitem__(
                0, {"path": "docs/spec/", "decider": "tech-lead", "mode": "blocking"}),
            "is no artifact's home": lambda c: c["repo_layout"]["meta"]["folders"].append("docs/spec"),
            "covers every repo role": lambda c: c["github"]["reviewers"].pop("infra"),
            "needs required_approvals": lambda c: c["github"]["rulesets"]["github"].pop("required_approvals"),
        }
        for want, mutate in cases.items():
            with self.subTest(case=want):
                self.assertTrue(any(want in e for e in errors_for(mutate)), errors_for(mutate))


if __name__ == "__main__":
    unittest.main()
