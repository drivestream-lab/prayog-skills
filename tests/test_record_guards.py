"""D2: each record refusal is one function, with one faulty and one sound case."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402
from prayog.paper import Unreadable  # noqa: E402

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

STDIN = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "seconds": 1,
    "cost": None,
    "caused_by": None,
}

PRD_STDIN = {
    "skill": "write-requirements",
    "model": "test-model",
    "outcome": "pass",
    "seconds": 1,
    "cost": None,
    "caused_by": None,
    "journey": {
        "member": {
            "first": "REQ-01",
            "first alone": "nothing",
            "when something changes": "REQ-02",
            "when something changes alone": "nothing",
            "when it is late": "REQ-03",
            "when it is late alone": "nothing",
            "when it is not known": "RUL-04",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-02",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-05",
            "when a limit is broken after launch alone": "nothing",
        },
        "staff": {
            "first": "REQ-04",
            "first alone": "nothing",
            "when something changes": "REQ-04",
            "when something changes alone": "nothing",
            "when it is late": "RUL-10",
            "when it is late alone": "nothing",
            "when it is not known": "design",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-04",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-06",
            "when a limit is broken after launch alone": "nothing",
        },
    },
}

CONFIRMED = """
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
- **Answer:** (a). Under 1 minute.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""

OPEN_Q = CONFIRMED.replace(
    "- **Answer:** (a). Under 1 minute.\n"
    "- **Source:** owner\n"
    "- **Decided by:** sponsor, by a person, 2026-12-28\n"
    "- **Status:** confirmed\n",
    "",
)

BEHAVIOUR = """
## Behaviour for the PRD

### BHV-01 The member is told when staff move a booking
- **Says:** When staff move a booking, the member is told.
- **Source:** intake
- **About:** EXP-03
"""


class GuardCase(unittest.TestCase):
    def setUp(self):
        from prayog import guards
        self.guards = guards
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "ravi"], cwd=self.root, check=True, capture_output=True)
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.item = self.root / "items" / "INIT-LIB-001"
        self.item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", self.item / "intake.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
        self.brief = self.item / "brief.md"
        self.review = self.item / "brief-review.md"
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")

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

    def prior(self, **extra):
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "at": "2026-12-27T10:00:00Z",
            "skill": "shape-item",
            "item": "INIT-LIB-001",
            "paper": "brief",
            "outcome": "pass",
        }
        data.update(extra)
        (folder / "prior.json").write_text(json.dumps(data) + "\n", encoding="utf-8")

    def refused(self, fn, *args):
        with self.assertRaises(Unreadable) as caught:
            fn(*args)
        message = caught.exception.message
        self.assertTrue(message)
        self.assertTrue(
            any(word in message.lower() for word in ("put", "set", "write", "ask", "run", "give", "name", "move", "use", "record", "mend", "start")),
            message,
        )
        return message


class OwnerWord(GuardCase):
    def test_a_lost_confirmed_answer_is_refused(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + CONFIRMED, encoding="utf-8")
        self.prior(confirmed=[{"question": "OPQ-01", "words": "(a). Under 1 minute."}])
        self.guards.lost_owner_word(self.root, self.brief)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(CONFIRMED, ""),
            encoding="utf-8",
        )
        self.refused(self.guards.lost_owner_word, self.root, self.brief)

    def test_a_lost_behaviour_is_refused(self):
        self.prior(behaviour=[{"id": "BHV-01", "says": "When staff move a booking, the member is told."}])
        self.guards.lost_owner_word(self.root, self.brief)
        text = self.brief.read_text(encoding="utf-8").replace(
            "When staff move a booking, the member is told.",
            "When staff move a booking, nobody is told.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.lost_owner_word, self.root, self.brief)

    def test_confirmed_by_someone_other_than_the_owner_is_refused(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + CONFIRMED, encoding="utf-8")
        self.guards.confirmed_by_owner(self.root, self.brief)
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Decided by:** sponsor, by a person, 2026-12-28",
            "- **Decided by:** product, by an agent, 2026-12-28",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.confirmed_by_owner, self.root, self.brief)

    def test_a_confirmed_question_set_back_is_refused(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + CONFIRMED, encoding="utf-8")
        self.prior(confirmed=[{"question": "OPQ-01", "words": "(a). Under 1 minute.", "status": "confirmed"}])
        self.guards.confirmed_by_owner(self.root, self.brief)
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Status:** confirmed", "- **Status:** assumed",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.confirmed_by_owner, self.root, self.brief)

    def test_a_limit_changed_without_the_owner_is_refused(self):
        given = dict(STDIN, must_fix=0, notes=0, questions=0)
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(given))
        self.assertEqual(code, 0, err)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        code, _, err = self.run_cmd(
            ["record", str(self.review)], json.dumps(dict(given, skill="review-paper")),
        )
        self.assertEqual(code, 0, err)
        text = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 4 in 100 bookings.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.change_has_reason, self.root, self.brief, STDIN)

    def test_a_settlement_that_lets_a_heavy_ask_stand_is_refused(self):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 The target is open\n- **Attribute:** BRF-J01\n"
            "- **Weight:** ask\n- **Quote:** 70% of study room bookings are made by members without staff\n"
            "- **Why:** The owner has not set this.\n- **Rule:** Owner sponsor Kind target\n"
            "- **Status:** open\n- **Settled:** stands: the paper already names 70%\n"
            "- **Settled by:** senior-product, by a person, 2026-12-28\n",
            encoding="utf-8",
        )
        self.refused(self.guards.settlement_stands_heavy, self.root, self.review)
        text = self.review.read_text(encoding="utf-8").replace(
            "stands: the paper already names 70%",
            "not-known: sponsor, OPQ-01",
        )
        self.review.write_text(text, encoding="utf-8")
        self.guards.settlement_stands_heavy(self.root, self.review)


class ChangeReason(GuardCase):
    def test_a_changed_item_that_names_nothing_is_refused(self):
        given = dict(STDIN, must_fix=0, notes=0, questions=0)
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(given))
        self.assertEqual(code, 0, err)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 The limit moved\n- **Attribute:** BRF-J01\n"
            "- **Weight:** must fix\n- **Quote:** Member cancellations stay under 8 in 100 bookings.\n"
            "- **Why:** The owner set 8.\n- **Status:** open\n",
            encoding="utf-8",
        )
        code, _, err = self.run_cmd(
            ["record", str(self.review)],
            json.dumps(dict(given, skill="review-paper", outcome="findings", must_fix=1)),
        )
        self.assertEqual(code, 0, err)
        text = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 7 in 100 bookings.",
        )
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN, tried=[{
            "id": "LIM-01", "case": "a member cancels", "result": "the count rises",
            "against": "LIM-01",
        }])
        self.refused(self.guards.change_has_reason, self.root, self.brief, given)
        given["tried"][0]["against"] = "FND-01 LIM-01"
        self.guards.change_has_reason(self.root, self.brief, given)

    def test_after_a_pass_a_list_point_alone_is_not_a_reason(self):
        self.prior(pass_sha="abc", outcome="pass")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A note\n- **Attribute:** BRF-J04\n"
            "- **Weight:** note\n- **Quote:** Staff can still step in\n"
            "- **Why:** Say who is told.\n- **Status:** open\n",
            encoding="utf-8",
        )
        given = dict(STDIN, tried=[{
            "id": "LIM-01", "case": "x", "result": "y", "against": "FND-01",
        }])
        text = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 7 in 100 bookings.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.list_point_not_only_reason, self.root, self.brief, given)
        given["tried"][0]["against"] = "OPQ-01"
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + CONFIRMED, encoding="utf-8")
        self.guards.list_point_not_only_reason(self.root, self.brief, given)

    def test_a_changed_paper_that_still_says_approved_is_refused(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "in-review"', 'status = "approved"')
        self.brief.write_text(text, encoding="utf-8")
        from prayog.place import text_sha
        self.prior(pass_sha="old-pass", text_sha=text_sha(self.brief))
        self.guards.changed_not_approved(self.root, self.brief)
        text = self.brief.read_text(encoding="utf-8").replace(
            "Two desk staff leave in February.",
            "Two desk staff leave in February. The desk is busy.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.changed_not_approved, self.root, self.brief)


class Settlement(GuardCase):
    def _review(self, settled, by):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A party is missing\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** Staff can still step in\n"
            "- **Why:** Other members are not named.\n- **Status:** open\n"
            f"- **Settled:** {settled}\n- **Settled by:** {by}\n",
            encoding="utf-8",
        )

    def test_a_settlement_by_someone_who_does_not_hold_the_role_is_refused(self):
        self._review("fix: name the other members", "senior-product, by a person, 2026-12-28")
        self.guards.settlement_role(self.root, self.review)
        self._review("fix: name the other members", "product, by a person, 2026-12-28")
        self.refused(self.guards.settlement_role, self.root, self.review)

    def test_a_must_fix_without_a_decision_is_refused(self):
        self._review("fix: name the other members", "senior-product, by a person, 2026-12-28")
        self.guards.settlement_must_fix(self.root, self.review)
        text = self.review.read_text(encoding="utf-8").replace(
            "- **Settled:** fix: name the other members\n"
            "- **Settled by:** senior-product, by a person, 2026-12-28\n",
            "",
        )
        self.review.write_text(text, encoding="utf-8")
        self.refused(self.guards.settlement_must_fix, self.root, self.review)

    def test_a_settlement_that_hands_to_a_missing_role_is_refused(self):
        self._review("not-known: sponsor, OPQ-01", "senior-product, by a person, 2026-12-28")
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + OPEN_Q, encoding="utf-8")
        self.guards.settlement_hands(self.root, self.review)
        self._review("not-known: wizard, OPQ-99", "senior-product, by a person, 2026-12-28")
        self.refused(self.guards.settlement_hands, self.root, self.review)

    def test_typed_settled_lines_settle_nothing_until_on_record(self):
        self._review("fix: name the other members", "senior-product, by a person, 2026-12-28")
        self.assertFalse(self.guards.settlement_on_record(self.root, "INIT-LIB-001", "brief"))
        self.prior(override="settle", skill="settle-paper")
        self.assertTrue(self.guards.settlement_on_record(self.root, "INIT-LIB-001", "brief"))


class Tables(GuardCase):
    def test_a_missing_or_empty_journey_is_refused(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.brief)
        prd = self.item / "prd.md"
        self.refused(self.guards.tables, self.root, prd, dict(STDIN, skill="write-requirements"))
        self.guards.tables(self.root, prd, PRD_STDIN)

    def _prd_ready(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.brief)
        prd = self.item / "prd.md"
        text = prd.read_text(encoding="utf-8").replace('status = "in-review"', 'status = "draft"')
        text = text.replace("- **Affects:**", "- **Carries:** BHV-01\n- **Affects:**", 1)
        prd.write_text(text, encoding="utf-8")
        return prd

    def _without_alone(self):
        held = json.loads(json.dumps(PRD_STDIN["journey"]))
        for row in held.values():
            for key in [name for name in row if str(name).endswith(" alone")]:
                del row[key]
        return held

    def test_a_writer_table_without_the_alone_cell_is_refused(self):
        prd = self._prd_ready()
        code, _, err = self.run_cmd(
            ["record", str(prd)],
            json.dumps(dict(PRD_STDIN, journey=self._without_alone())),
        )
        self.assertEqual(code, 2, err)
        self.assertIn("alone", err.lower())
        code, _, err = self.run_cmd(["record", str(prd)], json.dumps(PRD_STDIN))
        self.assertEqual(code, 0, err)

    def test_a_review_table_without_the_alone_cell_is_refused(self):
        prd = self._prd_ready()
        code, _, err = self.run_cmd(["record", str(prd)], json.dumps(PRD_STDIN))
        self.assertEqual(code, 0, err)
        prd.write_text(
            prd.read_text(encoding="utf-8").replace('status = "draft"', 'status = "in-review"'),
            encoding="utf-8",
        )
        code, _, err = self.run_cmd(["record", str(prd)], json.dumps(PRD_STDIN))
        self.assertEqual(code, 0, err)
        review = self.item / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        given = dict(STDIN, skill="review-paper", journey=self._without_alone())
        code, _, err = self.run_cmd(["record", str(review)], json.dumps(given))
        self.assertEqual(code, 2, err)
        self.assertIn("alone", err.lower())
        given["journey"] = PRD_STDIN["journey"]
        code, _, err = self.run_cmd(["record", str(review)], json.dumps(given))
        self.assertEqual(code, 0, err)

    def test_tried_that_quotes_words_not_in_the_paper_is_refused(self):
        given = dict(STDIN, must_fix=0, notes=0, questions=0)
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(given))
        self.assertEqual(code, 0, err)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 The limit moved\n- **Attribute:** BRF-J01\n"
            "- **Weight:** must fix\n- **Quote:** Member cancellations stay under 8 in 100 bookings.\n"
            "- **Why:** The owner set 8.\n- **Status:** open\n",
            encoding="utf-8",
        )
        code, _, err = self.run_cmd(
            ["record", str(self.review)],
            json.dumps(dict(given, skill="review-paper", outcome="findings", must_fix=1)),
        )
        self.assertEqual(code, 0, err)
        text = self.brief.read_text(encoding="utf-8").replace(
            "Member cancellations stay under 8 in 100 bookings.",
            "Member cancellations stay under 7 in 100 bookings.",
        )
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN, tried=[{
            "id": "LIM-01", "case": "a cancel", "result": "count rises",
            "against": "LIM-01 not-these-words",
        }])
        self.refused(self.guards.tables, self.root, self.brief, given)
        given["tried"][0]["against"] = "LIM-01 Member cancellations stay under 8 in 100 bookings."
        self.guards.tables(self.root, self.brief, given)


class CannotTrust(GuardCase):
    def test_a_handed_over_paper_that_check_faults_is_refused(self):
        self.guards.check_clean(self.root, self.brief, STDIN)
        text = self.brief.read_text(encoding="utf-8").replace("## Appetite", "## Appetite gone")
        self.brief.write_text(text, encoding="utf-8")
        self.refused(self.guards.check_clean, self.root, self.brief, STDIN)

    def test_needs_input_is_still_recorded_when_check_faults(self):
        text = self.brief.read_text(encoding="utf-8").replace("## Appetite", "## Appetite gone")
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN, outcome="needs-input")
        self.guards.check_clean(self.root, self.brief, given)
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(given))
        self.assertEqual(code, 0, err)

    def test_an_open_question_does_not_stop_record(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + OPEN_Q, encoding="utf-8")
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(STDIN))
        self.assertIn(code, (0, 1), err)

    def test_a_broken_header_is_refused(self):
        self.guards.paper_readable(self.brief)
        self.brief.write_text("no header\n", encoding="utf-8")
        self.refused(self.guards.paper_readable, self.brief)

    def test_input_that_is_not_json_or_lacks_a_number_is_refused(self):
        self.guards.input_object(json.dumps(STDIN))
        self.refused(self.guards.input_object, "not json")
        bad = dict(STDIN)
        del bad["seconds"]
        self.refused(self.guards.input_object, json.dumps(bad))

    def test_a_file_outside_the_repo_is_refused(self):
        self.guards.inside_repo(self.root, self.brief)
        outside = Path(tempfile.mkdtemp()) / "brief.md"
        shutil.copy(self.brief, outside)
        self.refused(self.guards.inside_repo, self.root, outside)


class Messages(GuardCase):
    def test_record_names_what_is_wrong_and_what_to_do(self):
        code, _, err = self.run_cmd(["record", str(self.brief)], "not json")
        self.assertEqual(code, 2, err)
        self.assertIn("JSON", err)
        self.assertTrue(any(word in err.lower() for word in ("give", "send", "put", "write")))


if __name__ == "__main__":
    unittest.main()
