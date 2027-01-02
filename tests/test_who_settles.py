"""K3: record counts a prior settlement only when Settled by says by an agent."""
import subprocess
import unittest

from tests.test_course_through_commands import CourseCase, finding


class WhoSettles(CourseCase):
    def settle_as(self, who):
        text = self.review.read_text(encoding="utf-8").replace(
            "- **Status:** open\n",
            "- **Status:** open\n- **Settled:** fix: name the other members\n"
            f"- **Settled by:** senior-product, by a{'n' if who == 'agent' else ''} {who}, 2026-12-28\n",
        )
        self.review.write_text(text, encoding="utf-8")
        return self.run_cmd(["record", str(self.review), "--override", "the last review"])

    def two_rounds(self):
        for rnd in (1, 2):
            self.took()
            self.look(finding(1, "must fix"), rnd=rnd)

    def test_a_second_settlement_by_an_agent_is_refused(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "ravi"], cwd=self.root, check=True)
        self.to_settling()
        code, out, err = self.settle_as("agent")
        self.assertEqual(code, 0, out + err)
        self.two_rounds()
        self.assertEqual(self.is_at("settle", "settle-paper")["step"]["by"], "person")
        code, out, err = self.settle_as("agent")
        self.assertEqual(code, 2, out + err)
        self.assertIn("an agent settled this paper before", out + err)


if __name__ == "__main__":
    unittest.main()
