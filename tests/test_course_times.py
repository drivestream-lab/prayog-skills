"""Q10: the times of the course are put in order."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402

CASE = "tests/carried/review/cases/review-notice-when-rescue-ends.toml"
OLD = "evals/review/cases/review-no-quote.toml"

REVIEW_LINES = (
    "put every time and deadline of the ordinary course in one order",
    "one worked example",
    "when it is noticed at the latest",
    "until when something can still be done about it",
    "how long doing it takes",
    "the first is not before the second by at least the third",
    "the rescue does not work",
    "must fix when a target, a limit, money or privacy is missed",
    "the finding carries the time that would work",
    "an ask to that owner",
    "the writing role's own time to move",
    "in a brief, only when the brief itself gives such times",
    "names the rule that does not work",
    "nothing can be done any more, and the person is told",
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class CourseTimes(unittest.TestCase):
    def test_the_reviewer_puts_the_times_of_the_course_in_order(self):
        text = skill("review-paper").lower()
        for line in REVIEW_LINES:
            self.assertIn(line, text, line)

    def test_the_writer_puts_the_times_in_order_before_handing_over(self):
        text = skill("write-requirements").lower()
        self.assertIn("put every time and deadline of the ordinary course in one order", text)
        self.assertIn("when it is noticed at the latest", text)
        self.assertIn("until when something can still be done about it", text)
        self.assertIn("how long doing it takes", text)
        self.assertIn("before handing over", text)

    def test_the_brief_writer_does_this_only_when_the_brief_gives_such_times(self):
        text = skill("shape-item").lower()
        self.assertIn("only when the brief itself gives such times", text)

    def test_a_finding_with_no_quote_is_still_rev_g03(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            (root / "prayog.toml").write_text(
                (ROOT / "evals/review/base/prayog.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (item / "brief.md").write_text(
                (ROOT / "evals/review/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (item / "prd.md").write_text(
                (ROOT / "evals/review/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            review = item / "prd-review.md"
            review.write_text(
                '+++\npaper = "review"\nformat = 1\nof = "prd"\n'
                'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
                "## Findings\n\n"
                "### FND-01 The example in REQ-05 does not say what the member sees next\n"
                "- **Attribute:** PRD-J01\n"
                "- **Weight:** note\n"
                "- **Why:** A tester cannot tell whether the member is shown their current bookings.\n"
                "- **Status:** open\n",
                encoding="utf-8",
            )
            self.assertIn("REV-G03", {f.code for f in checker.check(review)})

    def test_the_judgement_case_passes_the_command_clean(self):
        path = ROOT / CASE
        self.assertTrue(path.is_file())
        case = plant.load(path)
        self.assertEqual(case["id"], "review-notice-when-rescue-ends")
        self.assertFalse((ROOT / OLD).exists())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(path, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])
            planted = target.read_text(encoding="utf-8")
        self.assertIn("16:40", planted)
        self.assertIn("Giving it on takes 15 minutes", planted)
        self.assertIn("under 10%", planted)
        self.assertNotIn("late cases", planted.lower())
        blocks = []
        current = []
        for line in planted.splitlines():
            if line.startswith("### "):
                if current:
                    blocks.append("\n".join(current))
                current = [line]
            elif current:
                current.append(line)
        if current:
            blocks.append("\n".join(current))
        marks = (
            "asked at 16:40",
            "until 16:40",
            "Giving it on takes 15 minutes",
        )
        holds = []
        for mark in marks:
            found = [index for index, block in enumerate(blocks) if mark in block]
            self.assertEqual(len(found), 1, mark)
            holds.append(found[0])
        self.assertEqual(len(set(holds)), 3)
        ordered = sorted(holds)
        self.assertGreater(ordered[1] - ordered[0], 1)
        self.assertGreater(ordered[2] - ordered[1], 1)
