"""Q3: agreed-open closes the finding that asked for it."""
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
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": JOURNEY,
}


ASK = (
    "### FND-01 Ask whether to go on\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The owner has not said whether to go on with this open.\n"
    "- **Rule:** Ask the sponsor whether to go on with the size open. Owner sponsor. Kind fact.\n"
    "- **Status:** open\n"
)

NOT_KNOWN = """
## Open questions

### OPQ-01 How large the problem is today
- **Owner:** sponsor
- **Kind:** fact
- **Finds out:** sponsor
- **Answer:** About 240 bookings a month.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** not-known
"""

AGREED = """
## Open questions

### OPQ-01 How large the problem is today
- **Owner:** sponsor
- **Kind:** fact
- **Options:** (a) About 240 bookings a month. (b) Fewer than 240.
- **Weighing:**
  (a) Gives: the desk log stands. Costs: the log may miss some. Example: November 2026.
  (b) Gives: a tighter count. Costs: more desk work. Example: a recount of one week.
- **Recommendation:** (a) The desk log is the figure on record.
- **Reason:** no basis found
- **Answer:** About 240 bookings a month.
- **Source:** owner
- **Meanwhile:** Count from the desk log of November 2026.
- **Look again:** 8 weeks after launch
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** agreed-open
"""

CONFIRMED = """
## Open questions

### OPQ-01 How large the problem is today
- **Owner:** sponsor
- **Kind:** fact
- **Answer:** About 240 bookings a month.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""

OTHER_ROLE = AGREED.replace(
    "- **Decided by:** sponsor, by a person, 2026-12-28\n",
    "- **Decided by:** product, by an agent, 2026-12-28\n",
)


class AgreedOpenClosesAsk(unittest.TestCase):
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

    def set_status(self, status):
        text = self.brief.read_text(encoding="utf-8")
        for old in ("draft", "in-review", "approved"):
            text = text.replace(f'status = "{old}"', f'status = "{status}"', 1)
        self.brief.write_text(text, encoding="utf-8")

    def walk_to_ask(self):
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.set_status("in-review")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 1\nverdict = "pass"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + ASK,
            encoding="utf-8",
        )
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)

    def close_with(self, question, decided_ok=True):
        self.walk_to_ask()
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + question, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n",
                "- **Status:** fixed\n- **Closed by:** OPQ-01\n"
                "- **Settled:** not-known: sponsor, OPQ-01\n",
                1,
            ),
            encoding="utf-8",
        )
        given = dict(STDIN_BRIEF, questions=1)
        code, out, err = self.record(self.brief, given)
        return code, out, err, decided_ok

    def test_not_known_by_the_owner_closes_the_ask(self):
        code, out, err, _ = self.close_with(NOT_KNOWN)
        self.assertEqual(code, 0, err + out)
        self.assertEqual([f.line() for f in checker.check(self.review)], [])
        data = json.loads(self.run_cmd(["next", "INIT-LIB-001", "--json"])[1])
        holds = [row["id"] for row in data.get("holds_approval") or []]
        self.assertNotIn("FND-01", holds)

    def test_agreed_open_by_the_owner_closes_the_ask(self):
        code, out, err, _ = self.close_with(AGREED)
        self.assertEqual(code, 0, err + out)
        self.assertEqual([f.line() for f in checker.check(self.review)], [])
        data = json.loads(self.run_cmd(["next", "INIT-LIB-001", "--json"])[1])
        holds = [row["id"] for row in data.get("holds_approval") or []]
        self.assertNotIn("FND-01", holds)

    def test_confirmed_by_the_owner_closes_the_ask(self):
        code, out, err, _ = self.close_with(CONFIRMED)
        self.assertEqual(code, 0, err + out)
        self.assertEqual([f.line() for f in checker.check(self.review)], [])
        data = json.loads(self.run_cmd(["next", "INIT-LIB-001", "--json"])[1])
        holds = [row["id"] for row in data.get("holds_approval") or []]
        self.assertNotIn("FND-01", holds)

    def test_another_role_agreeing_leaves_the_ask_open(self):
        self.walk_to_ask()
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + OTHER_ROLE, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n",
                "- **Status:** fixed\n- **Closed by:** OPQ-01\n"
                "- **Settled:** not-known: sponsor, OPQ-01\n",
                1,
            ),
            encoding="utf-8",
        )
        found = {f.code for f in checker.check(self.review)}
        self.assertIn("REV-M08", found)
        data = json.loads(self.run_cmd(["next", "INIT-LIB-001", "--json"])[1])
        listed = [row.get("id") for row in data.get("listed") or []]
        holds = [row["id"] for row in data.get("holds_approval") or []]
        self.assertTrue("FND-01" in listed or "FND-01" in holds)
