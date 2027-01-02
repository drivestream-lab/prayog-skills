"""K1: against is read entry by entry, and every refused item is named."""
import unittest

from tests.test_course_through_commands import (
    LIMIT, MEASURE, CourseCase, finding, row,
)


class TriedEntryByEntry(CourseCase):
    def sent_back(self):
        self.took()
        self.look(finding(1, "must fix"))

    def test_two_changed_items_that_name_nothing_are_both_named(self):
        self.sent_back()
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.change(MEASURE, MEASURE[:-1] + ", over weeks 5 to 8.")
        said = self.refused(tried=[
            row("LIM-01", "LIM-01"),
            row("EXP-02", "EXP-02"),
        ])
        self.assertIn("LIM-01", said)
        self.assertIn("EXP-02", said)

    def test_a_semicolon_inside_the_words_is_not_a_second_entry(self):
        self.sent_back()
        words = "Member cancellations stay under 7 in 100 bookings; staff count them."
        self.change(LIMIT, words)
        self.took(tried=[row("LIM-01", f"FND-01; LIM-01: {words}")])

    def test_said_with_its_words_is_taken(self):
        self.sent_back()
        self.change(LIMIT, LIMIT.replace("8", "7"))
        text = self.brief.read_text(encoding="utf-8")
        self.brief.write_text(
            text.replace(
                LIMIT.replace("8", "7"),
                LIMIT.replace("8", "7") + " (said: sponsor, 2026-12-20)",
            ),
            encoding="utf-8",
        )
        self.took(tried=[row(
            "LIM-01",
            "FND-01; said: sponsor, 2026-12-20: Member cancellations stay under 7 in 100 bookings.",
        )])


if __name__ == "__main__":
    unittest.main()
