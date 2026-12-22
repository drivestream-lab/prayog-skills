"""The workflow at the pin root: every kind's graph, its skills and their contract nodes."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))


ROOT = Path(__file__).parent.parent
DISPATCH_ENUM = frozenset({"manual", "orchestrated"})
V3_SKILLS = {
    "triage-item",
    "write-outline",
    "write-prd",
    "run-readiness",
    "resolve-decisions",
    "ground-prd",
    "write-spec",
    "write-tests",
    "review-spec",
    "build-task",
    "review-change",
    "close-wave",
    "sign-gate",
    "check-stale",
    "review-learnings",
    # rc.9 lanes; ux's skills are provisioned (declared, shipped in rc.11)
    "map-impact",
    "write-solution",
    "review-solution",
    "write-contract",
    "review-contract",
    "plan-build",
    "review-plan",
    "review-wave",
    "correct-course",
    "write-ux-brief",
    "build-lofi-wireframe",
    "plan-ux-validation",
    "distill-ux-feedback",
    "review-ux",
}


class V3WorkflowContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text())
        cls.workflow = yaml.safe_load((ROOT / "workflow.yaml").read_text())
        # rc.9 flow/rules split: the step rules live in the contract's `steps`
        cls.workflow["nodes"] = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text())["steps"]
        cls.meta_skills = set(
            yaml.safe_load((ROOT / "profiles" / "meta-pm.yaml").read_text())["skills"]
        )
        cls.app_skills = set(
            yaml.safe_load((ROOT / "profiles" / "python-backend.yaml").read_text())["skills"]
        )

    def test_pin_root_is_v3(self) -> None:
        self.assertEqual(self.contract["id"], "sdd-delivery")
        self.assertEqual(self.contract["version"], 3)
        self.assertEqual(
            self.workflow["contract"],
            f"{self.contract['id']}/v{self.contract['version']}",
        )

    def test_v3_skill_packages_are_flat(self) -> None:
        nodes = self.workflow["nodes"]
        found = {stage for stage, node in nodes.items() if node.get("type") == "skill"}
        self.assertEqual(found, V3_SKILLS)
        provisioned = {s for s, n in nodes.items() if n.get("status") == "provisioned"}
        for name in sorted(V3_SKILLS - provisioned):
            with self.subTest(skill=name):
                path = ROOT / "skills" / name / "SKILL.md"
                self.assertTrue(path.is_file(), path)
                text = path.read_text(encoding="utf-8")
                self.assertIn(f"name: {name}", text)
                profile = nodes[name]["profile"]
                listed = self.meta_skills if profile == "meta-pm" else self.app_skills
                self.assertIn(name, listed)

    def test_outcomes_target_existing_nodes(self) -> None:
        nodes = self.workflow["nodes"]
        for stage, node in nodes.items():
            for outcome, target in (node.get("outcomes") or {}).items():
                with self.subTest(stage=stage, outcome=outcome):
                    self.assertIn(target, nodes)

    def test_gates_are_first_class(self) -> None:
        nodes = self.workflow["nodes"]
        gates = {stage for stage, node in nodes.items() if node.get("type") == "gate"}
        self.assertEqual(
            gates,
            {
                "outline",
                "prd",
                "spec",
                "task",
                "wave",
                "integrate",
                "release",
                "closure",
                "spike-record",
                "rollout",
                "harness",
                "solution",
                "contract",
                "plan",
                "ux",
            },
        )
        self.assertEqual(gates, set(self.contract["gates"]))
        for stage in gates:
            with self.subTest(stage=stage):
                self.assertIn("decider", self.contract["gates"][stage])
                self.assertEqual(set(nodes[stage]) - {"type", "outcomes", "forge"}, set())

    def test_pr_action_opens_ready_onto_gate(self) -> None:
        nodes = self.workflow["nodes"]
        for banned in ("prd-mark-ready", "spec-mark-ready", "wave-mark-ready"):
            self.assertNotIn(banned, nodes)
        for action, gate in (
            ("prd-pr-action", "prd"),
            ("spec-pr-action", "spec"),
            ("closeout-pr-action", "wave"),
            ("integrate-pr-action", "integrate"),
            ("task-pr-action", "review-change"),
        ):
            with self.subTest(action=action):
                self.assertEqual(nodes[action]["outcomes"]["pass"], gate)
                self.assertEqual(nodes[action]["forge"]["action"], "open_pr")
                self.assertIsNot(nodes[action]["forge"].get("draft"), True)

    def test_every_profile_mounts_skills_on_this_tree_and_the_forge_skills(self) -> None:
        forge = {p.parent.name for p in (ROOT / "skills" / "forge").glob("*/SKILL.md")}
        for prof in sorted((ROOT / "profiles").glob("*.yaml")):
            doc = yaml.safe_load(prof.read_text(encoding="utf-8")) or {}
            self.assertEqual(set(doc) & {"requirements_skills", "development_skills", "forge_skills"}, set(), prof.stem)
            with self.subTest(profile=prof.stem):
                self.assertTrue(forge <= set(doc["skills"]), forge - set(doc["skills"]))
            for skill_id in doc["skills"]:
                with self.subTest(profile=prof.stem, skill=skill_id):
                    self.assertTrue((ROOT / "skills" / skill_id / "SKILL.md").is_file()
                                    or (ROOT / "skills" / "forge" / skill_id / "SKILL.md").is_file(), skill_id)
        for name in sorted(forge):  # a forge skill is a helper: never auto-invoked, and it hands back to the step
            text = (ROOT / "skills" / "forge" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("disable-model-invocation: true", text)
            self.assertIn("## Workflow handoff", text)

    def test_skill_dispatch_is_valid(self) -> None:
        for stage, node in self.workflow["nodes"].items():
            with self.subTest(stage=stage):
                if node.get("type") == "skill":
                    self.assertIn(node.get("dispatch"), DISPATCH_ENUM)
                else:
                    self.assertNotIn("dispatch", node)


if __name__ == "__main__":
    unittest.main()
