"""The contract's programme structure (branches, gates, kind flows, task gates, labels, rulesets) is checked."""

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
    prove_contract.prove_contract(c, errs)
    prove_contract.prove_lanes(c, WORKFLOW, errs)
    return errs


class ContractStructureTest(unittest.TestCase):
    def test_the_contract_passes(self) -> None:
        self.assertEqual(errors_for(lambda c: None), [])

    def test_bad_structures_fail(self) -> None:
        cases = {
            "{from: a branch kind, into: a branch role}": lambda c: c["gates"]["prd"].update(
                merge={"from": "work", "into": "develop"}),
            "does not accept": lambda c: c["gates"]["integrate"]["merge"].update({"from": "task"}),
            "not a branch kind": lambda c: c["branches"]["roles"]["feature"]["accepts"].append("wave"),
            "is not a decider": lambda c: c["gates"]["integrate"].update(decider="tech-lead"),
            "kind_flows covers every kind": lambda c: c["kind_flows"].pop("bug"),
            "levels are cumulative": lambda c: c["task_gates"]["levels"]["code-owner"].update(needs=["approval"]),
            "neither a gate id": lambda c: c["artifacts"]["spec"].update({"drop-at": "last-wave"}),
            "only a source carries": lambda c: c["github"]["labels"][0].update(cleared_by="policy"),
            "an escalation is asked always": lambda c: c["decision_kinds"]["spec-change"].update(mention="tech-lead"),
            "board.tickets are item, wave and task": lambda c: c["board"]["tickets"].pop("task"),
            "names its scope and default": lambda c: c["governance"]["autonomy"].pop("default"),
            "a closeout PR never follows task rules": lambda c: c["wave_signoff"]["closeout_pr"]["none"].update(
                needs=["required-checks", "approval"]),
            "policy-review applies to task PRs only": lambda c: c["github"]["policy_checks"]["policy-review"].update(
                applies_to=["task", "closeout"]),
            "never pull_request": lambda c: c["github"]["workflows"]["policy"]["triggers"].update(pull_request=["opened"]),
            "removes task/verified itself": lambda c: c["github"]["workflows"]["policy"].pop("removes_on_synchronize"),
            "accepts an attestation only": lambda c: c["records"]["attestation"]["accept"].remove("unedited"),
            "policy-audit is required": lambda c: c["github"]["rulesets"]["roles"]["integration"]["checks"].remove("policy-audit"),
            "guarded path": lambda c: c["task_gates"].pop("guarded_paths"),
            "bypass and repo_visibility": lambda c: c["governance"].pop("bypass"),
            "interview asks it": lambda c: c["governance"]["autonomy"].pop("interview"),
            "is repo-qualified": lambda c: c["board"]["tickets"]["wave"].update(key="{id}/W{wave}"),
            "catch-all is advisory only": lambda c: c["github"]["reviewers"]["meta"].append(
                {"path": "*", "decider": "intent-decider", "mode": "blocking"}),
            "is not a decider": lambda c: c["github"]["reviewers"]["service"].__setitem__(
                0, {"path": "docs/spec/", "decider": "tech-lead", "mode": "blocking"}),
            "is no artifact's home": lambda c: c["repo_layout"]["meta"]["folders"].append("docs/spec"),
            "covers every repo role": lambda c: c["github"]["reviewers"].pop("infra"),
            "keeps native approvals off": lambda c: c["github"]["rulesets"]["common"].update(required_approvals=1),
            "checks are generated policy checks": lambda c: c["github"]["rulesets"]["roles"]["feature"]["checks"]
            .append("mandate/gate-decision"),
            "one entry per branch role": lambda c: c["github"]["rulesets"]["roles"].pop("feature"),
            # the integrate branch (#167): only it merges into integration, containing the feature tip
            "does not accept feature": lambda c: c["gates"]["integrate"]["merge"].update({"from": "feature"}),
            "branches.integrate names": lambda c: c["branches"].update(integrate="integrate/{id}"),
            "applies_to is the gate's merge.from": lambda c: c["gates"]["integrate"]["contains"].update(applies_to="task"),
            "declares rule, branch": lambda c: c["gates"]["integrate"]["contains"].pop("refuses"),
            "<code>: <message": lambda c: c["gates"]["integrate"]["contains"].update(refuses="no colon here"),
            "does not merge itself": lambda c: c["gates"]["integrate"]["deletes_after_merge"].append("task"),
            "merges and goes away": lambda c: c["branches"]["delete_on_merge"].append("feature"),
        }
        for want, mutate in cases.items():
            with self.subTest(case=want):
                self.assertTrue(any(want in e for e in errors_for(mutate)), errors_for(mutate))



# records fields every validator has required since before stamp.since existed: a field added to a record
# after these declares its since-version as stamp.since `<record>.<field>` (#172 PB-J1), so a skill bump
# warns on an artifact stamped before it instead of failing an in-flight item
RECORD_FIELDS_BEFORE_SINCE = {
    "attestation": ["item", "kind", "gate", "repo", "pull-request", "head", "facts-head", "digest-algorithm",
                    "digests", "artifact-paths", "upstream-heads", "stamp"],
    "brief": ["question", "options", "recommendation", "evidence", "untrusted-marked"],
    "question": ["question", "scenario", "example", "recommendation", "options", "raiser", "blocks", "answer",
                 "answered-by", "round", "applies-to", "kind"],
    "deployment": ["commit", "environment", "started-at", "finished-at", "result"],
    "incident": ["detected-at", "restored-at", "severity", "caused-by"],
    "task-context": ["prd-sections", "spec-sections", "adrs", "code-paths"],
    "learning": ["id", "source-event", "artifact", "skill", "skill-version", "category", "evidence",
                 "human-artifact"],
    "stop": ["item", "step", "finding", "next", "mention", "actor", "actor-type", "at", "status"],
    "task-record": ["task", "cases", "files", "commits", "deviations"],
    "closeout": ["repo", "wave", "reqs", "tasks", "risks"],
    "online-signal": ["skill", "skill-version", "kind", "repo", "model", "first-pass", "fix-rounds",
                      "question-rounds", "stale", "escaped-defect"],
}


class RequiredFieldsSinceTest(unittest.TestCase):
    def test_every_later_required_field_declares_its_since_version(self) -> None:
        since = CONTRACT["stamp"]["since"]
        for record, spec in CONTRACT["records"].items():
            for field in spec.get("fields") or []:
                if field in RECORD_FIELDS_BEFORE_SINCE.get(record, []):
                    continue
                with self.subTest(field=f"{record}.{field}"):
                    self.assertIn(f"{record}.{field}", since,
                                  f"records.{record} gained {field}: declare stamp.since "
                                  f"'{record}.{field}: <the first skill-version whose artifacts carry it>'")


if __name__ == "__main__":
    unittest.main()
