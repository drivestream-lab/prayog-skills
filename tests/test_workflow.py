"""The workflow at the pin root: every kind's graph, its skills and their contract nodes."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


ROOT = Path(__file__).parent.parent
DISPATCH_ENUM = frozenset({"manual", "orchestrated"})
V3_SKILLS = {
    "triage-item",
    "write-outline",
    "write-prd",
    "run-delphi",
    "write-prd-red",
    "run-readiness",
    "evaluate-prd",
    "resolve-decisions",
    "ground-solution",
    "write-spec",
    "write-tests",
    "review-spec",
    "resolve-spec",
    "build-task",
    "review-change",
    "close-wave",
    # rc.9 lanes; ux's skills are provisioned (declared, shipped in rc.11)
    "map-impact",
    "write-solution",
    "write-solution-red",
    "review-solution",
    "evaluate-solution",
    "resolve-solution",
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
                own = ROOT / "profiles" / f"{profile}.yaml"   # a role profile (meta-pm, solution-design)
                listed = set(yaml.safe_load(own.read_text())["skills"]) if own.is_file() else self.app_skills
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
                "prd",
                "spec",
                "task",
                "wave",
                "integrate",
                "release",
                "closure",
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

    def test_a_spike_is_an_unknown_kind(self) -> None:
        """The spike kind, its finding paper and its spike-record gate are gone: an item stamped spike is
        refused as an unknown kind."""
        import sys
        sys.path.insert(0, str(ROOT))
        from prayog import manifest as pm
        self.assertNotIn("spike", self.contract["kinds"])
        self.assertNotIn("spike", self.contract["kind_flows"])
        self.assertNotIn("finding", self.contract["artifacts"])
        self.assertNotIn("spike-record", self.contract["gates"])
        with tempfile.TemporaryDirectory() as d:
            prd = Path(d) / "docs" / "prd" / "SPK-TST-001.md"
            prd.parent.mkdir(parents=True)
            prd.write_text("---\nkind: spike\n---\n# SPK-TST-001\n", encoding="utf-8")
            kind, refuse = pm.resolve_kind(Path(d), "SPK-TST-001", None)
            self.assertIsNone(kind)
            self.assertTrue(any("unknown-kind" in r for r in refuse), refuse)
            kind, refuse = pm.resolve_kind(Path(d), "SPK-TST-001", "spike")
            self.assertTrue(any("unknown-kind" in r for r in refuse), refuse)

    def test_the_outline_has_no_gate_of_its_own(self) -> None:
        """The outline is checked at its step, then dropped and signed with the PRD's pull request."""
        self.assertNotIn("outline", self.contract["gates"])
        self.assertNotIn("outline", self.workflow["nodes"])
        self.assertEqual(self.workflow["nodes"]["write-outline"]["outcomes"]["pass"], "write-prd")
        self.assertEqual(self.contract["artifacts"]["outline"]["drop-at"], "prd")
        graph = self.workflow["kinds"]["initiative"]["graph"]
        self.assertFalse([b for b in graph if b.get("block") == "gate" and b.get("id") == "outline"])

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
