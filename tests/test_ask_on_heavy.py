"""S1: an ask let stand on a target, a limit, money, personal data or a confirmed answer."""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import checker  # noqa: E402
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


MONEY_Q = """
## Open questions

### OPQ-01 Whether a deposit is taken
- **Owner:** sponsor
- **Kind:** money
- **Options:** (a) No deposit. (b) A deposit of 5.
- **Weighing:**
  (a) Gives: no money changes hands. Costs: a no-show costs the room. Example: a member books and does not come.
  (b) Gives: a no-show pays. Costs: members pay before they book. Example: a member pays 5 to hold a room.
- **Recommendation:** (a) No deposit.
- **Answer:** No deposit is taken.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""

CONFIRMED_Q = """
## Open questions

### OPQ-01 How many rooms a member may book
- **Owner:** sponsor
- **Kind:** choice
- **Answer:** Members may book two rooms.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""

SETTLED_FIX = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
    "- **Settled:** fix: put the later words in\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)


def stands_ask(quote: str) -> str:
    return (
        "### FND-02 A point let stand\n- **Attribute:** BRF-J04\n"
        "- **Weight:** ask\n"
        f'- **Quote:** "{quote}"\n'
        "- **Why:** The owner should settle this.\n"
        "- **Rule:** Ask the sponsor. Owner sponsor. Kind choice.\n"
        "- **Status:** open\n"
        "- **Settled:** stands: the paper already says enough\n"
        "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
    )


class AskOnHeavy(unittest.TestCase):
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

    def write_review(self, findings):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 2\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + SETTLED_FIX + "\n" + findings,
            encoding="utf-8",
        )

    def codes(self):
        return {f.code for f in checker.check(self.review)}

    def test_an_ask_let_stand_on_an_expectation_reports_rev_m09(self):
        self.write_review(stands_ask("70% of study room bookings are made by members without staff"))
        self.assertIn("REV-M09", self.codes())

    def test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09(self):
        pad = "\n".join(f"- A filler limit line number {n} that holds no quote." for n in range(40))
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace(
            "- No payments.\n",
            pad + "\n- Night bookings stay inside the opening hours of the desk.\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        limits = text.split("## Limits", 1)[-1]
        quote = "Night bookings stay inside the opening hours of the desk."
        self.assertGreater(limits.find(quote), 800)
        self.write_review(stands_ask(quote))
        self.assertIn("REV-M09", self.codes())

    def test_an_ask_let_stand_on_a_money_question_reports_rev_m09(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + MONEY_Q, encoding="utf-8")
        self.write_review(stands_ask("No deposit is taken."))
        self.assertIn("REV-M09", self.codes())

    def test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + CONFIRMED_Q, encoding="utf-8")
        self.write_review(stands_ask("Members may book two rooms."))
        self.assertIn("REV-M09", self.codes())

    def test_override_refuses_an_ask_let_stand_on_an_expectation(self):
        self.write_review(stands_ask("70% of study room bookings are made by members without staff"))
        code, out, err = self.run_cmd(["record", str(self.review)], json.dumps(STDIN_REVIEW))
        self.assertEqual(code, 0, err + out)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("FND-02", blob)

    def test_next_does_not_drop_an_ask_let_stand_on_an_expectation(self):
        self.write_review(stands_ask("70% of study room bookings are made by members without staff"))
        text = self.review.read_text(encoding="utf-8").replace(
            'verdict = "send-back"', 'verdict = "pass"'
        )
        self.review.write_text(text, encoding="utf-8")
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        data = json.loads(out)
        self.assertNotEqual(data.get("skill"), "write-requirements")

    def test_no_sentence_of_a_planted_paper_stands_in_the_command(self):
        command = "\n".join(
            path.read_text(encoding="utf-8") for path in sorted((ROOT / "prayog").glob("*.py"))
        )
        found = []
        for path in sorted((ROOT / "evals").rglob("*.md")):
            if "held" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            for raw in re.split(r"(?<=[.!?])\s+|\n", text):
                sentence = raw.strip().strip("-").strip()
                bare = sentence.rstrip(".!?")
                if len(bare) < 10:
                    continue
                if sentence in command or bare in command:
                    found.append(f"{path.relative_to(ROOT)}: {sentence}")
        self.assertEqual(found, [])
