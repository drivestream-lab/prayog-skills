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
            "gates.task: upstream is derived from its steps' consumes": lambda c: c["gates"]["task"].update(
                upstream="plan"),
            "cumulative declared labels": lambda c: c["task_gates"]["levels"]["reviewed"].update(labels=["wave/accepted"]),
            "levels reviewed, verified": lambda c: c["task_gates"]["levels"].update(open={"labels": []}),
            "is not a gate id": lambda c: c["artifacts"]["spec"].update({"drop-at": "last-wave"}),
            "app_roles: the app repo roles": lambda c: c["app_roles"].append("solution-design"),
            "role_profiles names the profile of every repo role": lambda c: c["role_profiles"].pop("solution-design"),
            "solution-design: docs/prd is no artifact's home": lambda c: c["repo_layout"]["solution-design"][
                "folders"].append("docs/prd"),
            "team_access.triage.meta": lambda c: c["bindings"]["github"]["team_access"]["triage"].update(
                meta=["no-such-decider"]),
            "routes into the pm lane (write-prd)": lambda c: c["steps"]["review-spec"]["outcomes"].update(
                product="write-prd"),
            "superseded_drop_at: 'grounding' is not a gate id": lambda c: c["item_id"].update(
                superseded_drop_at=["prd", "grounding"]),
            "a description of at most 100": lambda c: c["bindings"]["github"]["labels"][0].update(
                description="x" * 101),
            "a name of at most 50": lambda c: c["bindings"]["github"]["labels"][0].update(name="x" * 51),
            "is not the generated check": lambda c: c["bindings"]["github"]["labels"][0].update(cleared_by="policy"),
            "set_by: non-author": lambda c: next(x for x in c["bindings"]["github"]["labels"]
                                                 if x["name"] == "task/verified").update(set_by="anyone"),
            "an escalation is asked always": lambda c: c["decision_kinds"]["spec-change"].update(mention="tech-lead"),
            "board.tickets are the tree item → repo → contract / wave → task":
                lambda c: c["board"]["tickets"]["wave"].update(parent="item"),
            "a repo ticket per impact-map repo": lambda c: c["board"]["tickets"]["repo"].update(source="plan"),
            "linked to its contract pull request": lambda c: c["board"]["tickets"]["contract"].pop("link"),
            "the signed plan orders the waves": lambda c: c["board"]["tickets"]["wave"].pop("order"),
            "board.fields fill": lambda c: c["board"]["fields"].pop("Order"),
            "board.fields.Context: a single_select with options": lambda c: c["board"]["fields"]["Context"].update(
                options=["given", "missing"]),
            "a GitHub close reason": lambda c: c["board"]["close_reasons"].update(stopped="wontfix"),
            "blocked by the contracts it needs": lambda c: c["board"]["tickets"]["wave"].pop("refs"),
            "a planned task a builder may claim": lambda c: c["board"]["tickets"]["task"]["ready"].update(to="done"),
            "only the release role names required_reviewers": lambda c: c["bindings"]["github"]["rulesets"]["roles"][
                "integration"].update(required_reviewers=[{"decider": "design-decider", "files": ["*"], "approvals": 1}]),
            "the release decider's team approves every file": lambda c: c["bindings"]["github"]["rulesets"]["roles"][
                "release"].pop("required_reviewers"),
            "the design decider signs the integrate gate": lambda c: c["kind_flows"]["bug"].update(
                integrate_decider="release-decider"),
            "done when its repo's integrate pull request merges":
                lambda c: c["board"]["derive"]["repo"].update(closure="done"),
            "names its scope and default": lambda c: c["governance"]["autonomy"].pop("default"),
            "a closeout PR never follows task rules": lambda c: c["wave_signoff"]["closeout_pr"]["none"].update(
                needs=["required-checks", "approval"]),
            "pull_request_target only": lambda c: c["bindings"]["github"]["workflow"]["triggers"].update(pull_request=["opened"]),
            "never checks out pull request code": lambda c: c["bindings"]["github"]["workflow"].update(checks_out_pr_code=True),
            "removes task/verified on every push": lambda c: c["bindings"]["github"]["check"].update(removes_on_push=[]),
            "posted by github-actions[bot]": lambda c: c["bindings"]["github"]["check"].update(posted_by="a-person"),
            "the one check prayog": lambda c: c["bindings"]["github"]["check"]["rules"].remove("hold"),
            "is the one check [prayog]": lambda c: c["bindings"]["github"]["rulesets"]["roles"]["integration"]["checks"]
            .append("policy-audit"),
            "change only through a harness pull request": lambda c: c.update(harness_paths=[".github/"]),
            "label_setter": lambda c: c["independence"].pop("label_setter"),
            "no bypass, verifiers or self-sign": lambda c: c["governance"].update(bypass={"scope": "programme", "default": []}),
            "no workflow approves": lambda c: c["bindings"]["github"]["workflow_permissions"].update(
                can_approve_pull_request_reviews=True),
            "approving team needs (push)": lambda c: c["bindings"]["github"]["team_access"].update(permission="pull"),
            "globs for all repos": lambda c: c["bindings"]["github"]["owned"].pop("all"),
            "one route": lambda c: c["gates"]["closure"]["merge"].update({"from": "work"}),  # closure's own branch kind
            "a gate names no check and no labels": lambda c: c["gates"]["prd"].update(labels=True),
            "authorize says who drives a lane": lambda c: c["autonomy"].update(default={"review": "human"}),
            "interview asks it": lambda c: c["governance"]["autonomy"].pop("interview"),
            "is repo-qualified": lambda c: c["board"]["tickets"]["wave"].update(key="{id}/W{wave}"),
            "each line is {path, decider}": lambda c: c["bindings"]["github"]["code_owners"]["meta"].append(
                {"path": "*", "decider": "intent-decider", "mode": "blocking"}),
            "with a decider": lambda c: c["bindings"]["github"]["code_owners"]["service"].__setitem__(
                0, {"path": "src/", "decider": "tech-lead"}),
            "is no artifact's home": lambda c: c["repo_layout"]["meta"]["folders"].append("docs/spec"),
            "covers every repo role": lambda c: c["bindings"]["github"]["code_owners"].pop("infra"),
            "one approval by someone other than the author and last pusher": lambda c: c["bindings"]["github"]["rulesets"]
            ["common"].update(require_last_push_approval=False),
            "no bypass": lambda c: c["bindings"]["github"]["rulesets"]["common"].update(bypass=[{"type": "team"}]),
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
