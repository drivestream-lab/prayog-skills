"""K2: which item needs a row, and when its owner's answer."""
import unittest

from tests.test_course_through_commands import (
    ASSUMED, LIMIT, CourseCase, finding, row,
)
from tests.test_when_a_change_needs_a_reason import AGREED


class WhenARowIsNeeded(CourseCase):
    def test_after_a_pass_an_ordinary_change_with_its_own_row_is_taken(self):
        self.took()
        self.look()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches book as today")
        self.took(tried=[row("OUT-01", "OUT-01")])

    def test_after_a_pass_an_ordinary_change_without_a_row_is_refused(self):
        self.took()
        self.look()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches book as today")
        said = self.refused()
        self.assertIn("OUT-01", said)

    def test_after_a_pass_a_question_needs_no_row(self):
        self.took()
        self.look()
        self.add_questions(ASSUMED.replace("target", "choice"))
        self.took()

    def test_after_a_review_the_rows_together_name_a_finding(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches")
        said = self.refused(tried=[row("LIM-01", "EXP-02"), row("OUT-01", "OUT-01")])
        self.assertIn("LIM-01", said)
        self.took(tried=[row("LIM-01", "EXP-02"), row("OUT-01", "FND-01")])

    def test_after_a_pass_the_limit_row_names_the_owners_new_answer(self):
        self.add_questions(ASSUMED.replace("target", "choice"))
        self.took()
        self.look()
        self.add_questions(AGREED)
        self.change(LIMIT, LIMIT[:-1] + ", from the second week on.")
        said = self.refused(tried=[row("LIM-01", "EXP-02")])
        self.assertIn("LIM-01", said)
        self.took(tried=[row("LIM-01", "OPQ-01")])


if __name__ == "__main__":
    unittest.main()
