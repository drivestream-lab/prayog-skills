"""V3: a changed paper is approved again, or not at all."""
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


class ApprovedOrNot(unittest.TestCase):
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

    def walk_to_approved(self):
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
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        self.set_status("approved")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)

    def change_limit(self):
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
        return given

    def test_approved_changed_and_recorded_is_refused(self):
        self.walk_to_approved()
        given = self.change_limit()
        self.assertIn('status = "approved"', self.brief.read_text(encoding="utf-8"))
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 2, err + out)
        self.assertIn("in-review", (err + out).lower())

    def test_set_back_checked_and_approved_again_holds(self):
        self.walk_to_approved()
        given = self.change_limit()
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.next_json()["skill"], "review-paper")
        self.write_review("", rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        self.set_status("approved")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_recorded_twice_is_still_not_approved(self):
        self.walk_to_approved()
        given = self.change_limit()
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.write_review("", rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertIn('status = "in-review"', self.brief.read_text(encoding="utf-8"))
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("not approved", text.lower())
        data = self.next_json()
        self.assertIn("not approved", json.dumps(data).lower())
