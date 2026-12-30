"""S2: the owner's new answer covers a changed item after a pass or a settlement."""
import io
import json
import os
import shutil
import subprocess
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
    "questions": 1,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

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
    "outcome": "pass",
    "must_fix": 0,
    "notes": 1,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": JOURNEY,
}


LIMIT_OLD = "Member cancellations stay under 8 in 100 bookings."
LIMIT_NEW = "Member cancellations stay under 6 in 100 bookings."
OLD = "because those need a separate policy review."
NEW = "because those need a separate policy review later."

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

NOTE = (
    "### FND-01 A note\n- **Attribute:** BRF-J04\n"
    "- **Weight:** note\n- **Quote:** \"Problem\"\n- **Why:** A suggestion.\n"
    "- **Status:** open\n- **Rule:** Say how often.\n"
)

SETTLED_FIX = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
    "- **Settled:** fix: put the later words in\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)


class OwnerAnswerCovers(unittest.TestCase):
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
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "meera"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "t@example.test"],
            cwd=self.root, check=True, capture_output=True,
        )
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text + ASSUMED, encoding="utf-8")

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
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def write_review(self, findings, rnd=1, verdict="pass"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def pass_with_note(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(NOTE)
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)

    def owner_confirms(self):
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace("- **Answer:** Keep 8 in 100.\n", "- **Answer:** Tighten to 6 in 100.\n")
        text = text.replace("- **Source:** recommendation\n", "- **Source:** owner\n")
        text = text.replace(
            "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed\n",
            "- **Decided by:** sponsor, by a person, 2026-12-29\n- **Status:** confirmed\n",
        )
        text = text.replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")

    def product_changes(self):
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace("- **Answer:** Keep 8 in 100.\n", "- **Answer:** Tighten to 6 in 100.\n")
        text = text.replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")

    def change_limit_only(self):
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")

    def tried(self, against):
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": against,
        }]
        return self.record(self.brief, given)

    def test_the_owners_new_answer_covers_the_change(self):
        self.pass_with_note()
        self.owner_confirms()
        code, out, err = self.tried("OPQ-01: Tighten to 6 in 100.")
        self.assertEqual(code, 0, err + out)

    def test_a_question_that_did_not_change_does_not_cover_the_change(self):
        self.pass_with_note()
        self.change_limit_only()
        code, out, err = self.tried("OPQ-01: Tighten to 6 in 100.")
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("LIM-01", blob)

    def test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover(self):
        self.pass_with_note()
        self.product_changes()
        code, out, err = self.tried("OPQ-01: Tighten to 6 in 100.")
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("LIM-01", blob)

    def test_after_a_settlement_the_owners_new_answer_covers_the_change(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(SETTLED_FIX, rnd=2, verdict="send-back")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="findings", must_fix=1, notes=0))[0],
            0,
        )
        time.sleep(1.1)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Status:** open\n", "- **Status:** fixed\n", 1
        )
        self.review.write_text(review, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels.",
            "result": "The count still holds.",
            "against": "FND-01",
        }]
        # the settled fix changes out of scope, not the limit
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(
            self.review.read_text(encoding="utf-8").split("## Findings", 1)[-1],
            rnd=3,
            verdict="pass",
        )
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, notes=0))[0], 0)
        time.sleep(1.1)
        self.owner_confirms()
        code, out, err = self.tried("OPQ-01: Tighten to 6 in 100.")
        self.assertEqual(code, 0, err + out)
