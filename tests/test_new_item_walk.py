"""Step 1.22 H1: a settled order outranks a person's wish."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ORDER = (
    "a later answer of the point's owner; a settled order; a person's words; "
    "the limits; the open findings; the skill's own recommendation"
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class InstructionOrder(unittest.TestCase):
    def test_both_writers_name_the_order_once(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertEqual(text.lower().count(ORDER), 1)
                self.assertNotIn(
                    "a person's words, then the limits, then the open findings",
                    text.lower(),
                )
                later = text.lower().index("later answer of the point's owner")
                settled = text.lower().index("a settled order", later)
                person = text.lower().index("a person's words", settled)
                limits = text.lower().index("the limits", person)
                findings = text.lower().index("the open findings", limits)
                rec = text.lower().index("the skill's own recommendation", findings)
                self.assertLess(later, settled)
                self.assertLess(settled, person)
                self.assertLess(person, limits)
                self.assertLess(limits, findings)
                self.assertLess(findings, rec)


if __name__ == "__main__":
    unittest.main()
