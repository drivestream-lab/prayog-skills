"""V2: a passed paper comes to rest."""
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
SAYS_OLD = "When staff move a booking, the member is told."
SAYS_NEW = "When staff move a booking, the member is told the same day."
RULE = "Say how often the desk is asked."

FINDING = (
    "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"policy review\"\n"
    "- **Why:** The out of scope line is short.\n- **Status:** open\n"
)

ASK_CHOICE = (
    "### FND-02 A smaller version\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The paper does not ask whether a smaller version would do.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind choice.\n"
    "- **Status:** open\n"
)
ASK_FACT = (
    "### FND-03 How often the desk is asked\n- **Attribute:** BRF-J04\n"
    "- **Weight:** ask\n- **Quote:** \"30 hours a month\"\n"
    "- **Why:** The paper does not ask how often the desk is asked.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind fact.\n"
    "- **Status:** open\n"
)
NOTE_A = (
    "### FND-04 The desk count\n- **Attribute:** BRF-J06\n"
    "- **Weight:** note\n- **Quote:** \"policy review\"\n"
    "- **Why:** The reason can name the later paper.\n"
    f"- **Rule:** {RULE}\n- **Status:** open\n"
)
NOTE_B = (
    "### FND-05 The hall line\n- **Attribute:** BRF-J06\n"
    "- **Weight:** note\n- **Quote:** \"event hall\"\n"
    "- **Why:** The hall can wait for the later paper.\n"
    "- **Rule:** Name the later paper on the hall line.\n- **Status:** open\n"
)
NOTE_C = (
    "### FND-06 The branch line\n- **Attribute:** BRF-J06\n"
    "- **Weight:** note\n- **Quote:** \"other branches\"\n"
    "- **Why:** The branches can wait for the later paper.\n"
    "- **Rule:** Name the later paper on the branch line.\n- **Status:** open\n"
)
ASK_LIMIT = (
    "### FND-02 The cancellation limit\n- **Attribute:** BRF-J04\n"
    "- **Weight:** ask\n- **Quote:** \"under 8 in 100 bookings\"\n"
    "- **Why:** Only the owner can settle the limit.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind limit.\n"
    "- **Status:** open\n"
)
ASK_WRITER = (
    "### FND-07 A product choice\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"policy review later\"\n"
    "- **Why:** The writing role can choose the wording.\n"
    "- **Rule:** Ask product. Owner product. Kind choice.\n"
    "- **Status:** open\n"
)
PAIR = (
    "### FND-08 The limit words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"6 in 100\"\n"
    "- **Why:** The owner asked for 6.\n- **Status:** open\n"
    f"- **Replace:** {LIMIT_NEW}\n- **With:** {LIMIT_OLD}\n"
)
MUST_OPEN = (
    "### FND-08 The limit words\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"6 in 100\"\n"
    "- **Why:** The owner asked for 6.\n- **Status:** open\n"
)
SETTLED_FIX = MUST_OPEN + (
    "- **Settled:** fix: put the owner's limit back\n"
    "- **Settled by:** senior-product, by a person, 2026-12-29\n"
)

ASSUMED = """
## Open questions

### OPQ-01 How soon is a moved booking told?
- **Owner:** sponsor
- **Kind:** fact
- **Options:** (a) Within 1 hour. (b) Within 1 day.
- **Weighing:** (a) Gain: the member can act. Cost: staff must send it. Example: a room moved at 10:00 is told by 11:00. (b) Gain: less desk work. Cost: the member may arrive to a moved room. Example: a room moved at 10:00 is told the next day.
- **Recommendation:** (a) Within 1 hour.
- **Reason:** no basis found
- **Answer:** (a) Within 1 hour.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-28
- **Status:** assumed
"""


class PassedPaperRests(unittest.TestCase):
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

    def run_cmd(self, argv, stdin="", root=None):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(root or self.root)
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

    def next_json(self, root=None):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"], root=root)
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def next_text(self, root=None):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"], root=root)
        self.assertEqual(code, 0, err + out)
        return out

    def last_line(self, root=None):
        text = self.next_text(root=root)
        return [line for line in text.splitlines() if line.strip()][-1]

    def asked(self, root=None):
        data = self.next_json(root=root)
        self.assertNotEqual(data.get("stopped"), "review_rounds", data)
        return data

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

    def walk_to_pass(self, findings, extra=""):
        self.set_status("draft")
        if extra:
            self.brief.write_text(self.brief.read_text(encoding="utf-8") + extra, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        self.write_review(FINDING, rnd=1, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.asked()
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        held = FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n") + findings
        self.write_review(held, rnd=2, verdict="pass")
        given = dict(STDIN_REVIEW, outcome="pass", must_fix=0)
        self.assertEqual(self.record(self.review, given)[0], 0)
        self.asked()

    def listed_ids(self, data):
        rows = data.get("listed") or data.get("rest_list") or data.get("approver_list") or []
        return {row.get("id") for row in rows}

    def five_findings(self):
        return ASK_CHOICE + "\n" + ASK_FACT + "\n" + NOTE_A + "\n" + NOTE_B + "\n" + NOTE_C

    def test_course_1_pass_with_asks_and_notes_goes_on_and_lists_them(self):
        self.walk_to_pass(self.five_findings())
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertEqual(
            self.listed_ids(data),
            {"FND-02", "FND-03", "FND-04", "FND-05", "FND-06"},
        )
        held = {row.get("id") for row in data.get("holds_approval") or []}
        self.assertFalse(held & {"FND-02", "FND-03", "FND-04", "FND-05", "FND-06"})
        self.last_course_1 = self.last_line()

    def test_course_2_own_words_refused_and_word_for_word_needs_no_check(self):
        self.walk_to_pass(self.five_findings())
        self.assertEqual(self.asked()["skill"], "write-requirements")
        text = self.brief.read_text(encoding="utf-8").replace(SAYS_OLD, SAYS_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "BHV-01",
            "case": "Staff move a booking.",
            "result": "The member is told the same day.",
            "against": "FND-04: The desk count",
        }]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 2, err + out)
        self.assertIn("list", (err + out).lower())
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(SAYS_NEW, SAYS_OLD, 1),
            encoding="utf-8",
        )
        text = self.brief.read_text(encoding="utf-8")
        if RULE not in text:
            text = text.replace(
                "- **About:** EXP-03\n",
                "- **About:** EXP-03\n\n"
                "### BHV-02 The desk count is known\n"
                f"- **Says:** {RULE}\n"
                "- **Source:** intake\n"
                "- **About:** EXP-01\n",
                1,
            )
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                f"- **Rule:** {RULE}\n- **Status:** open\n",
                f"- **Rule:** {RULE}\n- **Status:** accepted\n",
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertNotEqual(data.get("skill"), "review-paper")
        self.last_course_2 = self.last_line()

    def test_course_3_ask_on_a_limit_holds_then_one_check_and_rest(self):
        self.walk_to_pass(ASK_LIMIT)
        data = self.asked()
        held = data.get("holds_approval") or []
        self.assertTrue(any(row.get("id") == "FND-02" for row in held), held)
        self.assertNotEqual(data.get("skill"), "write-requirements")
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
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review("", rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.last_course_3 = self.last_line()

    def test_course_4_new_ask_for_the_writer_goes_on_the_list(self):
        self.walk_to_pass(ASK_LIMIT)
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
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review(ASK_WRITER, rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIn("FND-07", self.listed_ids(data))
        held = {row.get("id") for row in data.get("holds_approval") or []}
        self.assertNotIn("FND-07", held)
        self.last_course_4 = self.last_line()

    def test_course_5_owner_answers_differently_then_one_check_and_rest(self):
        self.walk_to_pass("", extra=ASSUMED)
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) Within 1 hour.\n"
            "- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-28\n"
            "- **Status:** assumed\n",
            "- **Answer:** (b) Within 1 day.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-29\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** (a) Within 1 hour. product, by an agent, 2026-12-28\n",
        )
        text = text.replace(
            "- **Options:** (a) Within 1 hour. (b) Within 1 day.\n"
            "- **Weighing:** (a) Gain: the member can act. Cost: staff must send it. Example: a room moved at 10:00 is told by 11:00. (b) Gain: less desk work. Cost: the member may arrive to a moved room. Example: a room moved at 10:00 is told the next day.\n"
            "- **Recommendation:** (a) Within 1 hour.\n"
            "- **Reason:** no basis found\n",
            "",
        )
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF, questions=1)
        given["tried"] = [{
            "id": "OPQ-01",
            "case": "Staff move a booking.",
            "result": "The member is told within 1 day.",
            "against": "OPQ-01: (b) Within 1 day.",
        }]
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review("", rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.last_course_5 = self.last_line()

    def test_course_6_must_fix_with_exact_words_or_the_senior_role(self):
        self.walk_to_pass("")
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
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review(PAIR, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.asked()["skill"], "shape-item")
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n"),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.last_course_6a = self.last_line()

        self.tearDown()
        self.setUp()
        self.walk_to_pass("")
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        text += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review(MUST_OPEN, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        data = self.asked()
        self.assertEqual(data["skill"], "settle-paper")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n",
                "- **Status:** open\n"
                "- **Settled:** fix: put the owner's limit back\n"
                "- **Settled by:** senior-product, by a person, 2026-12-29\n",
            ),
            encoding="utf-8",
        )
        time.sleep(1.1)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.asked()["skill"], "shape-item")
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n"),
            encoding="utf-8",
        )
        given2 = dict(STDIN_BRIEF)
        given2["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The old count holds.",
            "against": "FND-08: put the owner's limit back",
        }]
        self.assertEqual(self.record(self.brief, given2)[0], 0)
        data = self.asked()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(
            SETTLED_FIX.replace("- **Status:** open\n", "- **Status:** fixed\n"),
            rnd=4,
            verdict="pass",
        )
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.last_course_6b = self.last_line()

    def test_course_7_settled_second_look_goes_on(self):
        self.walk_to_pass("")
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
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review(PAIR, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.asked()["skill"], "shape-item")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review(PAIR, rnd=4, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        data = self.asked()
        self.assertEqual(data["skill"], "settle-paper")
        self.assertNotEqual(data.get("stopped"), "review_rounds")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n",
                "- **Status:** open\n"
                "- **Settled:** fix: put the owner's limit back\n"
                "- **Settled by:** senior-product, by an agent, 2026-12-29\n",
            ),
            encoding="utf-8",
        )
        time.sleep(1.1)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        data = self.asked()
        self.assertEqual(data["skill"], "shape-item")
        self.assertNotEqual(data.get("stopped"), "review_rounds")
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n"),
            encoding="utf-8",
        )
        given2 = dict(STDIN_BRIEF)
        given2["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The old count holds.",
            "against": "FND-08: put the owner's limit back",
        }]
        self.assertEqual(self.record(self.brief, given2)[0], 0)
        data = self.asked()
        self.assertEqual(data["skill"], "review-paper")
        self.assertIsNone(data.get("stopped"))
        self.write_review(
            PAIR.replace("- **Status:** open\n", "- **Status:** fixed\n")
            + "- **Settled:** fix: put the owner's limit back\n"
            + "- **Settled by:** senior-product, by an agent, 2026-12-29\n",
            rnd=5,
            verdict="pass",
        )
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIsNone(data.get("stopped"))
        self.last_course_7 = self.last_line()

    def test_course_8_the_list_survives_overwrite_and_a_fresh_clone(self):
        self.walk_to_pass(self.five_findings())
        data = self.asked()
        self.assertEqual(
            self.listed_ids(data),
            {"FND-02", "FND-03", "FND-04", "FND-05", "FND-06"},
        )
        self.write_review("", rnd=3, verdict="pass")
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertEqual(
            self.listed_ids(data),
            {"FND-02", "FND-03", "FND-04", "FND-05", "FND-06"},
        )
        subprocess.run(["git", "add", "."], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", "listed"],
            cwd=self.root, check=True, capture_output=True,
        )
        clone = Path(tempfile.mkdtemp())
        subprocess.run(
            ["git", "clone", str(self.root), str(clone / "copy")],
            check=True, capture_output=True,
        )
        data = self.next_json(root=clone / "copy")
        self.assertEqual(
            self.listed_ids(data),
            {"FND-02", "FND-03", "FND-04", "FND-05", "FND-06"},
        )
        self.last_course_8 = self.last_line(root=clone / "copy")
        shutil.rmtree(clone)

    def test_w2_mended_points_leave_the_list_and_a_clone_agrees(self):
        self.set_status("draft")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        self.set_status("in-review")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        self.write_review(ASK_CHOICE + "\n" + NOTE_A, rnd=1, verdict="pass")
        given = dict(STDIN_REVIEW, outcome="pass", must_fix=0, notes=1)
        self.assertEqual(self.record(self.review, given)[0], 0)
        self.asked()
        text = self.brief.read_text(encoding="utf-8")
        if RULE not in text:
            text = text.replace(
                "- **About:** EXP-03\n",
                "- **About:** EXP-03\n\n"
                "### BHV-02 The desk count is known\n"
                f"- **Says:** {RULE}\n"
                "- **Source:** intake\n"
                "- **About:** EXP-01\n",
                1,
            )
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n", "- **Status:** accepted\n",
            ),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.asked()
        held = (
            ASK_CHOICE.replace("- **Status:** open\n", "- **Status:** accepted\n")
            + NOTE_A.replace("- **Status:** open\n", "- **Status:** accepted\n")
            + NOTE_C
        )
        self.write_review(held, rnd=2, verdict="pass")
        self.assertEqual(self.record(self.review, given)[0], 0)
        data = self.asked()
        self.assertEqual(self.listed_ids(data), {"FND-06"})
        printed = self.next_text()
        self.assertEqual(printed.count("FND-06"), 1, printed)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", "listed"],
            cwd=self.root, check=True, capture_output=True,
        )
        clone = Path(tempfile.mkdtemp())
        subprocess.run(
            ["git", "clone", str(self.root), str(clone / "copy")],
            check=True, capture_output=True,
        )
        data = self.next_json(root=clone / "copy")
        self.assertEqual(self.listed_ids(data), {"FND-06"})
        cloned = self.next_text(root=clone / "copy")
        self.assertEqual(cloned.count("FND-06"), 1, cloned)
        shutil.rmtree(clone)

    def test_w2_a_carried_order_leaves_the_list(self):
        self.walk_to_pass(NOTE_A)
        self.assertIn("FND-04", self.listed_ids(self.asked()))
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
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        settled_note = NOTE_A + (
            "- **Settled:** fix: put the later words in\n"
            "- **Settled by:** senior-product, by a person, 2026-12-29\n"
        )
        self.write_review(MUST_OPEN + "\n" + settled_note, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.asked()["skill"], "settle-paper")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                "- **Status:** open\n",
                "- **Status:** open\n"
                "- **Settled:** fix: put the owner's limit back\n"
                "- **Settled by:** senior-product, by a person, 2026-12-29\n",
                1,
            ),
            encoding="utf-8",
        )
        time.sleep(1.1)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.asked()["skill"], "shape-item")
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1).replace(
                OLD, NEW, 1,
            ),
            encoding="utf-8",
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n"),
            encoding="utf-8",
        )
        given2 = dict(STDIN_BRIEF)
        given2["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The old count holds.",
            "against": "FND-08: put the owner's limit back; FND-04: put the later words in",
        }]
        self.assertEqual(self.record(self.brief, given2)[0], 0)
        self.assertEqual(self.asked()["skill"], "review-paper")
        self.write_review(
            MUST_OPEN.replace("- **Status:** open\n", "- **Status:** fixed\n")
            + "- **Settled:** fix: put the owner's limit back\n"
            + "- **Settled by:** senior-product, by a person, 2026-12-29\n"
            + NOTE_A.replace("- **Status:** open\n", "- **Status:** fixed\n")
            + "- **Settled:** fix: put the later words in\n"
            + "- **Settled by:** senior-product, by a person, 2026-12-29\n",
            rnd=4,
            verdict="pass",
        )
        self.assertEqual(
            self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0],
            0,
        )
        data = self.asked()
        self.assertNotIn("FND-04", self.listed_ids(data))
        self.assertNotIn("FND-08", self.listed_ids(data))
