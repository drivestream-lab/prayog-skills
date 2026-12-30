"""Q4: what next and record say."""
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]
senior-product = ["meera", "agent"]

[limits]
review_rounds = 2
"""

STDIN_BRIEF = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

STDIN_PRD = dict(STDIN_BRIEF, skill="write-requirements")

JOURNEY = {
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
}

STDIN_REVIEW = {
    "skill": "review-paper",
    "model": "test-model",
    "outcome": "findings",
    "must_fix": 1,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": JOURNEY,
}


OLD = "because those need a separate policy review."
NEW = "because those need a separate policy review later."
LIMIT_OLD = "Member cancellations stay under 8 in 100 bookings."
LIMIT_NEW = "Member cancellations stay under 6 in 100 bookings."

FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)

ASSUMED = """
## Open questions

### OPQ-01 How tight the cancellation limit is
- **Owner:** sponsor
- **Kind:** limit
- **Options:** (a) Keep 8 in 100. (b) Tighten to 6 in 100.
- **Weighing:**
  (a) Gives: members keep the current room. Costs: more empty rooms. Example: 8 cancellations in 100 bookings.
  (b) Gives: fewer empty rooms. Costs: a member loses a booking sooner. Example: 6 cancellations in 100 bookings.
- **Recommendation:** (a) Keep 8 in 100.
- **Answer:** Keep 8 in 100.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""

LATER = """
## Open questions

### OPQ-02 How the 70% is counted
- **Owner:** product
- **Kind:** choice
- **Status:** later
"""


class NextAndRecordSay(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(
            ROOT / "evals/context/base/context/programme.md",
            self.root / "context" / "programme.md",
        )
        self.item = item
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        self.prd = item / "prd.md"
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "draft"'
        )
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

    def record(self, path, given):
        time.sleep(1.1)
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def next_pair(self):
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err + text)
        code, blob, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + blob)
        return text, json.loads(blob)

    def set_status(self, path, status):
        text = path.read_text(encoding="utf-8")
        for old in ("draft", "in-review", "approved"):
            text = text.replace(f'status = "{old}"', f'status = "{status}"', 1)
        path.write_text(text, encoding="utf-8")

    def write_review(self, findings, rnd=1, verdict="send-back"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def first_brief(self, extra=""):
        if extra:
            self.brief.write_text(self.brief.read_text(encoding="utf-8") + extra, encoding="utf-8")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.set_status(self.brief, "in-review")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)

    def send_back(self, rnd):
        self.write_review(FINDING, rnd=rnd, verdict="send-back")
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)

    def test_an_agent_may_settle_once_and_a_person_is_named_the_second_time(self):
        self.first_brief()
        self.send_back(1)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.send_back(2)
        text, data = self.next_pair()
        self.assertEqual(data["skill"], "settle-paper")
        self.assertIn("once", text.lower())
        self.assertIn("agent", text.lower())
        self.assertNotIn("A person in", text)
        blob = json.dumps(data).lower()
        self.assertIn("once", blob)
        self.assertIn("agent", blob)
        self.review.write_text(
            self.review.read_text(encoding="utf-8")
            + "- **Settled:** fix: put the later words in\n"
            + "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
            encoding="utf-8",
        )
        code, out, err = self.run_cmd(
            ["record", str(self.review), "--override", "the agent settled the open finding"]
        )
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.send_back(3)
        text, data = self.next_pair()
        self.assertIn("A person in", text)
        self.assertNotIn("may settle this paper once", text.lower())
        self.assertTrue(data.get("person_settles"))

    def test_the_next_paper_may_start_although_the_last_is_not_approved(self):
        self.first_brief(ASSUMED)
        self.send_back(1)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        self.write_review(
            FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=2,
            verdict="pass",
        )
        code, out, err = self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))
        self.assertEqual(code, 0, err + out)
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        text, data = self.next_pair()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIn("not approved", text.lower())
        self.assertIn("not approved", json.dumps(data).lower())

    def test_a_later_item_the_next_paper_settles_is_not_listed_as_waiting(self):
        self.first_brief(LATER)
        self.write_review("", rnd=1, verdict="pass")
        code, out, err = self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))
        self.assertEqual(code, 0, err + out)
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        self.set_status(self.brief, "approved")
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        text, data = self.next_pair()
        self.assertIn("OPQ-02", text)
        self.assertTrue(any(row.get("id") == "OPQ-02" for row in data.get("later") or []))
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        prd = self.prd.read_text(encoding="utf-8")
        prd = prd.replace(
            "- **Affects:** The member; other members, who see the slot as taken; staff, who no longer take the booking.\n",
            "- **Affects:** The member; other members, who see the slot as taken; staff, who no longer take the booking.\n"
            "- **Carries:** OPQ-02\n",
            1,
        )
        self.prd.write_text(prd, encoding="utf-8")
        self.set_status(self.prd, "draft")
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=JOURNEY, questions=2))
        self.assertEqual(code, 0, err + out)
        text, data = self.next_pair()
        self.assertNotIn("OPQ-02", text)
        self.assertFalse(any(row.get("id") == "OPQ-02" for row in data.get("later") or []))

    def test_missing_or_empty_questions_and_notes_name_the_key_and_an_example(self):
        self.first_brief()
        for key in ("questions", "notes"):
            for value in (None, ""):
                given = dict(STDIN_BRIEF)
                if value is None:
                    del given[key]
                else:
                    given[key] = value
                code, out, err = self.run_cmd(["record", str(self.brief)], json.dumps(given))
                blob = err + out
                self.assertEqual(code, 2, blob)
                self.assertIn(key, blob)
                self.assertRegex(blob, r"[0-9]")
            given = dict(STDIN_BRIEF)
            given[key] = None
            code, out, err = self.run_cmd(["record", str(self.brief)], json.dumps(given))
            blob = err + out
            self.assertEqual(code, 2, blob)
            self.assertIn(key, blob)
            self.assertRegex(blob, r"[0-9]")

    def test_after_a_pass_a_tried_row_may_name_the_role_whose_word_changed_the_text(self):
        self.first_brief()
        self.send_back(1)
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.write_review(
            FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=2,
            verdict="pass",
        )
        code, out, err = self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))
        self.assertEqual(code, 0, err + out)
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        text += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "sponsor: The limit is 6 in 100.",
        }]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
