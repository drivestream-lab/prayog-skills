"""UX lane contract, ID prefix aliases (J-nn / OQ-nn), and vendored OSS skill lockfile."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from prayog import manifest as pm  # noqa: E402


class UxLaneTest(unittest.TestCase):
    def test_journey_and_open_question_aliases(self) -> None:
        jrn = pm.id_regex("JRN")
        self.assertIsNotNone(jrn.match("JRN-01"))
        self.assertIsNotNone(jrn.match("J-01"))
        self.assertIsNotNone(jrn.match("J-12"))
        self.assertIsNone(jrn.match("J-1"))
        self.assertIsNone(jrn.match("X-01"))

        opq = pm.id_regex("OPQ")
        self.assertIsNotNone(opq.match("OPQ-01"))
        self.assertIsNotNone(opq.match("OQ-01"))
        self.assertIsNotNone(opq.match("OQ-15"))
        self.assertIsNone(opq.match("OQ-1"))
        self.assertIsNone(opq.match("Q-01"))

    def test_community_ux_skills_compliance_and_licenses(self) -> None:
        import prove_community  # noqa: E402
        import yaml  # noqa: E402

        # All third-party UX skills live under skills/community/ (no skills/_vendor/)
        self.assertFalse((ROOT / "skills" / "_vendor").exists(), "skills/_vendor must not exist")

        # prove_community must pass cleanly with zero errors
        self.assertEqual(prove_community.prove(ROOT), [])

        reg = yaml.safe_load((ROOT / "skills" / "community" / "registry.yaml").read_text(encoding="utf-8"))
        allow = set(reg["license_allow"])
        by_name = {e["name"]: e for e in reg["skills"]}

        expected_ux_community = [
            "accessibility-audit",
            "accessibility-precheck",
            "design-discovery",
            "design-review",
            "discovery-research-synthesis",
            "failure-path-audit",
            "field-study-planner",
            "heuristic-eval",
            "heuristic-evaluation",
            "impeccable",
            "inclusive-personas",
            "information-architecture",
            "journey-mapping",
            "representative-task-writer",
            "research-planning",
            "state-model",
            "synthetic-user-testing",
            "synthetic-users",
            "usability-moderation",
            "usability-test-analysis",
            "usability-test-plan",
            "usability-testing",
            "ux-research",
            "wireframe-critic",
        ]
        for name in expected_ux_community:
            self.assertIn(name, by_name, f"missing UX community skill {name}")
            entry = by_name[name]
            self.assertIn(entry["upstream"]["license"], allow)
            self.assertTrue(entry["review"]["gate_neutral"])

        # Strict licensing rules: figma, ghaida/intent (CC0), accesslint (no LICENSE) must never be vendored
        for entry in reg["skills"]:
            repo = entry["upstream"]["repo"].lower()
            self.assertNotIn("figma", repo, f"figma must not be vendored: {repo}")
            self.assertNotEqual(repo, "ghaida/intent", "CC0-1.0 ghaida/intent must not be vendored")
            self.assertNotEqual(repo, "accesslint/skills", "unlicensed accesslint/skills must not be vendored")

        # Our original Figma-first replacement reference exists
        craft_ref = ROOT / "skills" / "build-lofi-wireframe" / "references" / "wireframe-and-flow-craft.md"
        self.assertTrue(craft_ref.is_file(), "wireframe-and-flow-craft.md must exist")

    def _skill(self, name: str) -> str:
        return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")

    def test_ux_intake_figma_journey_and_gaps_rules(self) -> None:
        text = self._skill("write-ux-brief")
        self.assertIn("Customer Journey Flowcharts", text)
        self.assertIn("before final UX design", text)
        self.assertIn("Gaps & Assumptions", text)
        self.assertIn("red annotation note", text)

    def test_lofi_wireframe_figma_artefact_rules(self) -> None:
        text = self._skill("build-lofi-wireframe")
        for needle in (
            "Customer Journey Flowcharts",
            "before final UX design",
            "directly in this Figma file, not only in",
            "red annotation note",
            "#D32F2F",
            "#B71C1C",
            "Permitted",
            "Gaps & Assumptions",
            "one unified Figma page",
            "End-to-End Persona Flow Review Gate",
            "100% reachability",
            "zero dead ends",
            "zero broken links",
            "Only red open-issue annotation notes are exempt",
        ):
            self.assertIn(needle, text, needle)

    def test_review_ux_figma_artefact_gate(self) -> None:
        text = self._skill("review-ux")
        checklist = (ROOT / "skills" / "review-ux" / "references" / "ux-review-checklist.md").read_text(encoding="utf-8")
        self.assertIn("Figma artefact gate", text)
        self.assertNotIn("C01" + chr(96) + "–" + chr(96) + "C30", text)
        for row in ("C31", "C32", "C33", "C34", "C35"):
            self.assertIn(f"| {row} |", checklist, row)
        self.assertIn("exempt", checklist)
        self.assertIn("Gaps & Assumptions", checklist)
        self.assertIn("End-to-End Persona Flow Review Gate", checklist)

    def test_feedback_synthesis_updates_figma_gaps(self) -> None:
        text = self._skill("distill-ux-feedback")
        self.assertIn("Gaps & Assumptions", text)
        self.assertIn("red open-issue notes", text)


    def test_ux_final_report_contract_and_schema(self) -> None:
        import json
        lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
        art = lock["artifacts"]["ux-final-report"]
        self.assertEqual(art["path"], "docs/reports/{id}-UX-{report_name}-{version}.md")
        self.assertEqual(art["lifecycle"], "walk-time")
        self.assertEqual(art["drop-at"], "closure")
        self.assertIn("ux-final-report", lock["skills"]["distill-ux-feedback"].get("produces", []))
        schema = (ROOT / "skills" / "distill-ux-feedback" / "references" / "ux-final-report-schema.md").read_text(encoding="utf-8")
        self.assertIn("docs/reports/{id}-UX-{report_name}-{version}.md", schema)
        for section in (
            "## status-signoff",
            "## input-hashes",
            "## figma-links",
            "## completed-flows",
            "## open-issues",
            "## gaps",
            "## handoff-envelope",
            "## manifest",
            "## handoff",
        ):
            self.assertIn(section, schema, section)
        for needle in ("sha256", "fileKey", "Customer Journey Flowcharts", "Gaps & Assumptions", "version_id", "End-to-End Persona Flow Review Gate"):
            self.assertIn(needle, schema, needle)
        vr = (ROOT / "skills" / "distill-ux-feedback" / "references" / "validation-report-schema.md").read_text(encoding="utf-8")
        self.assertIn("ux-final-report-schema.md", vr)

    def test_distill_writes_ux_final_report(self) -> None:
        text = self._skill("distill-ux-feedback")
        self.assertIn("docs/reports/{id}-UX-{report_name}-{version}.md", text)
        self.assertIn("ux-final-report-schema.md", text)
        for needle in ("status-signoff", "input-hashes", "figma-links", "completed-flows", "open-issues", "gaps", "handoff-envelope"):
            self.assertIn(needle, text, needle)

    def test_review_ux_checks_final_report_c36(self) -> None:
        text = self._skill("review-ux")
        checklist = (ROOT / "skills" / "review-ux" / "references" / "ux-review-checklist.md").read_text(encoding="utf-8")
        self.assertIn("| C36 |", checklist)
        self.assertIn("docs/reports/{id}-UX-{report_name}-{version}.md", checklist)
        self.assertNotIn("UX-Review-{stage}", checklist)
        self.assertIn("## Output — `docs/ux/{id}/review.md`", checklist)
        self.assertIn("C36", text)
        self.assertNotIn("C01-C35", text)
        prov = (ROOT / "docs" / "skill-provenance.yaml").read_text(encoding="utf-8")
        self.assertIn("36-check", prov)


if __name__ == "__main__":
    unittest.main()
