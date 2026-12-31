"""V1: every order of a settlement counts, whatever the weight of the finding."""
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
SETTLED_BY = "- **Settled by:** senior-product, by an agent, 2026-12-28\n"

MUST_FIX = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)
ASK = (
    "### FND-02 A smaller version\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The paper does not ask whether a smaller version would do.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind choice.\n"
    "- **Status:** open\n"
)
NOTE = (
    "### FND-03 The out of scope line\n- **Attribute:** BRF-J06\n"
    "- **Weight:** note\n- **Quote:** \"policy review\"\n"
    "- **Why:** The reason can name the later paper.\n"
    "- **Rule:** Say that a later paper holds the policy review.\n"
    "- **Status:** open\n"
)
MUST_STANDS = MUST_FIX + (
    "- **Settled:** stands: the paper already says why the hall is out\n"
    + SETTLED_BY
)

QUESTION = """
## Open questions

### OPQ-02 How soon is a moved booking told?
- **Owner:** sponsor
- **Kind:** fact
- **Options:** (a) Within 1 hour. (b) Within 1 day.
- **Weighing:** (a) Gain: the member can act. Cost: staff must send it. Example: a room moved at 10:00 is told by 11:00. (b) Gain: less desk work. Cost: the member may arrive to a moved room. Example: a room moved at 10:00 is told the next day.
- **Recommendation:** (a) Within 1 hour.
- **Reason:** no basis found
- **Answer:** not known
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** not-known
- **Finds out:** sponsor
"""


def finding(weight: str, outcome: str, ident: str) -> str:
    if weight == "must fix":
        body = MUST_FIX.replace("FND-01", ident)
    elif weight == "ask":
        body = ASK.replace("FND-02", ident)
    else:
        body = NOTE.replace("FND-03", ident)
    if outcome == "fix":
        settled = "- **Settled:** fix: put the later words in\n"
    elif outcome == "not-known":
        settled = "- **Settled:** not-known: sponsor, OPQ-02\n"
    else:
        settled = "- **Settled:** stands: the intake already asks for the full work\n"
    return body + settled + SETTLED_BY


class SettlementOrders(unittest.TestCase):
    last_lines = {}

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
        time.sleep(1.1)
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def override(self):
        time.sleep(1.1)
        return self.run_cmd(["record", str(self.review), "--override", "settled"])

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def asked(self):
        data = self.next_json()
        self.assertNotEqual(data.get("stopped"), "review_rounds", data)
        return data

    def next_text(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err + out)
        return out

    def write_review(self, findings, rnd=2, verdict="send-back"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def walk_to_stop(self, findings):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        self.write_review(MUST_FIX, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.asked()
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        self.write_review(findings, rnd=2, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.asked()
        self.assertEqual(self.next_json()["skill"], "settle-paper")

    def carry(self, findings, outcome):
        text = self.brief.read_text(encoding="utf-8")
        given = dict(STDIN_BRIEF)
        if outcome == "fix":
            text = text.replace(LIMIT_OLD, LIMIT_NEW, 1)
            ident = "FND-01"
            current = ident
            for line in findings.splitlines():
                if line.startswith("### "):
                    current = line.split()[1]
                if line.startswith("- **Settled:** fix:"):
                    ident = current
                    break
            given["tried"] = [{
                "id": "LIM-01",
                "case": "A member cancels.",
                "result": "The count still holds.",
                "against": f"{ident}: put the later words in",
            }]
        elif outcome == "not-known":
            if "## Open questions" not in text:
                text += QUESTION
            self.review.write_text(
                self.review.read_text(encoding="utf-8").replace(
                    "- **Status:** open\n", "- **Status:** fixed\n",
                ),
                encoding="utf-8",
            )
        self.brief.write_text(text, encoding="utf-8")
        if outcome == "fix":
            self.review.write_text(
                self.review.read_text(encoding="utf-8").replace(
                    "- **Status:** open\n", "- **Status:** fixed\n",
                ),
                encoding="utf-8",
            )
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.asked()["skill"], "review-paper")

    def closing_pass(self):
        findings = self.review.read_text(encoding="utf-8").split("## Findings", 1)[-1]
        self.write_review(findings, rnd=3, verdict="pass")
        given = dict(STDIN_REVIEW, outcome="pass", must_fix=0)
        code, out, err = self.record(self.review, given)
        self.assertEqual(code, 0, err + out)
        self.asked()

    def run_course(self, name, findings, outcome):
        self.walk_to_stop(findings)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = self.asked()
        if outcome == "stands":
            self.assertIn(data.get("skill"), ("shape-item", "review-paper"))
        else:
            self.assertEqual(data["skill"], "shape-item")
        self.carry(findings, outcome)
        data = self.asked()
        self.assertEqual(data["skill"], "review-paper")
        self.closing_pass()
        data = self.asked()
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        text = self.next_text()
        last = [line for line in text.splitlines() if line.strip()][-1]
        self.last_lines[name] = last
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIsNone(data.get("stopped"))

    def test_must_fix_ordered_fix(self):
        self.run_course("must-fix-fix", finding("must fix", "fix", "FND-01"), "fix")

    def test_must_fix_ordered_not_known(self):
        self.run_course("must-fix-not-known", finding("must fix", "not-known", "FND-01"), "not-known")

    def test_must_fix_let_stand(self):
        self.run_course("must-fix-stands", finding("must fix", "stands", "FND-01"), "stands")

    def test_ask_ordered_fix(self):
        findings = MUST_STANDS + "\n" + finding("ask", "fix", "FND-02")
        self.run_course("ask-fix", findings, "fix")

    def test_ask_ordered_not_known(self):
        findings = MUST_STANDS + "\n" + finding("ask", "not-known", "FND-02")
        self.run_course("ask-not-known", findings, "not-known")

    def test_ask_let_stand(self):
        findings = MUST_STANDS + "\n" + finding("ask", "stands", "FND-02")
        self.run_course("ask-stands", findings, "stands")

    def test_note_ordered_fix(self):
        findings = MUST_STANDS + "\n" + finding("note", "fix", "FND-03")
        self.run_course("note-fix", findings, "fix")

    def test_note_ordered_not_known(self):
        findings = MUST_STANDS + "\n" + finding("note", "not-known", "FND-03")
        self.run_course("note-not-known", findings, "not-known")

    def test_note_let_stand(self):
        findings = MUST_STANDS + "\n" + finding("note", "stands", "FND-03")
        self.run_course("note-stands", findings, "stands")

    def test_all_weights_and_outcomes_in_one_settlement(self):
        findings = (
            finding("must fix", "fix", "FND-01")
            + "\n" + finding("ask", "stands", "FND-02")
            + "\n" + finding("note", "fix", "FND-03")
            + "\n### FND-04 A fact still open\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"240 study room bookings a month\"\n"
            "- **Why:** The count is not known.\n- **Status:** open\n"
            "- **Settled:** not-known: sponsor, OPQ-02\n"
            + SETTLED_BY
        )
        self.walk_to_stop(findings)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.asked()["skill"], "shape-item")
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        if "## Open questions" not in text:
            text += QUESTION
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** fixed\n",
            ),
            encoding="utf-8",
        )
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels.",
            "result": "The count still holds.",
            "against": "FND-01: put the later words in; FND-03: put the later words in",
        }]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.closing_pass()
        text = self.next_text()
        last = [line for line in text.splitlines() if line.strip()][-1]
        self.last_lines["all-in-one"] = last
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIsNone(data.get("stopped"))
