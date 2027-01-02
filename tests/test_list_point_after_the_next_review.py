"""After a settlement and the next review, a list point alone is still no reason."""
import unittest

from tests.test_course_through_commands import LIMIT, CourseCase, finding, row


NOTE = finding(2, "note", "Say who is told.")


class ListPointAfterTheNextReview(CourseCase):
    def test_a_list_point_alone_is_still_no_reason_after_the_closing_check(self):
        self.to_settling()
        self.settle_with("fix: name the other members")
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.took(tried=[row("LIM-01", "FND-01")])
        self.look(finding(1, "must fix") + NOTE, rnd=3)
        self.change(LIMIT.replace("8", "7"), LIMIT.replace("8", "6"))
        said = self.refused(tried=[row("LIM-01", "FND-02")])
        self.assertIn("approver's list", said)
        self.took(tried=[row("LIM-01", "FND-01")])


if __name__ == "__main__":
    unittest.main()
