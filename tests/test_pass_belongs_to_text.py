"""Q1: a pass belongs to the text that was read. Fourteen courses from the first version on."""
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
MEASURE_OLD = "70% of study room bookings are made by members without staff, read 8 weeks after launch."
MEASURE_NEW = "80% of study room bookings are made by members without staff, read 8 weeks after launch."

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

ASK = (
    "### FND-02 How large the problem is today\n- **Attribute:** BRF-J02\n"
    "- **Weight:** ask\n- **Quote:** \"240 study room bookings a month\"\n"
    "- **Why:** The paper does not ask whether a smaller version would do.\n"
    "- **Rule:** Ask the sponsor: would a smaller version do? Owner sponsor. Kind choice.\n"
    "- **Status:** open\n"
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
- **Recommendation:** (a) Keep 8 in 100.
- **Answer:** Keep 8 in 100.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""

ASK_QUESTION = """
## Open questions

### OPQ-01 Ask the sponsor: would a smaller version do?
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Keep the full work. (b) A smaller first release.
- **Weighing:**
  (a) Gives: the desk load falls as asked. Costs: more to build. Example: members book every room.
  (b) Gives: less to build. Costs: staff still take some bookings. Example: only Central books alone.
- **Recommendation:** (a) Keep the full work.
- **Status:** open
"""


class PassBelongsToText(unittest.TestCase):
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

    def first_brief(self, extra=""):
        self.set_status(self.brief, "draft")
        if extra:
            self.brief.write_text(self.brief.read_text(encoding="utf-8") + extra, encoding="utf-8")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.set_status(self.brief, "in-review")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.next_json()["skill"], "review-paper")

    def send_back_and_fix(self):
        self.write_review(self.review, "brief", FINDING, rnd=1, verdict="send-back")
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        text = self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.next_json()["skill"], "review-paper")

    def pass_brief(self, extra="", notes=0, asks=0):
        self.write_review(self.review, "brief", FINDING.replace("- **Status:** open\n", "- **Status:** fixed\n") + extra, rnd=2, verdict="pass")
        given = dict(STDIN_REVIEW, outcome="pass", must_fix=0, notes=notes, asks=asks)
        code, out, err = self.record(self.review, given)
        self.assertEqual(code, 0, err + out)

    def writer_after_pass(self, given=None):
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements", None))
        if data.get("skill") == "shape-item":
            code, out, err = self.record(self.brief, given or STDIN_BRIEF)
            self.assertEqual(code, 0, err + out)

    def walk_brief_to_pass(self, extra_on_pass="", notes=0, asks=0, assumed=False):
        self.first_brief(ASSUMED if assumed else "")
        self.send_back_and_fix()
        self.pass_brief(extra_on_pass, notes=notes, asks=asks)
        self.writer_after_pass(dict(STDIN_BRIEF, questions=1 if assumed else 0))

    def start_prd(self, status="in-review"):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.prd)
        self.set_status(self.prd, "draft")
        payload = dict(STDIN_PRD, journey=JOURNEY)
        code, out, err = self.record(self.prd, payload)
        self.assertEqual(code, 0, err + out)
        if status != "draft":
            self.set_status(self.prd, "in-review")
            code, out, err = self.record(self.prd, payload)
            self.assertEqual(code, 0, err + out)
        return payload

    def pass_prd(self, payload):
        self.write_review(self.prd_review, "prd", "", rnd=1, verdict="pass")
        code, out, err = self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", None))
        if data.get("skill") == "write-requirements":
            code, out, err = self.record(self.prd, payload)
            self.assertEqual(code, 0, err + out)

    def test_01_pass_then_nothing_changed_the_lane_goes_on(self):
        self.walk_brief_to_pass()
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_02_pass_then_each_proven_change_needs_no_check(self):
        self.walk_brief_to_pass(NOTE, notes=1)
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
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

        self.tearDown()
        self.setUp()
        self.walk_brief_to_pass(assumed=True)
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace(
            "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed\n",
            "- **Decided by:** sponsor, by a person, 2026-12-29\n- **Status:** confirmed\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

        self.tearDown()
        self.setUp()
        self.walk_brief_to_pass(ASK, asks=1)
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + ASK_QUESTION, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                ASK, ASK.replace("- **Status:** open\n", "- **Status:** accepted\n")
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")

        self.tearDown()
        self.setUp()
        self.walk_brief_to_pass(NOTE + "\n" + ASK, notes=1, asks=1)
        text = self.brief.read_text(encoding="utf-8") + ASK_QUESTION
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
        review = self.review.read_text(encoding="utf-8")
        review = review.replace("- **Status:** open\n- **Rule:** Say how often", "- **Status:** accepted\n- **Rule:** Say how often")
        review = review.replace(ASK, ASK.replace("- **Status:** open\n", "- **Status:** accepted\n"))
        self.review.write_text(review, encoding="utf-8")
        code, out, err = self.record(self.brief, dict(STDIN_BRIEF, questions=1))
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")

        self.tearDown()
        self.setUp()
        self.walk_brief_to_pass()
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
        pair = (
            "### FND-03 The limit words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"6 in 100\"\n"
            "- **Why:** The owner asked for 6.\n- **Status:** open\n"
            f"- **Replace:** {LIMIT_NEW}\n- **With:** {LIMIT_OLD}\n"
        )
        self.write_review(self.review, "brief", pair, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIsNone(data.get("stopped"))

    def test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check(self):
        self.walk_brief_to_pass(NOTE, notes=1)
        text = self.brief.read_text(encoding="utf-8") + "\nSay how often the desk is asked.\n"
        text = text.replace("Two desk staff leave in February.", "Two desk staff leave in March.")
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "EXP-01",
            "case": "A member books.",
            "result": "The count holds.",
            "against": "FND-02: A suggestion.",
        }]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_04_pass_then_a_limit_changed_on_its_owners_answer(self):
        self.walk_brief_to_pass(assumed=True)
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace("- **Answer:** Keep 8 in 100.\n", "- **Answer:** Tighten to 6 in 100.\n")
        text = text.replace("- **Source:** recommendation\n", "- **Source:** owner\n")
        text = text.replace(
            "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed\n",
            "- **Decided by:** sponsor, by a person, 2026-12-29\n- **Status:** confirmed\n",
        )
        text = text.replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF, questions=1)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "OPQ-01: Tighten to 6 in 100.",
        }, {
            "id": "OPQ-01",
            "case": "The owner tightens the limit.",
            "result": "The new words hold.",
            "against": "OPQ-01: Tighten to 6 in 100.",
        }]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        code, out, err = self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_05_pass_then_a_change_nothing_covers_is_refused(self):
        self.walk_brief_to_pass()
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "EXP-01: 70% of study room bookings are made by members without staff",
        }]
        code, out, err = self.record(self.brief, given)
        blob = err + out
        self.assertEqual(code, 2, blob)
        self.assertIn("LIM-01", blob)

    def test_06_the_check_returns_an_order_then_settling_if_it_stays_open(self):
        self.walk_brief_to_pass()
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
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        self.assertEqual(self.next_json()["skill"], "review-paper")
        pair = (
            "### FND-03 The limit words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"6 in 100\"\n"
            "- **Why:** The owner asked for 6.\n- **Status:** open\n"
            f"- **Replace:** {LIMIT_NEW}\n- **With:** {LIMIT_OLD}\n"
        )
        self.write_review(self.review, "brief", pair, rnd=3, verdict="send-back")
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(LIMIT_NEW, LIMIT_OLD, 1), encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
            encoding="utf-8",
        )
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertIsNone(data.get("stopped"))
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        self.assertIsNone(data.get("stopped"))
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

        self.tearDown()
        self.setUp()
        self.walk_brief_to_pass()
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
        self.write_review(self.review, "brief", pair, rnd=3, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertIsNone(data.get("stopped"))
        self.write_review(self.review, "brief", pair, rnd=4, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "settle-paper")
        self.assertIsNone(data.get("stopped"))

        self.tearDown()
        self.setUp()
        self.first_brief()
        self.send_back_and_fix()
        self.write_review(
            self.review,
            "brief",
            FINDING.replace("- **Status:** open\n", "- **Status:** open\n")
            + "- **Settled:** fix: put the later words in\n"
            + "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
            rnd=2,
            verdict="send-back",
        )
        # rebuild a settled paper then pass, then change, then miss the order twice
        self.write_review(self.review, "brief", FINDING, rnd=2, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        settled = FINDING + "- **Settled:** fix: put the later words in\n- **Settled by:** senior-product, by an agent, 2026-12-28\n"
        self.write_review(self.review, "brief", settled, rnd=2, verdict="send-back")
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        self.brief.write_text(self.brief.read_text(encoding="utf-8").replace(OLD, NEW, 1), encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        self.pass_brief()
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        text += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual(self.next_json()["skill"], "shape-item")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "said: sponsor, 2026-12-29: The limit is 6 in 100.",
        }]
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.assertEqual(self.next_json()["skill"], "review-paper")
        self.write_review(self.review, "brief", pair, rnd=4, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        self.assertEqual(self.next_json()["skill"], "shape-item")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertIsNone(data.get("stopped"))
        self.write_review(self.review, "brief", pair, rnd=5, verdict="send-back")
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        data = self.next_json()
        self.assertEqual(data.get("person_settles"), "senior-product")
        self.assertTrue(data.get("stopped"), data)

    def test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check(self):
        self.walk_brief_to_pass()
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
        self.write_review(self.review, "brief", ASK, rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0, asks=1))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + ASK_QUESTION, encoding="utf-8")
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** accepted\n", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.record(self.brief, dict(STDIN_BRIEF, questions=1))[0], 0)
        data = self.next_json()
        self.assertNotEqual(data.get("skill"), "review-paper")

    def test_08_the_second_writer_changes_the_first_paper(self):
        for stage in ("writing", "in-review", "passed"):
            with self.subTest(stage=stage):
                self.tearDown()
                self.setUp()
                self.walk_brief_to_pass()
                payload = self.start_prd("draft" if stage == "writing" else "in-review")
                if stage == "passed":
                    self.pass_prd(payload)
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
                data = self.next_json()
                self.assertEqual(data["skill"], "review-paper")
                self.assertEqual(data.get("paper"), "review")
                self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
                self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
                data = self.next_json()
                if data.get("skill") == "shape-item":
                    self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
                    data = self.next_json()
                if stage == "writing":
                    self.assertEqual(data["skill"], "write-requirements")
                    self.assertEqual(data.get("paper"), "prd")
                elif stage == "in-review":
                    self.assertEqual(data["skill"], "review-paper")
                    self.assertEqual(data.get("paper"), "review")
                    self.write_review(self.prd_review, "prd", "", rnd=2, verdict="pass")
                    self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
                    data = self.next_json()
                    self.assertIn(data.get("skill"), ("write-requirements", None))
                    if data.get("skill") == "write-requirements":
                        self.assertEqual(self.record(self.prd, dict(STDIN_PRD, journey=JOURNEY))[0], 0)
                        data = self.next_json()
                    self.assertIsNone(data.get("skill"))
                else:
                    self.assertEqual(data["skill"], "review-paper")
                    self.assertEqual(data.get("paper"), "review")
                    self.write_review(self.prd_review, "prd", "", rnd=2, verdict="pass")
                    self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
                    data = self.next_json()
                    self.assertIn(data.get("skill"), ("write-requirements", None))
                    if data.get("skill") == "write-requirements":
                        self.assertEqual(self.record(self.prd, dict(STDIN_PRD, journey=JOURNEY))[0], 0)
                        data = self.next_json()
                    self.assertIsNone(data.get("skill"))

    def test_09_both_papers_changed_at_once(self):
        self.walk_brief_to_pass()
        payload = self.start_prd()
        self.pass_prd(payload)
        brief = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        brief += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(brief, encoding="utf-8")
        prd = self.prd.read_text(encoding="utf-8").replace(
            "A member holds at most 2 upcoming bookings (FCT-02).",
            "A member holds at most 3 upcoming bookings (FCT-02).",
        )
        self.prd.write_text(prd, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "said: sponsor, 2026-12-29: The limit is 6 in 100.",
        }]
        self.assertEqual(self.record(self.brief, given)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertEqual(data.get("paper"), "review")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        self.assertEqual(data.get("paper"), "prd")
        prd_given = dict(STDIN_PRD, journey=JOURNEY)
        prd_given["tried"] = [{
            "id": "RUL-03",
            "case": "A member holds three bookings.",
            "result": "The new count holds.",
            "against": "said: product, 2026-12-29: A member holds at most 3 upcoming bookings.",
        }]
        self.prd.write_text(
            self.prd.read_text(encoding="utf-8") + "\nsaid: product, 2026-12-29. A member holds at most 3 upcoming bookings.\n",
            encoding="utf-8",
        )
        code, out, err = self.record(self.prd, prd_given)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(self.prd_review, "prd", "", rnd=2, verdict="pass")
        self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", None))
        if data.get("skill") == "write-requirements":
            self.assertEqual(self.record(self.prd, prd_given)[0], 0)
            data = self.next_json()
        self.assertIsNone(data.get("skill"))

    def test_10_a_review_of_the_second_paper_read_the_changed_first_paper(self):
        self.walk_brief_to_pass()
        payload = self.start_prd()
        brief = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        brief += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(brief, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "said: sponsor, 2026-12-29: The limit is 6 in 100.",
        }]
        self.assertEqual(self.record(self.brief, given)[0], 0)
        self.write_review(self.prd_review, "prd", "", rnd=1, verdict="pass")
        self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.assertEqual(data.get("paper"), "review")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)
            data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", "review-paper", None))
        self.assertNotEqual(data.get("paper"), "brief")

    def test_11_a_paper_changed_while_its_own_review_runs(self):
        self.first_brief()
        self.send_back_and_fix()
        self.assertEqual(self.next_json()["skill"], "review-paper")
        self.write_review(self.review, "brief", "", rnd=2, verdict="pass")
        text = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "A member cancels twice.",
            "result": "The new count holds.",
            "against": "said: sponsor, 2026-12-29: The limit is 6 in 100.",
        }]
        text = self.brief.read_text(encoding="utf-8") + "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_12_an_approved_paper_changed_is_not_approved_until_approved_again(self):
        self.walk_brief_to_pass()
        self.set_status(self.brief, "approved")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")
        changed = self.brief.read_text(encoding="utf-8").replace(LIMIT_OLD, LIMIT_NEW, 1)
        changed += "\nsaid: sponsor, 2026-12-29. The limit is 6 in 100.\n"
        self.brief.write_text(changed, encoding="utf-8")
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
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
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("not approved", text.lower())
        self.set_status(self.brief, "approved")
        self.assertEqual(self.record(self.brief, given)[0], 0)
        data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_13_an_item_removed_and_text_changed_outside_any_item(self):
        self.walk_brief_to_pass()
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace("### RSK-01 Members confirm arrival\n- **Kind:** bet\n- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.\n", "")
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "RSK-01",
            "case": "The bet is gone.",
            "result": "The paper no longer holds it.",
            "against": "FND-01: The out of scope line is short.",
        }]
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, given)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

        self.tearDown()
        self.setUp()
        self.walk_brief_to_pass()
        text = self.brief.read_text(encoding="utf-8").replace(
            "Two desk staff leave in February.",
            "Two desk staff leave in March.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")
        self.write_review(self.review, "brief", "", rnd=3, verdict="pass")
        self.assertEqual(self.record(self.review, dict(STDIN_REVIEW, outcome="pass", must_fix=0))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("shape-item", "write-requirements"))
        if data.get("skill") == "shape-item":
            self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
            data = self.next_json()
        self.assertEqual(data["skill"], "write-requirements")

    def test_14_the_last_paper_lists_its_notes_for_the_approver(self):
        self.walk_brief_to_pass()
        payload = self.start_prd()
        self.write_review(
            self.prd_review,
            "prd",
            "### FND-01 A note\n- **Attribute:** PRD-J04\n"
            "- **Weight:** note\n- **Quote:** \"Staff.\"\n- **Why:** A suggestion.\n"
            "- **Status:** open\n- **Rule:** Name the member.\n",
            rnd=1,
            verdict="pass",
        )
        self.assertEqual(self.record(self.prd_review, dict(STDIN_REVIEW, outcome="pass", must_fix=0, notes=1))[0], 0)
        data = self.next_json()
        self.assertIn(data.get("skill"), ("write-requirements", None))
        if data.get("skill") == "write-requirements":
            self.assertEqual(self.record(self.prd, payload)[0], 0)
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("FND-01", text)
        self.assertIn("approving role", text)
        data = self.next_json()
        self.assertIsNone(data.get("skill"))
        blob = json.dumps(data)
        self.assertIn("FND-01", blob)
        self.assertEqual(data.get("approving_role"), "approver")
