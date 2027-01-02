"""A tried row in the form `checklist` prints is read as it is meant."""
import subprocess
import unittest

from tests.test_course_through_commands import (
    ASSUMED, LIMIT, MEASURE, CourseCase, finding, row,
)
from tests.test_when_a_change_needs_a_reason import AGREED, NOT_KNOWN

RISK = "## Risks\n\n### RSK-01 "


class TriedAsPrinted(CourseCase):
    def sent_back(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change(LIMIT, LIMIT.replace("8", "7"))

    def test_two_entries_with_their_words_are_taken(self):
        self.sent_back()
        self.took(tried=[row("LIM-01", f"FND-01: Name them.; EXP-02: {MEASURE}")])

    def test_an_entry_without_words_beside_one_with_words_is_taken(self):
        self.sent_back()
        self.took(tried=[row("LIM-01", f"FND-01; EXP-02: {MEASURE}")])

    def test_the_entry_whose_words_stand_nowhere_is_named(self):
        self.sent_back()
        said = self.refused(tried=[row("LIM-01", f"EXP-02: {MEASURE}; FND-01: not these words")])
        self.assertIn("not these words", said)
        self.assertNotIn("weeks after launch", said)

    def test_a_row_may_be_tried_against_a_limit_when_another_names_the_finding(self):
        self.sent_back()
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches")
        self.took(tried=[row("LIM-01", f"EXP-02: {MEASURE}"), row("OUT-01", "FND-01")])

    def test_a_changed_risk_needs_no_row_before_the_pass(self):
        self.took()
        self.look(finding(1, "must fix"))
        text = self.brief.read_text(encoding="utf-8")
        head, rest = text.split(RISK, 1)
        title, rest = rest.split("\n", 1)
        self.brief.write_text(head + RISK + title + " as seen today\n" + rest, encoding="utf-8")
        self.change(LIMIT, LIMIT.replace("8", "7"))
        self.took(tried=[row("LIM-01", "FND-01")])


    def test_a_changed_measure_needs_a_row_of_its_own(self):
        self.sent_back()
        self.change(MEASURE, MEASURE[:-1] + ", over weeks 5 to 8.")
        self.assertIn("EXP-02", self.refused(tried=[row("LIM-01", "FND-01")]))

    def test_a_new_limit_needs_a_row_of_its_own(self):
        self.sent_back()
        text = self.brief.read_text(encoding="utf-8")
        start = text.index("### LIM-01 ")
        ends = [at for at in (text.find("\n### ", start + 1), text.find("\n## ", start + 1)) if at > 0]
        block = text[start:min(ends)].rstrip()
        new = block.replace("LIM-01", "LIM-02", 1)
        self.brief.write_text(text.replace(block, block + "\n\n" + new), encoding="utf-8")
        self.assertIn("LIM-02", self.refused(tried=[row("LIM-01", "FND-01")]))
        self.took(tried=[row("LIM-01", "FND-01"), row("LIM-02", "FND-01")])


class AgreedOpen(CourseCase):
    def test_after_a_pass_a_limit_follows_what_its_owner_agreed_to(self):
        self.add_questions(ASSUMED.replace("target", "choice"))
        self.took()
        self.look()
        self.add_questions(AGREED)
        self.change(LIMIT, LIMIT[:-1] + ", from the second week on.")
        self.took(tried=[row("LIM-01", "OPQ-01")])


    def answered(self, block, against, other=None):
        self.add_questions(ASSUMED.replace("target", "choice"))
        self.took()
        self.look()
        self.add_questions(block)
        self.change(LIMIT, LIMIT[:-1] + ", from the second week on.")
        rows = [row("LIM-01", against)]
        if other:
            self.change("- **Leaves:** nothing", "- **Leaves:** the other branches")
            rows.append(row("OUT-01", other))
        return rows

    def test_after_a_pass_the_owners_i_do_not_know_is_an_answer_too(self):
        block = NOT_KNOWN.replace("target", "choice")
        self.took(tried=self.answered(block, "OPQ-01"))

    def test_an_answer_in_the_row_of_another_item_covers_no_limit(self):
        said = self.refused(tried=self.answered(AGREED, "EXP-02", "OPQ-01"))
        self.assertIn("LIM-01", said)

    def test_an_answer_given_before_the_last_run_covers_no_limit(self):
        self.add_questions(AGREED)
        self.took()
        self.look()
        self.change(LIMIT, LIMIT[:-1] + ", from the second week on.")
        self.assertIn("LIM-01", self.refused(tried=[row("LIM-01", "OPQ-01")]))


class AskedAfterAPass(CourseCase):
    def test_a_new_question_on_a_limit_reaches_its_owner(self):
        self.took()
        self.look()
        self.add_questions(ASSUMED.replace("target", "limit"))
        self.took("shape-item", "needs-input")
        waits = self.next_json()["waits"]
        self.assertIn(("OPQ-01", "sponsor"), [(one["id"], one["role"]) for one in waits])

    def test_a_limit_is_not_taken_out_without_its_owner(self):
        text = self.brief.read_text(encoding="utf-8")
        head, tail = text.split("### LIM-01", 1)
        held = head.replace("LIM-01", "The limit on cancellations")
        self.brief.write_text(held + "### LIM-01" + tail, encoding="utf-8")
        self.took()
        self.look(finding(1, "ask", rule="Owner product Kind choice"))
        block = "### LIM-01 Cancellations\n- **Guardrail:** " + LIMIT + "\n"
        self.change(block, block.replace("LIM-01", "LIM-02"))
        rows = [row(ident, "FND-01") for ident in ("LIM-01", "LIM-02")]
        self.assertIn("LIM-01", self.refused(tried=rows))


class AgentAfterPerson(CourseCase):
    def test_record_takes_the_agent_that_next_names(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "ravi"], cwd=self.root, check=True)
        self.to_settling()
        for who in ("person", "agent"):
            self.assertEqual(self.is_at("settle", "settle-paper")["step"]["by"], "any")
            text = self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n",
                "- **Status:** open\n- **Settled:** fix: name the other members\n"
                f"- **Settled by:** senior-product, by a{'n' if who == 'agent' else ''} {who}, 2026-12-28\n",
            )
            self.review.write_text(text, encoding="utf-8")
            code, out, err = self.run_cmd(["record", str(self.review), "--override", "the last review"])
            self.assertEqual(code, 0, out + err)
            for rnd in (1, 2):
                self.took()
                self.look(finding(1, "must fix"), rnd=rnd)


if __name__ == "__main__":
    unittest.main()
