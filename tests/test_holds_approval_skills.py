"""W4: the writing skills approve when next lists nothing under holds approval."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
PHRASE = "nothing `next` lists under holds approval is left"


def skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


class HoldsApprovalSkills(unittest.TestCase):
    def test_writers_approve_when_holds_approval_is_empty(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn(PHRASE, text)
                self.assertNotIn("no ask is still open", text)
                self.assertGreaterEqual(text.count(PHRASE), 2)
