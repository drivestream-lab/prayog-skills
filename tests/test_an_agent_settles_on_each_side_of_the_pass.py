"""An agent settles a paper once before its first pass and once after it. Then a person does."""
import subprocess
import unittest

from tests import test_who_settles
from tests.test_course_through_commands import CourseCase, finding


class EachSideOfThePass(CourseCase):
    settle_as = test_who_settles.WhoSettles.settle_as

    def setUp(self):
        super().setUp()
        for words in (["init", "-q"], ["config", "user.name", "ravi"]):
            subprocess.run(["git", *words], cwd=self.root, check=True)

    def fail_twice(self, staff):
        for rnd, words in enumerate(staff[1:], 1):
            self.change(staff[rnd - 1], words)
            self.took()
            self.look(finding(1, "must fix"), rnd=rnd)

    def agent_settles(self):
        self.assertEqual(self.is_at("settle", "settle-paper")["step"]["by"], "any")
        code, out, err = self.settle_as("agent")
        self.assertEqual(code, 0, out + err)

    def person_is_asked(self):
        self.assertEqual(self.is_at("settle", "settle-paper")["step"]["by"], "person")
        code, out, err = self.settle_as("agent")
        self.assertEqual(code, 2, out + err)

    def settled_and_passed(self):
        self.to_settling()
        self.agent_settles()
        self.took()
        self.look(rnd=3)

    STAFF = ["Two desk staff leave", "Three desk staff leave", "Four desk staff leave"]
    MORE = ["Four desk staff leave", "Five desk staff leave", "Six desk staff leave"]

    def test_a_passed_paper_that_fails_again_is_settled_by_an_agent(self):
        self.settled_and_passed()
        self.fail_twice(self.STAFF)
        self.agent_settles()
        self.took()
        self.look(rnd=4)
        self.is_at("approve", "shape-item")

    def test_the_second_time_after_the_pass_is_a_persons(self):
        self.settled_and_passed()
        self.fail_twice(self.STAFF)
        self.agent_settles()
        self.fail_twice(self.MORE)
        self.person_is_asked()

    def test_a_second_pass_does_not_give_an_agent_a_third_time(self):
        self.settled_and_passed()
        self.fail_twice(self.STAFF)
        self.agent_settles()
        self.took()
        self.look(rnd=4)
        self.fail_twice(self.MORE)
        self.person_is_asked()

    def test_before_the_first_pass_an_agent_settles_once(self):
        self.to_settling()
        self.agent_settles()
        self.fail_twice(self.STAFF)
        self.person_is_asked()


if __name__ == "__main__":
    unittest.main()
