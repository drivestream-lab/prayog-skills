"""The orders of a settlement are the only reasons until the next review, and no longer."""
import unittest

from tests.test_course_through_commands import LIMIT, CourseCase, finding, row


class SettlementHasAnEnd(CourseCase):
    def settled_and_mended(self):
        self.to_settling()
        self.settle_with("fix: name the other members")
        self.change(LIMIT, LIMIT.replace("8", "7"))

    def test_until_the_next_review_only_an_order_counts(self):
        self.settled_and_mended()
        self.assertIn("LIM-01", self.refused(tried=[row("LIM-01", "EXP-02")]))
        self.took(tried=[row("LIM-01", "FND-01")])

    def test_what_the_closing_check_finds_can_be_mended(self):
        self.settled_and_mended()
        self.took(tried=[row("LIM-01", "FND-01")])
        self.look(finding(2, "must fix"), rnd=3)
        self.is_at("make", "shape-item")
        self.change(LIMIT.replace("8", "7"), LIMIT.replace("8", "6"))
        self.took(tried=[row("LIM-01", "FND-02")])
        self.is_at("check", "review-paper")

    def test_a_must_fix_after_a_later_pass_can_be_mended(self):
        self.settled_and_mended()
        self.took(tried=[row("LIM-01", "FND-01")])
        self.look(rnd=3)
        self.sign()
        self.set_status("in-review")
        self.change("Two desk staff leave", "Three desk staff leave")
        self.took()
        self.look(finding(3, "must fix"), rnd=4)
        self.is_at("make", "shape-item")
        self.change(LIMIT.replace("8", "7"), LIMIT.replace("8", "6"))
        self.took(tried=[row("LIM-01", "FND-03")])
        self.is_at("check", "review-paper")


if __name__ == "__main__":
    unittest.main()
