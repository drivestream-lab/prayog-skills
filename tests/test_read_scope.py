"""Every lane's read scope admits the skill's own files, the shared references and the contract."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import prayog_manifest as pm  # noqa: E402

LANE = ["docs/prd/{own}/*.md", "docs/readiness/{own}/*"]


class ReadScopeTest(unittest.TestCase):
    def test_skill_files_are_in_scope(self) -> None:
        reads = ["prayog-skills/skills/run-readiness/SKILL.md", "prayog-skills/skills/run-readiness/references/checks.md",
                 "prayog-skills/references/question-message.md", "prayog-skills/workflow.yaml",
                 "docs/prd/INIT-X-001/1.md"]
        self.assertEqual(pm.read_scope(reads, LANE, "INIT-X-001", "run-readiness"), [])

    def test_borrowed_reads_stay_out(self) -> None:
        for r in ("prayog-skills/skills/write-prd/SKILL.md", "prayog-skills/tests/fixtures/x.md",
                  "prayog-skills/scripts/readiness_lint.py", "docs/readiness/INIT-X-999/report.md"):
            with self.subTest(read=r):
                self.assertTrue(pm.read_scope([r], LANE, "INIT-X-001", "run-readiness"))

    def test_without_a_skill_only_the_lane_scope(self) -> None:
        self.assertTrue(pm.read_scope(["prayog-skills/references/question-message.md"], LANE, "INIT-X-001"))

    def test_every_lane_validator_passes_its_skill(self) -> None:
        for name in ("outline_lint", "prd_lint", "readiness_lint", "ground_lint", "spec_lint", "tests_lint",
                     "review_lint"):
            src = (ROOT / "scripts" / f"{name}.py").read_text(encoding="utf-8")
            with self.subTest(validator=name):
                self.assertRegex(src, r"pm\.read_scope\([^\n]*, SKILL(, repo_wide=\w+)?\)", "the validator passes its skill")


if __name__ == "__main__":
    unittest.main()
