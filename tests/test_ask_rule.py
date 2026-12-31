"""W3: check reports an ask whose Rule is not in the form the formats show."""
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
FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)

HEAVY = {
    "target": "70% of study room bookings",
    "limit": "under 8 in 100 bookings",
    "money": "not given",
    "personal-data": "policy review",
}


def ask(rule: str, quote: str) -> str:
    return (
        "### FND-02 The owner's point\n- **Attribute:** BRF-J04\n"
        "- **Weight:** ask\n"
        f"- **Quote:** \"{quote}\"\n"
        "- **Why:** Only the owner can settle this.\n"
        f"- **Rule:** {rule}\n"
        "- **Status:** open\n"
    )


class AskRule(unittest.TestCase):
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
        subprocess.run(["git", "add", "."], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", "start"],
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

    def write_review(self, findings, rnd=1, verdict="pass"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def codes(self):
        return {f.code for f in checker.check(self.review)}

    def walk_to_pass(self, findings):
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
        held = FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n") + findings
        self.write_review(held, rnd=2, verdict="pass")
        given = dict(STDIN_REVIEW, outcome="pass", must_fix=0)
        self.assertEqual(self.record(self.review, given)[0], 0)

    def test_kind_colon_is_reported(self):
        self.write_review(ask("Ask the sponsor. Owner sponsor. Kind: limit.", "under 8 in 100 bookings"))
        self.assertIn("REV-M10", self.codes())

    def test_kind_personal_data_with_a_space_is_reported(self):
        self.write_review(ask("Ask the sponsor. Owner sponsor. Kind personal data.", "policy review"))
        self.assertIn("REV-M10", self.codes())

    def test_a_well_formed_ask_passes_check(self):
        self.write_review(ask("Ask the sponsor. Owner sponsor. Kind limit.", "under 8 in 100 bookings"))
        self.assertNotIn("REV-M10", self.codes())
        self.assertEqual([f.line() for f in checker.check(self.review)], [])

    def test_each_well_formed_heavy_kind_holds_approval(self):
        for kind, quote in HEAVY.items():
            with self.subTest(kind=kind):
                self.tearDown()
                self.setUp()
                self.walk_to_pass(ask(f"Ask the sponsor. Owner sponsor. Kind {kind}.", quote))
                held = {row.get("id") for row in self.next_json().get("holds_approval") or []}
                self.assertIn("FND-02", held)
