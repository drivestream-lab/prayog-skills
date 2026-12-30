"""R6: a note's rule is proven in a new item or inside one item."""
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
RULE = "A member is told when staff move a booking."

FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)

NOTE = (
    "### FND-01 A note\n- **Attribute:** PRD-J04\n"
    "- **Weight:** note\n- **Quote:** \"Staff.\"\n- **Why:** A suggestion.\n"
    f"- **Status:** open\n- **Rule:** {RULE}\n"
)

NEW_RULE = (
    "\n### RUL-12 A member is told when staff move a booking.\n"
    "- **Source:** proposed\n"
)

NEW_RULE_EXTRA = (
    "\n### RUL-12 A member is told when staff move a booking.\n"
    "- **Source:** proposed\n"
    "- **About:** EXP-03\n"
)


class NoteRule(unittest.TestCase):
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

    def walk_prd_to_note(self):
        self.set_status(self.brief, "draft")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.set_status(self.brief, "in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.write_review(self.review, "brief", FINDING, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.write_review(
            self.review, "brief",
            FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=2, verdict="pass",
        )
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        self.set_status(self.prd, "draft")
        payload = dict(STDIN_PRD, journey=JOURNEY)
        self.assertEqual(self.record(self.prd, payload)[0], 0)
        self.set_status(self.prd, "in-review")
        self.assertEqual(self.record(self.prd, payload)[0], 0)
        self.write_review(self.prd_review, "prd", NOTE, rnd=1, verdict="pass")
        self.assertEqual(
            self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0, notes=1))[0],
            0,
        )
        data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", None))
        self.payload = payload

    def accept_note(self):
        self.prd_review.write_text(
            self.prd_review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n- **Rule:**",
                "- **Status:** accepted\n- **Rule:**",
            ),
            encoding="utf-8",
        )

    def test_a_new_rule_with_a_source_needs_no_check(self):
        self.walk_prd_to_note()
        self.prd.write_text(self.prd.read_text(encoding="utf-8") + NEW_RULE, encoding="utf-8")
        self.accept_note()
        code, out, err = self.record(self.prd, self.payload)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertNotEqual(data.get("skill"), "review-paper")

    def test_the_words_inside_one_rule_need_no_check(self):
        self.walk_prd_to_note()
        text = self.prd.read_text(encoding="utf-8").replace(
            "### RUL-11 Staff may still book a room for a member who asks at the desk, under the same rules.",
            "### RUL-11 Staff may still book a room for a member who asks at the desk, under the same rules. "
            + RULE,
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        self.accept_note()
        given = dict(self.payload)
        given["tried"] = [{
            "id": "RUL-11",
            "case": "Staff move a booking.",
            "result": "The member is told.",
            "against": "FND-01: A suggestion.",
        }]
        code, out, err = self.record(self.prd, given)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertNotEqual(data.get("skill"), "review-paper")

    def test_a_loose_line_at_the_end_needs_a_check(self):
        self.walk_prd_to_note()
        self.prd.write_text(self.prd.read_text(encoding="utf-8") + "\n" + RULE + "\n", encoding="utf-8")
        self.accept_note()
        code, out, err = self.record(self.prd, self.payload)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")

    def test_a_new_rule_with_another_field_needs_a_check(self):
        self.walk_prd_to_note()
        self.prd.write_text(self.prd.read_text(encoding="utf-8") + NEW_RULE_EXTRA, encoding="utf-8")
        self.accept_note()
        given = dict(self.payload)
        given["tried"] = [{
            "id": "RUL-12",
            "case": "Staff move a booking.",
            "result": "The member is told.",
            "against": "FND-01: A suggestion.",
        }]
        code, out, err = self.record(self.prd, given)
        self.assertIn(code, (0, 2), err + out)
        if code == 0:
            data = self.next_json()
            self.assertEqual(data["skill"], "review-paper")
