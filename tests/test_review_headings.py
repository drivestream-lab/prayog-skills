"""S4: the closing steps of a review stand under a heading for every review."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def skill() -> str:
    return (ROOT / "skills" / "review-paper" / "SKILL.md").read_text(encoding="utf-8")


def heading_of(text: str, needle: str) -> str | None:
    at = text.find(needle)
    if at < 0:
        return None
    before = text[:at]
    heads = [line[3:].strip() for line in before.splitlines() if line.startswith("## ")]
    return heads[-1] if heads else None


class ReviewHeadings(unittest.TestCase):
    def test_the_closing_steps_do_not_stand_under_after_a_settlement(self):
        text = skill()
        self.assertIn("## After a settlement", text)
        self.assertIn("One fault is one finding", text)
        self.assertIn(".prayog/bin/prayog record", text)
        self.assertNotEqual(heading_of(text, "One fault is one finding"), "After a settlement")
        record_at = text.find("Call `.prayog/bin/prayog record`")
        self.assertNotEqual(record_at, -1)
        self.assertNotEqual(heading_of(text, "Call `.prayog/bin/prayog record`"), "After a settlement")
        self.assertNotEqual(heading_of(text, "End with `outcome:`"), "After a settlement")
