"""R5: a new question is proven only by the ask's Rule, owner, kind and status."""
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
    "questions": 0,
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

ASK = (
    "### FND-02 How large the problem is today\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The paper does not ask whether a smaller version would do.\n"
    "- **Rule:** Ask the sponsor: would a smaller version do? Owner sponsor. Kind choice.\n"
    "- **Status:** open\n"
)

ASK_QUESTION = """
## Open questions

### OPQ-01 Ask the sponsor: would a smaller version do?
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Keep the full work. (b) A smaller first release.
- **Weighing:**
  (a) Gives: the desk load falls as asked. Costs: more to build. Example: members book every room.
  (b) Gives: less to build. Costs: staff still take some bookings. Example: only Central books alone.
- **Recommendation:** (a) Keep the full work.
- **Status:** open
"""

OTHER_QUESTION = """
## Open questions

### OPQ-01 Who sits at the desk in February?
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Keep two staff. (b) Hire a third.
- **Status:** open
"""

ASSUMED_QUESTION = ASK_QUESTION.replace("- **Status:** open\n", "- **Answer:** Keep the full work.\n- **Source:** recommendation\n- **Decided by:** product, by an agent, 2026-12-30\n- **Status:** assumed\n")

EXTRA_FIELD = ASK_QUESTION.replace(
    "- **Status:** open\n",
    "- **Meanwhile:** Staff keep taking bookings.\n- **Status:** open\n",
)

SECOND_QUESTION = ASK_QUESTION + """
### OPQ-02 Who sits at the desk in February?
- **Owner:** sponsor
- **Kind:** choice
- **Status:** open
"""


class ProvenQuestion(unittest.TestCase):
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
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "meera"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "t@example.test"],
            cwd=self.root, check=True, capture_output=True,
        )
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"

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

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def set_status(self, status):
        text = self.brief.read_text(encoding="utf-8")
        for old in ("draft", "in-review", "approved"):
            text = text.replace(f'status = "{old}"', f'status = "{status}"', 1)
        self.brief.write_text(text, encoding="utf-8")

    def write_review(self, findings, rnd=1, verdict="send-back"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def walk_to_ask(self):
        self.set_status("draft")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.write_review(FINDING, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.write_review(
            FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=2, verdict="pass",
        )
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        text += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "said: sponsor, 2026-12-29: The limit is 6 in 100.",
        }]
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.write_review(ASK, rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0, asks=1))[0], 0)
        self.assertIn(self.next_json()["skill"], ("shape-item", "write-requirements"))

    def write_question(self, block, questions=1):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + block, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** accepted\n", 1),
            encoding="utf-8",
        )
        return self.record(self.brief, dict(STDIN_BRIEF, questions=questions))

    def assert_check_follows(self):
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")

    def test_the_asks_rule_word_for_word_needs_no_check(self):
        self.walk_to_ask()
        self.assertEqual(self.write_question(ASK_QUESTION)[0], 0)
        data = self.next_json()
        self.assertNotEqual(data.get("skill"), "review-paper")

    def test_another_question_with_the_same_owner_and_kind_needs_a_check(self):
        self.walk_to_ask()
        self.assertEqual(self.write_question(OTHER_QUESTION)[0], 0)
        self.assert_check_follows()

    def test_an_assumed_answer_on_the_new_question_needs_a_check(self):
        self.walk_to_ask()
        self.assertEqual(self.write_question(ASSUMED_QUESTION)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")

    def test_another_field_on_the_new_question_needs_a_check(self):
        self.walk_to_ask()
        self.assertEqual(self.write_question(EXTRA_FIELD)[0], 0)
        self.assert_check_follows()

    def test_a_second_new_question_needs_a_check(self):
        self.walk_to_ask()
        code, out, err = self.write_question(SECOND_QUESTION, questions=2)
        self.assertEqual(code, 0, err + out)
        self.assert_check_follows()
