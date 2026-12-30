"""R8: only a writer's run is named as holding the journey table."""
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
FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)
PRD_FINDING = (
    "### FND-01 A missing step\n- **Attribute:** PRD-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n"
    "- **Why:** The ordinary course is short.\n- **Status:** open\n"
)
LIMIT_OLD = "A member holds at most 2 upcoming bookings (FCT-02)."
LIMIT_NEW = "A member holds at most 3 upcoming bookings (FCT-02)."


class WriterJourneyTable(unittest.TestCase):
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

    def walk_brief_to_pass(self):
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
            self.review, "brief", FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=2, verdict="pass",
        )
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)

    def start_prd(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        self.set_status(self.prd, "draft")
        payload = dict(STDIN_PRD, journey=JOURNEY)
        self.assertEqual(self.record(self.prd, payload)[0], 0)
        self.set_status(self.prd, "in-review")
        self.assertEqual(self.record(self.prd, payload)[0], 0)
        return payload

    def last_writer_table_run(self):
        found = []
        for path in (self.root / "runs").rglob("*.json"):
            row = json.loads(path.read_text(encoding="utf-8"))
            if row.get("skill") == "write-requirements" and row.get("journey"):
                found.append((row.get("at") or "", path))
        found.sort()
        return found[-1][1]

    def test_after_a_review_next_names_the_writer_run(self):
        self.walk_brief_to_pass()
        self.start_prd()
        self.write_review(self.prd_review, "prd", PRD_FINDING, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.prd_review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.next_json()["skill"], "write-requirements")
        self.prd_review.write_text(
            self.prd_review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.prd, dict(STDIN_PRD, journey=JOURNEY, questions=2))[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        held = Path(data["table_run"])
        self.assertEqual(held.name, self.last_writer_table_run().name)
        row = json.loads((self.root / held).read_text(encoding="utf-8"))
        self.assertEqual(row.get("skill"), "write-requirements")
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn(str(held), out)
        self.assertIn("This run holds the writer's journey table.", out)

    def test_a_closing_check_keeps_the_table_on_record(self):
        self.walk_brief_to_pass()
        payload = self.start_prd()
        self.write_review(self.prd_review, "prd", "", rnd=1, verdict="pass")
        self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", None))
        if data.get("skill") == "write-requirements":
            self.assertEqual(self.record(self.prd, payload)[0], 0)
        text = self.prd.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        text += "\nsaid: product, 2026-12-29. A member holds at most 3 upcoming bookings.\n"
        self.prd.write_text(text, encoding="utf-8")
        given = dict(payload)
        given["tried"] = [{
            "id": "RUL-03",
            "case": "A member holds three bookings.",
            "result": "The new count holds.",
            "against": "said: product, 2026-12-29: A member holds at most 3 upcoming bookings.",
        }]
        self.assertEqual(self.record(self.prd, given)[0], 0)
        self.assertEqual(self.next_json()["skill"], "review-paper")
        self.write_review(self.prd_review, "prd", "", rnd=2, verdict="pass")
        closing = dict(STDIN_REVIEW, outcome="pass", must_fix=0)
        closing.pop("journey")
        code, out, err = self.record(self.prd_review, closing)
        self.assertEqual(code, 0, err + out)
        runs = []
        for path in (self.root / "runs").rglob("*.json"):
            row = json.loads(path.read_text(encoding="utf-8"))
            if row.get("skill") == "review-paper" and row.get("paper") == "prd":
                runs.append((row.get("at") or "", row))
        runs.sort()
        self.assertTrue(runs[-1][1].get("journey"))
