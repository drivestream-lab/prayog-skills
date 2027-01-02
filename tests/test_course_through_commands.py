"""The course of a paper through `record` and `next` only: nothing is written by hand into runs/."""
import json
import re
import shutil
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import formats, record  # noqa: E402
from tests.test_place import (  # noqa: E402
    ASSUMED, BRIEF_STDIN, CONFIRMED, PASS_REVIEW, PROGRAMME, QUESTION, PlaceCase,
)

STEP_IN = "Staff can still step in"
MEASURE = "the no-show rate falls from 22% to under 10%, read 8 weeks after launch."
LIMIT = "Member cancellations stay under 8 in 100 bookings."
CHOOSING = re.compile(r"- \*\*(Options|Weighing|Recommendation|Reason):|  \([a-z]\)")


class Clock(datetime):
    at = datetime(2026, 12, 28, 10, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        cls.at += timedelta(seconds=5)
        return cls.at


def finding(number, weight, why="Name them.", rule="", status="open", settled="", quote=STEP_IN):
    text = (
        f"### FND-{number:02d} Point {number}\n- **Attribute:** BRF-J04\n"
        f"- **Weight:** {weight}\n- **Quote:** {quote}\n- **Why:** {why}\n"
    )
    if rule:
        text += f"- **Rule:** {rule}\n"
    text += f"- **Status:** {status}\n"
    if settled:
        text += (
            f"- **Settled:** {settled}\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
        )
    return text + "\n"


def confirmed(block=CONFIRMED):
    """A confirmed question no longer holds what it was chosen from."""
    return "\n".join(line for line in block.splitlines() if not CHOOSING.match(line)) + "\n"


def row(ident, against):
    return {"id": ident, "case": "an ordinary booking", "result": "it holds", "against": against}


class CourseCase(PlaceCase):
    programme = PROGRAMME

    def setUp(self):
        super().setUp()
        patch = mock.patch.object(record, "datetime", Clock)
        patch.start()
        self.addCleanup(patch.stop)
        (self.root / "prayog.toml").write_text(self.programme, encoding="utf-8")
        self.set_status("in-review")

    def put(self, skill="shape-item", outcome="pass", path=None, **more):
        path = path or (self.review if skill == "review-paper" else self.brief)
        given = dict(BRIEF_STDIN, skill=skill, outcome=outcome, **more)
        code, out, err = self.run_cmd(["record", str(path)], json.dumps(given))
        return code, out + err

    def took(self, *args, **more):
        code, said = self.put(*args, **more)
        self.assertEqual(code, 0, said)

    def refused(self, *args, **more):
        code, said = self.put(*args, **more)
        self.assertEqual(code, 2, said)
        return said

    def look(self, findings="", rnd=1):
        verdict = "send-back" if "must fix" in findings else "pass"
        self.review.write_text(
            PASS_REVIEW.format(rnd=rnd).replace('"pass"', f'"{verdict}"') + "\n" + findings,
            encoding="utf-8",
        )
        self.took("review-paper", "pass" if verdict == "pass" else "findings")

    def change(self, old, new):
        text = self.brief.read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.brief.write_text(text.replace(old, new), encoding="utf-8")

    def is_at(self, place, skill=None, paper="brief"):
        got = self.next_json()
        step = got.get("step") or {}
        self.assertEqual((got["place"], step.get("skill")), (place, skill), got)
        if step:
            self.assertEqual(step.get("paper"), paper)
        return got

    def sign(self):
        self.set_status("approved")
        self.took()

    def to_settling(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.took()
        self.look(finding(1, "must fix"), rnd=2)
        return self.is_at("settle", "settle-paper")

    def settle_with(self, words):
        self.review.write_text(
            PASS_REVIEW.format(rnd=2).replace('"pass"', '"send-back"') + "\n"
            + finding(1, "must fix", settled=words),
            encoding="utf-8",
        )
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "the last review"])
        self.assertEqual(code, 0, out + err)


class BeforeThePass(CourseCase):
    def test_a_question_left_for_later_waits_for_nobody(self):
        self.add_questions(
            QUESTION.split("- **Options")[0].replace("sponsor", "product").replace("target", "choice")
            + "- **Status:** later\n"
        )
        self.took()
        self.assertEqual(self.is_at("check", "review-paper")["waits"], [])

    def test_the_writer_takes_in_answers_before_any_review_without_a_row(self):
        self.add_questions(ASSUMED)
        self.took()
        self.add_questions(confirmed())
        self.change("a staff member can cancel or move any booking in under 1 minute.",
                    "a staff member can cancel or move any booking in under 1 minute (OPQ-01).")
        self.took()

    def test_after_a_send_back_a_measure_is_mended_on_an_assumed_question(self):
        self.took()
        self.look(finding(1, "must fix", "Which bookings are counted?", quote=MEASURE))
        self.change(MEASURE, MEASURE[:-1] + ", over the bookings of weeks 5 to 8 (OPQ-01).")
        self.add_questions(ASSUMED)
        self.took(tried=[row("EXP-02", "FND-01")])
        self.is_at("check", "review-paper")

    def test_after_a_send_back_a_change_names_its_finding(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change("- **Leaves:** nothing", "- **Leaves:** the other branches book as today")
        self.assertIn("OUT-01", self.refused(tried=[row("OUT-01", "EXP-01")]))
        self.took(tried=[row("OUT-01", "FND-01")])

    def test_a_limit_is_not_taken_out_without_a_row(self):
        self.took()
        self.look(finding(1, "must fix"))
        self.change("### LIM-01 Cancellations", "### LIM-02 Cancellations")
        text = self.brief.read_text(encoding="utf-8")
        self.brief.write_text(text.replace("LIM-01", "LIM-02"), encoding="utf-8")
        self.assertIn("LIM-01", self.refused(tried=[
            row(ident, "FND-01") for ident in ("LIM-02", "EXP-01", "EXP-02", "EXP-03")
        ]))

    def test_a_verdict_typed_into_the_review_passes_nothing(self):
        self.took()
        self.look(finding(1, "must fix"))
        text = self.review.read_text(encoding="utf-8")
        self.review.write_text(
            text.replace("send-back", "pass").replace("** open", "** fixed"), encoding="utf-8",
        )
        self.assertNotEqual(self.next_json()["place"], "approve")


class Settling(CourseCase):
    def test_every_point_let_stand_goes_to_approve(self):
        self.to_settling()
        self.settle_with("stands: the paper names them")
        self.is_at("approve", "shape-item")

    def test_an_order_may_name_a_new_question(self):
        self.to_settling()
        self.settle_with("not-known: sponsor, OPQ-07")
        self.is_at("make", "shape-item")

    def test_the_writer_is_given_the_record_of_the_settlement(self):
        self.to_settling()
        self.settle_with("fix: name the other members")
        inputs = self.is_at("make", "shape-item")["step"]["inputs"]
        self.assertTrue(any(name.startswith("runs/") for name in inputs), inputs)

    def test_a_new_count_starts_at_the_pass_after_a_settlement(self):
        self.to_settling()
        self.settle_with("fix: name the other members")
        self.change("Two desk staff leave", "Two staff leave")
        self.took()
        self.look(finding(1, "must fix"), rnd=3)
        self.is_at("make", "shape-item")
        self.change("Two staff leave", "Two of the staff leave")
        self.took()
        self.look(rnd=4)
        self.sign()
        self.set_status("in-review")
        self.change("Two of the staff leave", "Two of the desk staff leave")
        self.took()
        self.look(finding(1, "must fix"), rnd=5)
        self.is_at("make", "shape-item")


class AgentSenior(CourseCase):
    programme = PROGRAMME.replace('senior-product = ["ravi", "agent"]', 'senior-product = ["agent"]')

    def test_a_senior_role_held_by_an_agent_settles_the_first_time(self):
        self.assertEqual(self.to_settling()["step"]["by"], "any")


class AfterThePass(CourseCase):
    def test_an_owner_confirms_and_no_check_follows(self):
        self.add_questions(ASSUMED)
        self.took()
        self.look()
        self.add_questions(confirmed())
        self.took()
        self.is_at("approve", "shape-item")

    def test_a_limit_changes_on_its_owners_answer(self):
        self.took()
        self.look()
        self.change(LIMIT, LIMIT.replace("8", "10"))
        self.refused(tried=[row("LIM-01", "EXP-01")])
        self.add_questions(confirmed().replace("Kind:** target", "Kind:** limit").replace(
            "(a). Under 1 minute.", "Under 10 in 100 bookings."))
        self.took(tried=[row("LIM-01", "OPQ-01")])
        self.is_at("check", "review-paper")

    def test_the_list_outlives_the_review_that_wrote_it(self):
        self.took()
        self.look(finding(1, "must fix") + finding(2, "note", rule="Tell within a day."))
        self.took()
        self.look(rnd=2)
        self.assertIn("FND-02", [point["id"] for point in self.next_json()["list"]])


class TwoPapers(CourseCase):
    def test_the_later_paper_is_checked_again_when_the_earlier_changed(self):
        self.took()
        self.look()
        self.sign()
        prd = self.item / "prd.md"
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        text = re.sub(r'(?m)^status = "[^"]*"', 'status = "in-review"', text, count=1)
        text = text.replace("- **Affects:**", "- **Carries:** BHV-01\n- **Affects:**", 1)
        prd.write_text(text, encoding="utf-8")
        moments = formats.load("prd")["journey"]["moments"]
        table = {"member": {moment: "REQ-01" for moment in moments}}
<<<<<<< HEAD
=======
        for line in table.values():
            line.update({f"{moment} alone": "nothing" for moment in moments})
>>>>>>> origin/scratch.1/product-lane
        code, said = self.put("write-requirements", path=prd, journey=table)
        self.assertEqual(code, 0, said)
        about = self.item / "prd-review.md"
        about.write_text(PASS_REVIEW.format(rnd=1).replace('"brief"', '"prd"'), encoding="utf-8")
        code, said = self.put("review-paper", path=about)
        self.assertEqual(code, 2, "a review of this paper needs its journey table: " + said)
        for line in table.values():
            line.update({f"{moment} alone": "nothing" for moment in moments})
        code, said = self.put("review-paper", path=about, journey=table)
        self.assertEqual(code, 0, said)
        self.assertEqual(self.next_json()["place"], "approve")
        self.set_status("in-review")
        self.change("Two desk staff leave", "Three desk staff leave")
        self.took()
        self.look(rnd=2)
        self.sign()
        self.is_at("check", "review-paper", paper="prd")


if __name__ == "__main__":
    unittest.main()
