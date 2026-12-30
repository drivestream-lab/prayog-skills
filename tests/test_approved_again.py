"""R2: an approved paper is approved again after the check."""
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

NOTE = (
    "### FND-02 A note\n- **Attribute:** BRF-J04\n"
    "- **Weight:** note\n- **Quote:** \"Problem\"\n- **Why:** A suggestion.\n"
    "- **Status:** open\n- **Rule:** Say how often the desk is asked.\n"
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
- **Recommendation:** Keep 8 in 100.
- **Answer:** Keep 8 in 100.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""


class ApprovedAgain(unittest.TestCase):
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
        self.item = item
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        self.prd = item / "prd.md"
        self.prd_review = item / "prd-review.md"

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

    def set_status(self, path, status):
        text = path.read_text(encoding="utf-8")
        for old in ("draft", "in-review", "approved"):
            text = text.replace(f'status = "{old}"', f'status = "{status}"', 1)
        path.write_text(text, encoding="utf-8")

    def write_review(self, path, of, findings, rnd=1, verdict="send-back"):
        path.write_text(
            '+++\npaper = "review"\nformat = 1\n'
            f'of = "{of}"\nround = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def walk_brief_to_pass(self, extra="", notes=0):
        self.set_status(self.brief, "draft")
        if extra:
            self.brief.write_text(self.brief.read_text(encoding="utf-8") + extra, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.set_status(self.brief, "in-review")
        given = dict(STDIN_BRIEF, questions=1 if extra else 0)
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.write_review(self.review, "brief", FINDING, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, given)[0], 0)
        findings = FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n")
        if notes:
            findings += NOTE
        self.write_review(self.review, "brief", findings, rnd=2, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0, notes=notes))[0],
            0,
        )
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)

    def approve_brief(self, questions=0):
        self.set_status(self.brief, "approved")
        self.assertEqual(self.record(self.brief, dict(STDIN_BRIEF, questions=questions))[0], 0)

    def approve_prd(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        self.set_status(self.prd, "draft")
        payload = dict(STDIN_PRD, journey=JOURNEY)
        self.assertEqual(self.record(self.prd, payload)[0], 0)
        self.set_status(self.prd, "in-review")
        self.assertEqual(self.record(self.prd, payload)[0], 0)
        self.write_review(self.prd_review, "prd", "", rnd=1, verdict="pass")
        self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", None))
        if data.get("skill") == "write-requirements":
            self.assertEqual(self.record(self.prd, payload)[0], 0)
        text = self.prd.read_text(encoding="utf-8")
        text = text.replace(
            "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed\n",
            "- **Decided by:** sponsor, by a person, 2026-12-29\n- **Status:** confirmed\n",
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        self.assertEqual(self.record(self.prd, dict(payload, questions=2))[0], 0)
        self.set_status(self.prd, "approved")
        self.assertEqual(self.record(self.prd, dict(payload, questions=2))[0], 0)

    def test_after_the_check_next_asks_for_the_approval(self):
        self.walk_brief_to_pass()
        self.approve_brief()
        self.assertEqual(self.next_json()["skill"], "write-requirements")
        self.approve_prd()
        data = self.next_json()
        self.assertIsNone(data.get("skill"))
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
        self.set_status(self.brief, "in-review")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertEqual(data.get("paper"), "review")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        self.assertIn('status = "in-review"', self.brief.read_text(encoding="utf-8"))
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertEqual(data.get("paper"), "review")
        self.write_review(self.prd_review, "prd", "", rnd=2, verdict="pass")
        self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        self.set_status(self.brief, "approved")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.set_status(self.prd, "approved")
        self.assertEqual(self.record(self.prd, dict(STDIN_PRD, journey=JOURNEY, questions=2))[0], 0)
        data = self.next_json()
        self.assertIsNone(data.get("skill"))

    def test_a_proven_change_asks_for_the_approval_again(self):
        self.walk_brief_to_pass(notes=1)
        self.approve_brief()
        self.assertEqual(self.next_json()["skill"], "write-requirements")
        text = self.brief.read_text(encoding="utf-8")
        if "Say how often the desk is asked." not in text:
            text = text.replace(
                "- **About:** EXP-03\n",
                "- **About:** EXP-03\n\n"
                "### BHV-02 The desk count is known\n"
                "- **Says:** Say how often the desk is asked.\n"
                "- **Source:** intake\n"
                "- **About:** EXP-01\n",
                1,
            )
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n- **Rule:** Say how often the desk is asked.\n",
                "- **Status:** accepted\n- **Rule:** Say how often the desk is asked.\n",
            ),
            encoding="utf-8",
        )
        self.set_status(self.brief, "in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("not approved", text.lower())
        self.set_status(self.brief, "approved")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
