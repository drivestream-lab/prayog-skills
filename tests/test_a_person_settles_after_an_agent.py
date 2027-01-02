"""The review keeps the findings an agent settled before. They do not count as settled now."""
import subprocess
import unittest

from tests.test_course_through_commands import CourseCase, finding

BY = "- **Settled by:** senior-product, by a{} {}, 2026-12-28\n"
ORDER = "- **Settled:** fix: name the other members\n"


class PersonAfterAgent(CourseCase):
    def setUp(self):
        super().setUp()
        for words in (["init", "-q"], ["config", "user.name", "ravi"]):
            subprocess.run(["git", *words], cwd=self.root, check=True)

    def settle(self, number, who):
        """Settle the open findings as the skill does: two fields, in the review as it stands."""
        text = self.review.read_text(encoding="utf-8")
        before, mark, after = text.partition(f"### FND-0{number} ")
        by = BY.format("n" if who == "agent" else "", who)
        after = after.replace("- **Status:** open\n", "- **Status:** open\n" + ORDER + by, 1)
        self.review.write_text(before + mark + after, encoding="utf-8")
        return self.run_cmd(["record", str(self.review), "--override", "the last review"])

    def kept(self):
        """The finding the agent settled, as the next review keeps it."""
        old = finding(1, "must fix").replace("** open", "** fixed")
        return old.replace("- **Status:** fixed\n", "- **Status:** fixed\n" + ORDER + BY.format("n", "agent"))

    def agent_then_two_failed_checks(self):
        self.to_settling()
        code, out, err = self.settle(1, "agent")
        self.assertEqual(code, 0, out + err)
        for rnd in (3, 4):
            self.took()
            self.look(self.kept() + finding(2, "must fix"), rnd=rnd)
        self.assertEqual(self.is_at("settle", "settle-paper")["step"]["by"], "person")

    def test_a_person_settles_what_an_agent_may_not(self):
        self.agent_then_two_failed_checks()
        code, out, err = self.settle(2, "person")
        self.assertEqual(code, 0, out + err)
        self.is_at("make", "shape-item")

    def test_an_agent_is_still_refused_there(self):
        self.agent_then_two_failed_checks()
        code, out, err = self.settle(2, "agent")
        self.assertEqual(code, 2, out + err)


if __name__ == "__main__":
    unittest.main()
