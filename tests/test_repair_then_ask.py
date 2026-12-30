"""P3: after a proven repair, asks and notes are handled as after any pass."""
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

ASK = """
### FND-02 Ask the owner
- **Attribute:** BRF-J04
- **Weight:** ask
- **Quote:** "Problem"
- **Why:** A question is missing.
- **Status:** open
- **Rule:** Ask the sponsor whether a smaller version would do. Owner sponsor. Kind choice.
"""

NOTE = """
### FND-02 A note
- **Attribute:** BRF-J04
- **Weight:** note
- **Quote:** "Problem"
- **Why:** A suggestion.
- **Status:** open
- **Rule:** Say how often.
"""

QUESTION = """
## Open questions

### OPQ-01 Ask the sponsor whether a smaller version would do.
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Yes, a smaller version would do. (b) No, the full work is needed.
- **Weighing:**
  (a) Gives: less to build. Costs: fewer members served. Example: one branch only.
  (b) Gives: the full work. Costs: more weeks. Example: all rooms from day one.
- **Recommendation:** (b) The intake asks for the full work.
- **Reason:** no basis found
- **Status:** open
"""


class RepairThenAsk(unittest.TestCase):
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

    def record(self, path, given):
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def prove_then_add_question(self, extra: str, rnd: int, mark_ask: bool):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n"
            f"- **Replace:** {OLD}\n- **With:** {NEW}\n"
            + extra,
            encoding="utf-8",
        )
        given = dict(STDIN_REVIEW)
        if "ask" in extra:
            given["asks"] = 1
        else:
            given["notes"] = 1
        self.assertEqual(self.record(self.review, given)[0], 0)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n",
            "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n",
            1,
        )
        self.review.write_text(review, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + QUESTION, encoding="utf-8")
        if mark_ask:
            review = self.review.read_text(encoding="utf-8").replace(
                "- **Rule:** Ask the sponsor whether a smaller version would do. Owner sponsor. Kind choice.\n",
                "- **Rule:** Ask the sponsor whether a smaller version would do. Owner sponsor. Kind choice.\n",
            )
            review = review.replace(
                "- **Weight:** ask\n- **Quote:** \"Problem\"\n- **Why:** A question is missing.\n- **Status:** open\n",
                "- **Weight:** ask\n- **Quote:** \"Problem\"\n- **Why:** A question is missing.\n- **Status:** accepted\n",
            )
            self.review.write_text(review, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)

    def test_after_a_proven_repair_an_ask_does_not_send_the_paper_back(self):
        self.prove_then_add_question(ASK, rnd=1, mark_ask=True)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("review-paper (reviewer)", out)
        self.assertNotIn("needs another look", out.lower())
        self.assertNotIn("stopped: review_rounds", out)
        self.assertTrue(
            "write-requirements (product)" in out or "waiting" in out,
            out,
        )

    def test_after_a_proven_repair_a_note_does_not_send_the_paper_back(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n"
            f"- **Replace:** {OLD}\n- **With:** {NEW}\n"
            + NOTE,
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, notes=1))[0], 0)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n",
                "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n",
                1,
            ),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("review-paper (reviewer)", out)
        self.assertNotIn("needs another look", out.lower())
        if "shape-item (product)" in out:
            time.sleep(1.1)
            text = self.brief.read_text(encoding="utf-8")
            if "Say how often." not in text:
                text = text.replace(
                    "- **About:** EXP-03\n",
                    "- **About:** EXP-03\n\n"
                    "### BHV-02 How often the desk is asked\n"
                    "- **Says:** Say how often.\n"
                    "- **Source:** intake\n"
                    "- **About:** EXP-01\n",
                    1,
                )
                self.brief.write_text(text, encoding="utf-8")
            self.review.write_text(
                self.review.read_text(encoding="utf-8").replace(
                    "- **Status:** open\n- **Rule:** Say how often.\n",
                    "- **Status:** accepted\n- **Rule:** Say how often.\n",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
            code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
            self.assertEqual(code, 0, err)
            self.assertNotIn("review-paper (reviewer)", out)
        self.assertIn("write-requirements (product)", out)

    def test_the_last_round_with_an_ask_still_starts_the_next_paper(self):
        self.prove_then_add_question(ASK, rnd=2, mark_ask=True)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("stopped: review_rounds", out)
        self.assertNotIn("review-paper (reviewer)", out)
        self.assertTrue(
            "write-requirements (product)" in out or "waiting" in out,
            out,
        )

    def test_the_writer_run_records_that_the_repair_was_proven(self):
        self.prove_then_add_question(NOTE, rnd=1, mark_ask=False)
        runs = []
        for path in (self.root / "runs").rglob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("skill") == "shape-item" and data.get("repair_proven"):
                runs.append(data)
        self.assertTrue(runs)
        self.assertTrue(runs[0].get("repair_proven"))
