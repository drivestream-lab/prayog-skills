"""M2: when a change needs which reason, through record."""
import unittest

from tests.test_course_through_commands import (
    ASSUMED, CONFIRMED, CourseCase, LIMIT, QUESTION, confirmed, finding, row,
)
from tests.test_place import PROGRAMME


NOT_KNOWN = QUESTION + (
    "- **Answer:** not-known\n"
    "- **Source:** owner\n"
    "- **Decided by:** sponsor, by a person, 2026-12-28\n"
    "- **Finds out:** The desk log of the first month.\n"
    "- **Status:** not-known\n"
)
AGREED = QUESTION.replace("target", "choice") + (
    "- **Answer:** (a). Under 1 minute.\n"
    "- **Source:** owner\n"
    "- **Meanwhile:** Staff still book for the member.\n"
    "- **Look again:** When the first month of bookings is counted.\n"
    "- **Decided by:** sponsor, by a person, 2026-12-28\n"
    "- **Status:** agreed-open\n"
)


class BeforeTheFirstLook(CourseCase):
    def test_a_change_before_the_first_look_needs_no_row(self):
        self.took()
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.took()

    def test_a_lost_confirmed_answer_is_refused_before_the_first_look(self):
        self.add_questions(confirmed())
        self.took()
        self.add_questions("")
        said = self.refused()
        self.assertIn("OPQ-01", said)


class AfterAMustFixLook(CourseCase):
    def ready(self):
        self.took()
        self.look(finding(1, "must fix"))

    def test_a_change_that_names_the_finding_is_taken(self):
        self.ready()
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.took(tried=[row("LIM-01", "FND-01")])

    def test_a_change_that_names_nothing_is_refused(self):
        self.ready()
        self.change(LIMIT, LIMIT.replace("8", "7"))
        said = self.refused(tried=[row("LIM-01", "LIM-01")])
        self.assertIn("LIM-01", said)

    def test_a_limit_may_change_on_a_finding_before_the_pass(self):
        self.ready()
        self.change(LIMIT, LIMIT.replace("8", "6"))
        self.took(tried=[row("LIM-01", "FND-01")])


class AfterThePass(CourseCase):
    def ready(self):
        self.took()
        self.look()

    def test_an_ordinary_change_that_names_a_question_is_taken(self):
        self.add_questions(ASSUMED)
        self.took()
        self.look()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches book as today (OPQ-01).")
        self.took(tried=[row("OUT-01", "OPQ-01")])

    def test_an_ordinary_change_that_names_nothing_is_refused(self):
        self.ready()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches book as today")
        said = self.refused(tried=[row("OUT-01", "OUT-01")])
        self.assertIn("OUT-01", said)

    def test_a_limit_without_the_owners_answer_is_refused(self):
        self.ready()
        self.change(LIMIT, LIMIT.replace("8", "4"))
        said = self.refused(tried=[row("LIM-01", "EXP-01")])
        self.assertIn("LIM-01", said)

    def test_a_limit_on_the_owners_answer_is_taken(self):
        self.ready()
        self.add_questions(confirmed().replace("Kind:** target", "Kind:** limit").replace(
            "(a). Under 1 minute.", "Under 10 in 100 bookings."))
        self.change(LIMIT, LIMIT.replace("8", "10"))
        self.took(tried=[row("LIM-01", "OPQ-01")])


class AfterASettlement(CourseCase):
    def ready(self):
        self.to_settling()
        self.settle_with("fix: name the other members")

    def test_a_change_that_names_the_order_is_taken(self):
        self.ready()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other members")
        self.took(tried=[row("OUT-01", "FND-01")])

    def test_a_change_that_names_no_order_is_refused(self):
        self.ready()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other members")
        said = self.refused(tried=[row("OUT-01", "OUT-01")])
        self.assertIn("OUT-01", said)


class WhatTheOwnerDoes(CourseCase):
    def test_the_owner_may_confirm_without_a_row(self):
        self.add_questions(ASSUMED)
        self.took()
        self.look()
        self.add_questions(confirmed())
        self.took()

    def test_the_owner_may_mark_not_known_without_a_row(self):
        self.add_questions(ASSUMED)
        self.took()
        self.look()
        self.add_questions(NOT_KNOWN)
        self.took()

    def test_the_owner_may_agree_to_go_on_without_a_row(self):
        self.programme = PROGRAMME
        assumed = ASSUMED.replace("target", "choice")
        self.add_questions(assumed)
        self.took()
        self.look()
        self.add_questions(AGREED)
        self.took()

    def test_dropping_the_choosing_fields_is_no_change_of_the_text(self):
        self.add_questions(ASSUMED)
        self.took()
        self.look()
        self.add_questions(confirmed())
        self.took()
        self.is_at("approve", "shape-item")

    def test_a_tried_row_may_name_a_finding_of_the_look(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.took(tried=[row("LIM-01", "FND-01")])

    def test_a_tried_row_may_name_words_of_the_context(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.took(tried=[row("LIM-01", "FND-01 The library has four branches")])

    def test_a_tried_row_that_names_unknown_words_is_refused(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change(LIMIT, LIMIT.replace("8", "7"))
        said = self.refused(tried=[row("LIM-01", "FND-01 not-these-words")])
        self.assertIn("LIM-01", said)

    def test_a_kept_confirmed_answer_is_taken(self):
        self.add_questions(confirmed())
        self.took()
        self.took()


if __name__ == "__main__":
    unittest.main()
