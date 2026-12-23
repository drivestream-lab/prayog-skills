"""The readiness judge's read scope: the item's papers, the contract and references the skill names, and the PRD
schema its checks score against — never another skill's package (walk 216, C36)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm
from prayog.rules.papers import readiness


def scope(reads: list[str]) -> list[str]:
    return pm.read_scope(reads, readiness.READ_SCOPE, "INIT-FX-030", readiness.SKILL)


class ReadScope(unittest.TestCase):
    def test_the_files_the_skill_names_are_in_scope(self):
        self.assertEqual(scope(["docs/prd/INIT-FX-030/1.md", "docs/outline/INIT-FX-030.md",
                                "prayog-skills/delivery-contract.yaml", "prayog-skills/delivery-contract.lock.json",
                                "prayog-skills/references/escalation.md",
                                "prayog-skills/references/question-message.md",
                                "prayog-skills/skills/run-readiness/references/checks.md",
                                "prayog-skills/skills/write-prd/references/prd-schema.md"]), [])

    def test_another_skills_package_is_borrowed(self):
        for read in ("prayog-skills/skills/write-prd/SKILL.md", "prayog-skills/skills/write-outline/SKILL.md",
                     "prayog-skills/tests/test_frontier.py", "docs/readiness/INIT-FX-031/report.md"):
            with self.subTest(read):
                self.assertTrue(scope([read])[0].startswith("borrowed-answer"), read)


if __name__ == "__main__":
    unittest.main()
