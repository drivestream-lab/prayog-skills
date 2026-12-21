"""The contract's programme structure (branches, gates, kind flows, task gates, labels, rulesets) is checked."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import prove_contract  # noqa: E402

CONTRACT = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8"))
WORKFLOW = yaml.safe_load((ROOT / "workflow.yaml").read_text(encoding="utf-8"))


def errors_for(mutate) -> list[str]:
    c = copy.deepcopy(CONTRACT)
    mutate(c)
    errs: list[str] = []
    prove_contract.prove_contract(c, errs)
    prove_contract.prove_lanes(c, WORKFLOW, errs)
    return errs


class ContractStructureTest(unittest.TestCase):
    def test_produces_is_declared_on_the_contract_step_only(self) -> None:
        wf = copy.deepcopy(WORKFLOW)
        wf["kinds"]["chore"]["graph"][0]["produces"] = ["intake-local"]
        errs: list[str] = []
        prove_contract.prove_lanes(copy.deepcopy(CONTRACT), wf, errs)
        self.assertTrue(any("declares produces in workflow.yaml" in e for e in errs), errs)

    def test_the_contract_passes(self) -> None:
        self.assertEqual(errors_for(lambda c: None), [])

    def test_bad_structures_fail(self) -> None:
        cases = {
            "steps.run-readiness.stages names ['candidate-1', 'candidate-2']; the kind graphs run run-readiness in "
            "stages ['candidate-1', 'candidate-2', 'promoted']": lambda c: c["steps"]["run-readiness"]["stages"].pop(
                "promoted"),
            "steps.run-readiness.stages.promoted: outcome pass leads to 'nowhere', which is not a step":
                lambda c: c["steps"]["run-readiness"]["stages"]["promoted"].update({"pass": "nowhere"}),
            "steps.run-readiness: outcome reshape is declared in outcomes and in stages.candidate-1; one place":
                lambda c: c["steps"]["run-readiness"]["stages"]["candidate-1"].update({"reshape": "write-outline"}),
            "{from: a branch kind, into: a branch role}": lambda c: c["gates"]["prd"].update(
                merge={"from": "work", "into": "develop"}),
            "does not accept": lambda c: c["gates"]["integrate"]["merge"].update({"from": "task"}),
            "not a branch kind": lambda c: c["branches"]["roles"]["feature"]["accepts"].append("wave"),
            "is not a decider": lambda c: c["gates"]["integrate"].update(decider="tech-lead"),
            "kind_flows covers every kind": lambda c: c["kind_flows"].pop("bug"),
            "levels are cumulative": lambda c: c["task_gates"]["levels"]["reviewed"].update(needs=["approval"]),
            "neither a gate id": lambda c: c["artifacts"]["spec"].update({"drop-at": "last-wave"}),
            "routes into the pm lane (write-prd)": lambda c: c["steps"]["review-spec"]["outcomes"].update(
                product="write-prd"),
            "superseded_drop_at: 'grounding' is not a gate id": lambda c: c["item_id"].update(
                superseded_drop_at=["prd", "grounding"]),
            "only a source carries": lambda c: c["bindings"]["github"]["labels"][0].update(cleared_by="policy"),
            "an escalation is asked always": lambda c: c["decision_kinds"]["spec-change"].update(mention="tech-lead"),
            "board.tickets are item, wave and task": lambda c: c["board"]["tickets"].pop("task"),
            "names its scope and default": lambda c: c["governance"]["autonomy"].pop("default"),
            "a closeout PR never follows task rules": lambda c: c["wave_signoff"]["closeout_pr"]["none"].update(
                needs=["required-checks", "approval"]),
            "policy-review applies to task PRs only": lambda c: c["bindings"]["github"]["policy_checks"]["policy-review"].update(
                applies_to=["task", "closeout"]),
            "never pull_request": lambda c: c["bindings"]["github"]["workflows"]["policy"]["triggers"].update(pull_request=["opened"]),
            "removes task/verified itself": lambda c: c["bindings"]["github"]["workflows"]["policy"].pop("removes_on_synchronize"),
            "accepts an attestation only": lambda c: c["records"]["attestation"]["accept"].remove("unedited"),
            "policy-audit is required": lambda c: c["bindings"]["github"]["rulesets"]["roles"]["integration"]["checks"].remove("policy-audit"),
            "guarded path": lambda c: c["task_gates"].pop("guarded_paths"),
            "bypass and repo_visibility": lambda c: c["governance"].pop("bypass"),
            "interview asks it": lambda c: c["governance"]["autonomy"].pop("interview"),
            "is repo-qualified": lambda c: c["board"]["tickets"]["wave"].update(key="{id}/W{wave}"),
            "each line is {path, decider}": lambda c: c["bindings"]["github"]["code_owners"]["meta"].append(
                {"path": "*", "decider": "intent-decider", "mode": "blocking"}),
            "with a decider": lambda c: c["bindings"]["github"]["code_owners"]["service"].__setitem__(
                0, {"path": "src/", "decider": "tech-lead"}),
            "is no artifact's home": lambda c: c["repo_layout"]["meta"]["folders"].append("docs/spec"),
            "covers every repo role": lambda c: c["bindings"]["github"]["code_owners"].pop("infra"),
            "keeps native approvals off": lambda c: c["bindings"]["github"]["rulesets"]["common"].update(required_approvals=1),
            "checks are generated policy checks": lambda c: c["bindings"]["github"]["rulesets"]["roles"]["feature"]["checks"]
            .append("mandate/gate-decision"),
            "one entry per branch role": lambda c: c["bindings"]["github"]["rulesets"]["roles"].pop("feature"),
            # the integrate branch: only it merges into integration, containing the feature tip
            "does not accept feature": lambda c: c["gates"]["integrate"]["merge"].update({"from": "feature"}),
            "branches.integrate names": lambda c: c["branches"].update(integrate="integrate/{id}"),
            "applies_to is the gate's merge.from": lambda c: c["gates"]["integrate"]["contains"].update(applies_to="task"),
            "declares rule, branch": lambda c: c["gates"]["integrate"]["contains"].pop("refuses"),
            "<code>: <message": lambda c: c["gates"]["integrate"]["contains"].update(refuses="no colon here"),
            "does not merge itself": lambda c: c["gates"]["integrate"]["deletes_after_merge"].append("task"),
            "merges and goes away": lambda c: c["branches"]["delete_on_merge"].append("feature"),
            "close-wave is a row judge: its skill cites references/judge-context.md": lambda c: c["steps"]["close-wave"].update(
                validator="papers.plan_review"),
            "close-wave declares a loop: its skill cites escalation.md": lambda c: c["steps"]["close-wave"].update(
                loop={"max-rounds": 5, "on-exhausted": "escalate", "kind": "wave-escalation"}),
            "close-wave declares a loop: its validator": lambda c: c["steps"]["close-wave"].update(
                loop={"max-rounds": 5, "on-exhausted": "escalate", "kind": "wave-escalation"}),
            "close-wave declares a loop: references/escalation.md lists it": lambda c: c["steps"]["close-wave"].update(
                loop={"max-rounds": 5, "on-exhausted": "escalate", "kind": "wave-escalation"}),
        }
        for want, mutate in cases.items():
            with self.subTest(case=want):
                self.assertTrue(any(want in e for e in errors_for(mutate)), errors_for(mutate))



class NoLegacyTest(unittest.TestCase):
    def test_no_rule_is_softened_for_older_artifacts(self) -> None:
        """no since-versions, no canary — every rule applies to every artifact."""
        self.assertNotIn("since", CONTRACT["stamp"])
        self.assertNotIn("canary", CONTRACT)



if __name__ == "__main__":
    unittest.main()
