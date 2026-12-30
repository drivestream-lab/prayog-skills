"""R1: after the one return, the reviewer looks again."""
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

PAIR = (
    "### FND-03 The limit words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"6 in 100\"\n"
    "- **Why:** The owner asked for 6.\n- **Status:** open\n"
    f"- **Replace:** {LIMIT_NEW}\n- **With:** {LIMIT_OLD}\n"
)


class ClosingReturn(unittest.TestCase):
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

    def walk_to_pass(self, first_round_pass=False):
        self.set_status("draft")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.assertEqual(self.next_json()["skill"], "review-paper")
        if first_round_pass:
            self.write_review("", rnd=1, verdict="pass")
            self.assertEqual(
                self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
                0,
            )
        else:
            self.write_review(FINDING, rnd=1, verdict="send-back")
            self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
            self.assertEqual(self.next_json()["skill"], "shape-item")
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
            self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
            self.assertEqual(self.next_json()["skill"], "review-paper")
            self.write_review(
                FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
                rnd=2,
                verdict="pass",
            )
            self.assertEqual(
                self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
                0,
            )
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.assertEqual(self.next_json()["skill"], "write-requirements")

    def change_limit_on_owner_word(self):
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
        self.assertEqual(self.next_json()["skill"], "review-paper")

    def test_after_the_order_is_carried_out_the_reviewer_looks_again(self):
        self.walk_to_pass()
        self.change_limit_on_owner_word()
        self.write_review(PAIR, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertNotEqual(data.get("stopped"), "review_rounds")
        self.write_review(
            PAIR.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=4,
            verdict="pass",
        )
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.assertIsNone(data.get("stopped"))
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.assertEqual(self.next_json()["skill"], "write-requirements")

    def test_a_first_round_pass_still_gets_the_second_look(self):
        self.walk_to_pass(first_round_pass=True)
        self.change_limit_on_owner_word()
        self.write_review(PAIR, rnd=2, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n", 1
            ),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertNotEqual(data.get("stopped"), "review_rounds")

    def test_an_order_still_open_after_the_second_look_goes_to_settling(self):
        self.walk_to_pass()
        self.change_limit_on_owner_word()
        self.write_review(PAIR, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.assertEqual(self.next_json()["skill"], "review-paper")
        self.write_review(PAIR, rnd=4, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "settle-paper")
        self.assertNotEqual(data.get("stopped"), "review_rounds")
