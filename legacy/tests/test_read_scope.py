"""Every lane's read scope admits the skill's own files, the shared references and the contract."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import manifest as pm

LANE = ["docs/prd/{own}/*.md", "docs/readiness/{own}/*"]


class ReadScopeTest(unittest.TestCase):
    def test_skill_files_are_in_scope(self) -> None:
        reads = ["prayog-skills/skills/run-readiness/SKILL.md", "prayog-skills/skills/run-readiness/references/checks.md",
                 "prayog-skills/references/question-message.md", "prayog-skills/workflow.yaml",
                 "docs/prd/INIT-X-001/1.md"]
        self.assertEqual(pm.read_scope(reads, LANE, "INIT-X-001", "run-readiness"), [])

    def test_borrowed_reads_stay_out(self) -> None:
        for r in ("prayog-skills/skills/write-prd/SKILL.md", "prayog-skills/tests/fixtures/x.md",
                  "prayog-skills/bin/prayog lint readiness", "docs/readiness/INIT-X-999/report.md"):
            with self.subTest(read=r):
                self.assertTrue(pm.read_scope([r], LANE, "INIT-X-001", "run-readiness"))

    def test_the_skill_read_through_a_runtime_link_is_the_same_file(self) -> None:
        """walk 216 (R76): .claude/skills/<skill>/… was refused while prayog-skills/skills/<skill>/… passed."""
        for r in (".claude/skills/run-readiness/SKILL.md", ".cursor/skills/run-readiness/references/checks.md",
                  "prayog-skills/skills/forge/open-pr/SKILL.md"):
            with self.subTest(read=r):
                skill = "open-pr" if "open-pr" in r else "run-readiness"
                self.assertEqual(pm.read_scope([r], LANE, "INIT-X-001", skill), [])
        for r in (".claude/skills/write-prd/SKILL.md", ".claude/settings.json", ".claude/skills/run-readiness"):
            with self.subTest(read=r):
                self.assertTrue(pm.read_scope([r], LANE, "INIT-X-001", "run-readiness"))

    def test_without_a_skill_only_the_lane_scope(self) -> None:
        self.assertTrue(pm.read_scope(["prayog-skills/references/question-message.md"], LANE, "INIT-X-001"))

    def test_every_lane_validator_passes_its_skill(self) -> None:
        for name in ("outline", "prd", "readiness", "evaluate", "ground", "spec", "tests", "spec_review"):
            src = (ROOT / "prayog" / "rules" / "papers" / f"{name}.py").read_text(encoding="utf-8")
            with self.subTest(validator=name):   # prd: the candidate's author (write-prd, or write-prd-red)
                self.assertRegex(src, r"pm\.read_scope\([^\n]*, (SKILL|author)[,)]", "the validator passes its skill")

    def test_the_brief_is_only_the_intake(self) -> None:
        """P1: the business context comes as text in the intake (docs/intake/{id}.md, read as `brief`); a file the
        person points at is never part of the brief (rewalk 216-ctx G12 reversed: no file references anywhere)."""
        from prayog.rules.papers import outline, prd, readiness
        for mod, skill in ((outline, "write-outline"), (prd, "write-prd"), (readiness, "run-readiness")):
            with self.subTest(step=skill):
                self.assertEqual(pm.read_scope(["brief"], mod.READ_SCOPE, "INIT-X-001", skill), [])
                for r in ("brief:CONTEXT.md", "CONTEXT.md", "../notes/CONTEXT.md", "docs/outline/INIT-X-999.md"):
                    self.assertTrue(pm.read_scope([r], mod.READ_SCOPE, "INIT-X-001", skill), r)


if __name__ == "__main__":
    unittest.main()
