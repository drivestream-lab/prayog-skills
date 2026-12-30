"""Q9: two papers, one count."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def skill() -> str:
    return (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8")


class TwoPapersOneCount(unittest.TestCase):
    def test_a_measure_the_two_papers_count_differently_is_must_fix(self):
        text = skill().lower()
        self.assertIn("a measure that the two papers count differently is must fix", text)

    def test_each_target_asks_what_is_recorded_and_whether_that_may_be_recorded(self):
        text = skill().lower()
        self.assertIn("what is recorded to count it", text)
        self.assertIn("whether that may be recorded", text)
        self.assertIn("if nobody has said so, it is an ask", text)
