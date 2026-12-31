"""N10: a settlement ends the matter with one closing check."""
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
    "- **Settled:** fix: put the later words in\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)

ASK_STANDS = (
    "### FND-01 A smaller version\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The paper does not ask whether a smaller version would do.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind choice.\n"
    "- **Status:** open\n"
    "- **Settled:** stands: the intake already asks for the full work\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)

MONEY_ASK = (
    "### FND-01 A deposit\n- **Attribute:** BRF-J04\n"
    "- **Weight:** ask\n- **Quote:** \"No payments.\"\n"
    "- **Why:** A deposit would be money.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind money.\n"
    "- **Status:** open\n"
    "- **Settled:** stands: payments stay out of scope\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class SettlementCloses(unittest.TestCase):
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

    def override(self):
        return self.run_cmd(["record", str(self.review), "--override", "settled"])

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

    def settle_fix(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(FINDING)
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.assertEqual(self.override()[0], 0)
        time.sleep(1.1)

    def carry_fix(self):
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Status:** open\n", "- **Status:** fixed\n", 1
        )
        self.review.write_text(review, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels.",
            "result": "The count still holds.",
            "against": "FND-01",
        }]
        # out of scope is not a tried item; changing it needs no row unless a limit changed
        return self.record(self.brief, STDIN_BRIEF)

    def closing_pass(self, extra=""):
        findings = self.review.read_text(encoding="utf-8").split("## Findings", 1)[-1]
        self.write_review(findings + extra, rnd=3, verdict="pass")
        given = dict(STDIN_REVIEW, outcome="pass", must_fix=0)
        return self.record(self.review, given)









    def test_a_fault_on_a_limit_in_unchanged_text_is_an_ask_in_the_skill(self):
        text = skill("review-paper").lower()
        self.assertIn("after a settlement", text)
        self.assertIn("unchanged", text)
        self.assertIn("ask", text)
        self.assertIn("limit", text)


    def test_the_review_skill_has_a_list_after_a_settlement(self):
        text = skill("review-paper")
        self.assertIn("After a settlement", text)
        lower = text.lower()
        self.assertIn("carried out", lower)
        self.assertIn("let stand", lower)
        self.assertIn("later", lower)

    def test_writers_name_the_order_or_the_finding_in_tried(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("after a settlement", text)
                self.assertIn("tried", text)
                self.assertIn("passing review", text)
