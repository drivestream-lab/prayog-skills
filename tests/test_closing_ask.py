"""S3: an ask found by the closing check is put to its owner."""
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
    "journey": JOURNEY
}

STDIN_PRD = dict(STDIN_BRIEF, skill="write-requirements", questions=2)


OLD = "because those need a separate policy review."
NEW = "because those need a separate policy review later."

FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
    "- **Settled:** fix: put the later words in\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)

ASK = (
    "\n### FND-02 How large the problem is today\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The paper does not ask whether a smaller version would do.\n"
    "- **Rule:** Ask the sponsor: would a smaller version do? Owner sponsor. Kind choice.\n"
    "- **Status:** open\n"
)

QUESTION = """
## Open questions

### OPQ-01 Ask the sponsor: would a smaller version do?
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Keep the full work. (b) A smaller first release.
- **Weighing:**
  (a) Gives: the desk load falls as asked. Costs: more to build. Example: members book every room.
  (b) Gives: less to build. Costs: staff still take some bookings. Example: only Central books alone.
- **Recommendation:** (a) Keep the full work.
- **Answer:** Keep the full work.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-29
- **Status:** assumed
"""


class ClosingAsk(unittest.TestCase):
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
        self.item = item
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

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def write_review(self, findings, rnd=2, verdict="send-back"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def test_an_ask_from_the_closing_check_is_a_question_under_ask_first(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(FINDING)
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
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
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        findings = self.review.read_text(encoding="utf-8").split("## Findings", 1)[-1]
        self.write_review(findings + ASK, rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0, asks=1))[0],
            0,
        )
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + QUESTION, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Status:** open\n", "- **Status:** accepted\n", 1
        )
        self.review.write_text(review, encoding="utf-8")
        time.sleep(1.1)
        given = dict(STDIN_BRIEF, questions=1)
        self.assertEqual(self.record(self.brief, given)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(
            self.review.read_text(encoding="utf-8").split("## Findings", 1)[-1],
            rnd=4,
            verdict="pass",
        )
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        prd = self.item / "prd.md"
        time.sleep(1.1)
        payload = dict(STDIN_PRD, journey=JOURNEY)
        code, out, err = self.record(prd, payload)
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        prd_review = self.item / "prd-review.md"
        prd_review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\n'
            'round = 1\nverdict = "pass"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n",
            encoding="utf-8",
        )
        self.assertEqual(
            self.record(prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        time.sleep(1.1)
        self.assertEqual(self.record(prd, payload)[0], 0)
        data = self.next_json()
        self.assertIsNone(data.get("skill"))
        rows = data.get("ask_first") or []
        self.assertTrue(
            any(row.get("id") == "OPQ-01" and row.get("owner") == "sponsor" and row.get("paper") == "brief" for row in rows),
            rows,
        )
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("ask first", text)
        asked = text.split("ask first", 1)[1]
        self.assertIn("OPQ-01", asked)
        self.assertIn("sponsor", asked)
        brief = self.brief.read_text(encoding="utf-8")
        self.assertIn("### OPQ-01 Ask the sponsor: would a smaller version do?", brief)
        self.assertIn("- **Owner:** sponsor", brief)
