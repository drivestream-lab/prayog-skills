"""D1: one table says where a piece of work is, from the records and the text."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402
from prayog import record  # noqa: E402


class Clock(datetime):
    at = datetime(2026, 12, 28, 10, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        cls.at += timedelta(seconds=5)
        return cls.at

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]
senior-product = ["ravi", "agent"]

[limits]
review_rounds = 2
"""

BRIEF_STDIN = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": 1,
    "cost": None,
    "caused_by": None,
}
REVIEW_STDIN = dict(BRIEF_STDIN, skill="review-paper")
SETTLE_STDIN = dict(BRIEF_STDIN, skill="settle-paper")

PASS_REVIEW = (
    '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = {rnd}\n'
    'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n'
)
MUST_FIX = (
    "### FND-01 A party is missing\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** Staff can still step in\n"
    "- **Why:** Other members are not named.\n- **Status:** open\n"
)
SMALL_ASK = (
    "### FND-0{n} A small ask\n- **Attribute:** BRF-J04\n"
    "- **Weight:** ask\n- **Quote:** Staff can still step in\n"
    "- **Why:** Say who is told.\n- **Rule:** Owner product Kind choice\n"
    "- **Status:** open\n"
)
HOLD_ASK = (
    "### FND-01 The target is open\n- **Attribute:** BRF-J01\n"
    "- **Weight:** ask\n- **Quote:** 70% of study room bookings are made by members without staff\n"
    "- **Why:** The owner has not set this target.\n"
    "- **Rule:** Owner sponsor Kind target\n- **Status:** open\n"
)
QUESTION = """
## Open questions

### OPQ-01 How soon staff can step in
- **Owner:** sponsor
- **Kind:** target
- **Options:** (a) Under 1 minute. (b) Under 5 minutes.
- **Weighing:**
  (a) Gives: a short wait. Costs: staff hurry. Example: a move in under 1 minute.
  (b) Gives: less hurry. Costs: a longer wait. Example: a move in 3 minutes.
- **Recommendation:** (a). The measure already says under 1 minute.
- **Reason:** The measure already says under 1 minute.
"""
ASSUMED = QUESTION + (
    "- **Answer:** (a). Under 1 minute.\n"
    "- **Source:** recommendation\n"
    "- **Decided by:** product, by an agent, 2026-12-27\n"
    "- **Status:** assumed\n"
)
CONFIRMED = QUESTION + (
    "- **Answer:** (a). Under 1 minute.\n"
    "- **Source:** owner\n"
    "- **Decided by:** sponsor, by a person, 2026-12-28\n"
    "- **Status:** confirmed\n"
)
CONFIRMED_WRITTEN = "\n".join(
    line for line in CONFIRMED.splitlines()
    if not line.startswith("- **Options:**")
    and not line.startswith("- **Weighing:**")
    and not line.startswith("- **Recommendation:**")
    and not line.startswith("- **Reason:**")
    and not line.startswith("  (")
) + "\n"
NO_ANSWER = QUESTION


class PlaceCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.item = self.root / "items" / "INIT-LIB-001"
        self.item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", self.item / "intake.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
        self.brief = self.item / "brief.md"
        self.review = self.item / "brief-review.md"
        patch = mock.patch.object(record, "datetime", Clock)
        patch.start()
        self.addCleanup(patch.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def work(self):
        from prayog import place
        return place.work(self.root, "INIT-LIB-001")

    def brief_place(self):
        from prayog import place
        return place.of_paper(self.root, "INIT-LIB-001", "brief")

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def write_run(self, skill, paper, **extra):
        extra.pop("text_sha", None)
        extra.pop("answer_lines", None)
        extra.pop("confirmed", None)
        extra.pop("settled", None)
        override = extra.pop("override", None)
        outcome = extra.pop("outcome", "pass")
        tried = extra.pop("tried", None)
        if extra:
            raise AssertionError(f"record writes the run; unused fields {sorted(extra)}")
        if skill == "review-paper" or skill == "settle-paper":
            path = self.review
        elif paper == "prd":
            path = self.item / "prd.md"
        else:
            path = self.brief
        if skill == "settle-paper" or override:
            code, _, err = self.run_cmd(
                ["record", str(path), "--override", str(override or "the last review")],
            )
        else:
            given = dict(BRIEF_STDIN, skill=skill, outcome=outcome)
            if tried is not None:
                given["tried"] = tried
            if paper == "prd":
                from prayog import formats
                moments = formats.load("prd")["journey"]["moments"]
                row = {moment: "REQ-01" for moment in moments}
                row.update({f"{moment} alone": "nothing" for moment in moments})
                given["journey"] = {"member": row}
            code, _, err = self.run_cmd(["record", str(path)], json.dumps(given))
        self.assertEqual(code, 0, err)

    def set_status(self, status):
        text = self.brief.read_text(encoding="utf-8")
        for old in ("draft", "in-review", "approved"):
            text = text.replace(f'status = "{old}"', f'status = "{status}"')
        self.brief.write_text(text, encoding="utf-8")

    def add_questions(self, block):
        text = self.brief.read_text(encoding="utf-8")
        if "## Open questions" in text:
            text = text.split("## Open questions")[0]
        self.brief.write_text(text.rstrip() + "\n" + block, encoding="utf-8")

    def hand_over(self):
        self.set_status("in-review")
        self.write_run("shape-item", "brief")

    def review_pass(self, rnd=1, extra=""):
        self.review.write_text(PASS_REVIEW.format(rnd=rnd) + extra, encoding="utf-8")
        self.write_run("review-paper", "brief", outcome="pass")

    def review_must_fix(self, rnd=1):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + MUST_FIX,
            encoding="utf-8",
        )
        self.write_run("review-paper", "brief", outcome="findings")

    def settle(self, decided, by="by an agent"):
        text = self.review.read_text(encoding="utf-8")
        if "- **Settled:**" not in text:
            text = text.replace(
                "- **Status:** open\n",
                f"- **Status:** open\n- **Settled:** {decided}\n"
                f"- **Settled by:** senior-product, {by}, 2026-12-28\n",
            )
            self.review.write_text(text, encoding="utf-8")
        self.write_run("settle-paper", "brief", override="the last review")


class EveryPlaceEveryEvent(PlaceCase):
    def test_every_place_with_every_event_gives_the_next_place_or_a_refusal(self):
        from prayog import place

        seen = set()

        def mark(place_name, event, want):
            seen.add((place_name, event))
            got = self.brief_place()
            if want == "refuse":
                self.assertTrue(got.get("refused"), (place_name, event, got))
            else:
                self.assertEqual(got.get("place"), want, (place_name, event, got))

        self.set_status("draft")
        mark("make", "no-answer-absent", "make")
        self.add_questions(NO_ANSWER)
        mark("make", "no-answer", "make")
        self.assertTrue(any(row.get("why") == "no-answer" for row in self.brief_place().get("waits") or []))

        self.add_questions(ASSUMED)
        self.hand_over()
        mark("make", "handover", "check")

        self.review_must_fix(1)
        mark("check", "must-fix-review-left", "make")

        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review_must_fix(2)
        mark("check", "must-fix-last-review", "settle")

        self.settle("fix: name the other members")
        mark("settle", "orders", "make")

        self.add_questions(CONFIRMED_WRITTEN)
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review_pass(1)
        mark("check", "no-must-fix", "approve")

        self.set_status("approved")
        self.write_run("shape-item", "brief")
        mark("approve", "signed", "done")

        self.set_status("in-review")
        text = self.brief.read_text(encoding="utf-8").replace(
            "Members can book a study room only through staff",
            "Members can book a study room only through staff at the desk",
        )
        self.brief.write_text(text, encoding="utf-8")
        mark("done", "text-changed", "check")

        self.set_status("in-review")
        self.brief.write_text(
            (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
            .replace('status = "approved"', 'status = "in-review"'),
            encoding="utf-8",
        )
        for path in (self.root / "runs").rglob("*.json"):
            path.unlink()
        self.add_questions(ASSUMED)
        self.write_run("shape-item", "brief")
        self.review_pass(1)
        mark("approve", "owner-confirms", "approve")
        self.add_questions(CONFIRMED)
        self.assertEqual(self.brief_place().get("place"), "approve")

        self.add_questions(CONFIRMED.replace("(a). Under 1 minute.", "(b). Under 5 minutes."))
        mark("approve", "owner-answers-differently", "make")

        needed = {
            ("make", "handover"),
            ("make", "no-answer"),
            ("check", "no-must-fix"),
            ("check", "must-fix-review-left"),
            ("check", "must-fix-last-review"),
            ("settle", "orders"),
            ("approve", "signed"),
            ("approve", "owner-confirms"),
            ("approve", "owner-answers-differently"),
            ("done", "text-changed"),
        }
        self.assertTrue(needed <= seen, needed - seen)
        self.assertEqual(set(place.PLACES), {"make", "check", "settle", "approve", "done"})

    def test_from_every_place_the_work_reaches_done_or_a_named_person(self):
        self.set_status("draft")
        places = []
        for _ in range(8):
            got = self.brief_place()
            places.append(got.get("place"))
            if got.get("place") == "done":
                break
            step = got.get("step") or {}
            waits = got.get("waits") or []
            self.assertTrue(step or waits, got)
            if got.get("place") == "make":
                self.hand_over()
            elif got.get("place") == "check":
                self.review_pass(1)
            elif got.get("place") == "approve":
                if (got.get("step") or {}).get("skill") == "shape-item":
                    self.set_status("approved")
                    self.write_run("shape-item", "brief")
                else:
                    self.assertTrue(got.get("waits"), got)
                    break
            elif got.get("place") == "settle":
                self.settle("stands: the paper already names staff")
            else:
                break
        self.assertTrue("done" in places or any(row.get("role") for row in (self.brief_place().get("waits") or [])), places)

    def test_an_event_with_no_line_is_refused(self):
        from prayog import place
        self.set_status("draft")
        refused = place.event(self.root, "INIT-LIB-001", "brief", "settle-now")
        self.assertTrue(refused.get("refused"))
        self.assertIn("make", str(refused.get("refused")))


class NineCourses(PlaceCase):
    def test_the_earlier_paper_changes_while_the_later_is_in_work(self):
        self.hand_over()
        self.review_pass(1)
        self.set_status("approved")
        self.write_run("shape-item", "brief")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        text = (self.item / "prd.md").read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "draft"',
        )
        (self.item / "prd.md").write_text(text, encoding="utf-8")
        self.write_run("write-requirements", "prd")
        changed = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 7 in 100 bookings.",
        )
        self.brief.write_text(changed.replace('status = "approved"', 'status = "in-review"'), encoding="utf-8")
        got = self.work()
        self.assertEqual(got.get("place"), "check")
        self.assertEqual((got.get("step") or {}).get("paper"), "brief")

    def test_a_paper_changes_while_it_is_being_checked(self):
        self.hand_over()
        text = self.brief.read_text(encoding="utf-8").replace(
            "Two desk staff leave in February.",
            "Two desk staff leave in February. The desk is busy.",
        )
        self.brief.write_text(text, encoding="utf-8")
        got = self.work()
        self.assertEqual(got.get("place"), "check")

    def test_a_limit_changes_without_its_owner_word(self):
        self.set_status("in-review")
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(BRIEF_STDIN))
        self.assertEqual(code, 0, err)
        self.review.write_text(PASS_REVIEW.format(rnd=1), encoding="utf-8")
        code, _, err = self.run_cmd(["record", str(self.review)], json.dumps(REVIEW_STDIN))
        self.assertEqual(code, 0, err)
        text = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 4 in 100 bookings.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(BRIEF_STDIN))
        self.assertEqual(code, 2, err)
        self.assertTrue(err)

    def test_a_confirmed_answer_disappears(self):
        self.add_questions(CONFIRMED_WRITTEN)
        self.hand_over()
        self.write_run("shape-item", "brief")
        self.add_questions("")
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(BRIEF_STDIN))
        self.assertIn(code, (1, 2), err)

    def test_an_agent_would_settle_the_same_paper_twice(self):
        self.hand_over()
        self.review_must_fix(1)
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review_must_fix(2)
        self.settle("fix: name the other members", by="by an agent")
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review_must_fix(1)
        self.assertEqual(self.work().get("place"), "make")
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review_must_fix(2)
        got = self.work()
        self.assertEqual(got.get("place"), "settle")
        self.assertEqual((got.get("step") or {}).get("by"), "person")

    def test_a_fresh_copy_gives_the_same_next_step(self):
        self.hand_over()
        first = self.next_json()
        copy = Path(tempfile.mkdtemp()) / "copy"
        shutil.copytree(self.root, copy)
        from prayog import place
        second = place.work(copy, "INIT-LIB-001")
        self.assertEqual(first.get("place"), second.get("place"))
        self.assertEqual((first.get("step") or {}).get("skill"), (second.get("step") or {}).get("skill"))

    def test_three_small_asks_after_a_pass_give_one_turn_and_one_check(self):
        self.hand_over()
        asks = "".join(SMALL_ASK.format(n=n) for n in (1, 2, 3))
        self.review.write_text(PASS_REVIEW.format(rnd=1) + "\n" + asks, encoding="utf-8")
        self.write_run("review-paper", "brief", outcome="pass")
        got = self.work()
        self.assertEqual(got.get("place"), "make")
        self.assertEqual((got.get("step") or {}).get("skill"), "shape-item")
        text = self.brief.read_text(encoding="utf-8").replace(
            "Two desk staff leave in February.",
            "Two desk staff leave in February. Owners of the small asks were asked.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.write_run("shape-item", "brief")
        self.assertEqual(self.work().get("place"), "check")
        self.review_pass(2)
        again = self.work()
        self.assertEqual(again.get("place"), "approve")
        extra = SMALL_ASK.format(n=4)
        self.review.write_text(
            self.review.read_text(encoding="utf-8") + extra, encoding="utf-8",
        )
        self.write_run("review-paper", "brief", outcome="pass")
        last = self.work()
        self.assertNotEqual(last.get("place"), "make")
        self.assertNotEqual(last.get("place"), "check")

    def test_a_settlement_leaves_a_limit_and_personal_data_not_known(self):
        findings = (
            "### FND-01 The limit is open\n- **Attribute:** BRF-J01\n"
            "- **Weight:** must fix\n- **Quote:** Member cancellations stay under 8 in 100 bookings.\n"
            "- **Why:** The owner has not set this limit.\n- **Status:** open\n\n"
            "### FND-02 Who sees a booking is open\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** Staff can still step in\n"
            "- **Why:** The owner has not said who sees whose data.\n- **Status:** open\n"
        )
        settled = findings.replace(
            "- **Status:** open\n\n### FND-02",
            "- **Status:** open\n- **Settled:** not-known: sponsor, OPQ-01\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n\n### FND-02",
        ).replace(
            "- **Why:** The owner has not said who sees whose data.\n- **Status:** open\n",
            "- **Why:** The owner has not said who sees whose data.\n- **Status:** open\n"
            "- **Settled:** not-known: sponsor, OPQ-02\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
        )
        header = (
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = {rnd}\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
        )
        self.hand_over()
        self.review.write_text(header.format(rnd=1) + findings, encoding="utf-8")
        self.write_run("review-paper", "brief", outcome="findings")
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review.write_text(header.format(rnd=2) + findings, encoding="utf-8")
        self.write_run("review-paper", "brief", outcome="findings")
        self.review.write_text(header.format(rnd=2) + settled, encoding="utf-8")
        self.write_run("settle-paper", "brief", override="the last review")
        self.add_questions(
            QUESTION.replace("- **Kind:** target\n", "- **Kind:** limit\n")
            + "- **Answer:** not-known\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
            + "\n### OPQ-02 Who may see who booked a room?\n"
            "- **Owner:** sponsor\n- **Kind:** personal-data\n"
            "- **Options:** (a) Staff only. (b) Every member.\n"
            "- **Weighing:**\n  (a) Gives: privacy. Costs: staff look up. Example: the list names no member.\n"
            "  (b) Gives: openness. Costs: members see names. Example: the list names the holder.\n"
            "- **Recommendation:** (a). Privacy.\n- **Reason:** Privacy.\n"
            "- **Answer:** not-known\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
        )
        got = self.work()
        holding = [row for row in got.get("waits") or [] if row.get("holds_approval")]
        self.assertGreaterEqual(len(holding), 2)
        self.assertNotEqual(got.get("place"), "done")

    def test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked(self):
        self.hand_over()
        self.review_must_fix(1)
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.review_must_fix(2)
        self.settle("fix: name the other members")
        got = self.work()
        self.assertEqual(got.get("place"), "make")
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.assertEqual(self.work().get("place"), "check")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            + MUST_FIX.replace("- **Status:** open\n", "- **Status:** open\n- **Why:** The order was not carried out.\n"),
            encoding="utf-8",
        )
        self.write_run("review-paper", "brief", outcome="findings")
        self.assertEqual(self.work().get("place"), "make")
        self.set_status("in-review")
        self.write_run("shape-item", "brief")
        self.assertEqual(self.work().get("place"), "check")
        self.review_pass(2)
        self.assertEqual(self.work().get("place"), "approve")


if __name__ == "__main__":
    unittest.main()
