"""N2: a repair whose words are settled needs no further review."""
import io
import json
import os
import shutil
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


OLD = "Member cancellations stay under 8 in 100 bookings."
NEW = "Member cancellations stay under 8 in 100 bookings, counted from the booking records."
OLD2 = "A booking is 1 or 2 hours long, at most 7 days ahead."
NEW2 = "A booking is 1 or 2 hours long, at most 7 days ahead, at the Central branch."
DROP = "The event hall, other branches, and fines for no-shows, because those need a separate policy review."


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class SettledRepair(unittest.TestCase):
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
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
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

    def write_review(self, findings: str, rnd=1, verdict="send-back"):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def pair(self, ident, replace, with_, why="OPQ-01 already settles this."):
        return (
            f"### {ident} Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Cancellations\"\n"
            f"- **Why:** {why}\n- **Status:** open\n"
            f"- **Replace:** {replace}\n- **With:** {with_}\n"
        )

    def codes(self):
        return {f.code: f.detail for f in checker.check(self.review)}

    def test_review_run_keeps_the_checksum_of_the_paper_it_read(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair("FND-01", OLD, NEW))
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        data = json.loads(sorted((self.root / "runs").rglob("*.json"), key=lambda p: p.name)[-1].read_text())
        self.assertEqual(len(data.get("read_sha") or ""), 64)

    def test_one_pair_without_the_other_is_reported(self):
        self.write_review(
            "### FND-01 Half a pair\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Cancellations\"\n- **Why:** OPQ-01.\n"
            "- **Status:** open\n- **Replace:** " + OLD + "\n"
        )
        self.assertIn("REV-M09", self.codes())

    def test_replace_not_found_exactly_once_is_reported(self):
        self.write_review(self.pair("FND-01", "words that are not in the paper", NEW))
        self.assertIn("REV-M09", self.codes())

    def test_replace_inside_a_limit_is_reported(self):
        self.write_review(self.pair("FND-01", OLD, NEW))
        self.assertIn("REV-M09", self.codes())

    def test_a_number_in_with_that_the_paper_does_not_hold_is_reported(self):
        self.write_review(self.pair(
            "FND-01",
            "because those need a separate policy review.",
            "because those need a separate policy review of 99 weeks.",
        ))
        self.assertIn("REV-M09", self.codes())

    def test_a_lawful_pair_on_out_of_scope_passes_check(self):
        self.write_review(self.pair(
            "FND-01",
            "because those need a separate policy review.",
            "because those need a separate policy review later.",
        ))
        self.assertEqual([f.line() for f in checker.check(self.review)], [])

    def test_next_names_the_writer_when_every_open_must_fix_has_the_pair(self):
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair(
            "FND-01",
            "because those need a separate policy review.",
            "because those need a separate policy review later.",
        ))
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("shape-item (product)", out)

    def apply_and_fix(self, replace, with_):
        text = self.brief.read_text(encoding="utf-8")
        if with_ == "-":
            text = text.replace(replace, "", 1)
        else:
            text = text.replace(replace, with_, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace("- **Status:** open", "- **Status:** fixed")
        self.review.write_text(review, encoding="utf-8")

    def test_one_pair_then_the_paper_counts_as_passed(self):
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair("FND-01", old, new))
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.apply_and_fix(old, new)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("review-paper (reviewer)", out)
        self.assertIn("write-requirements (product)", out)

    def test_two_pairs_then_the_paper_counts_as_passed(self):
        a_old, a_new = "because those need a separate policy review.", "because those need later."
        b_old, b_new = "The event hall, other branches", "The event hall"
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        findings = self.pair("FND-01", a_old, a_new) + "\n" + self.pair("FND-02", b_old, b_new)
        self.write_review(findings)
        self.assertEqual(self.record(self.review, {**STDIN_REVIEW, "must_fix": 2})[0], 0)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(a_old, a_new, 1).replace(b_old, b_new, 1)
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(self.review.read_text(encoding="utf-8").replace("- **Status:** open", "- **Status:** fixed"), encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("write-requirements (product)", out)

    def test_words_only_taken_out_count_as_passed(self):
        old = "The event hall, other branches, and fines for no-shows, because those need a separate policy review."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair("FND-01", old, "-"))
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.apply_and_fix(old, "-")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("write-requirements (product)", out)

    def test_a_pair_and_one_further_change_does_not_pass(self):
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair("FND-01", old, new))
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.apply_and_fix(old, new)
        text = self.brief.read_text(encoding="utf-8").replace("6 weeks", "7 weeks")
        self.brief.write_text(text, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        given["tried"] = [{
            "id": "LIM-01",
            "case": "x",
            "result": "y",
            "against": "LIM-01",
        }]
        # appetite change is not a tried item; record should still succeed
        code, out, err = self.record(self.brief, STDIN_BRIEF)
        self.assertEqual(code, 0, err + out)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("review-paper (reviewer)", out)
        self.assertIn("needs another look", out.lower())

    def test_a_mixed_list_does_not_pass(self):
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        findings = self.pair("FND-01", old, new) + (
            "\n### FND-02 No pair\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Problem\"\n- **Why:** A gap.\n"
            "- **Status:** open\n"
        )
        self.write_review(findings)
        self.assertEqual(self.record(self.review, {**STDIN_REVIEW, "must_fix": 2})[0], 0)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(old, new, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n- **Replace:**",
            "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n- **Replace:**",
            1,
        )
        self.review.write_text(review, encoding="utf-8")
        given = dict(STDIN_BRIEF)
        code, out, err = self.record(self.brief, given)
        self.assertEqual(code, 0, err + out)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertIn("shape-item (product)", out)
        self.assertIn("FND-02", out)
        self.assertNotIn("write-requirements (product)", out)

    def test_the_last_allowed_round_can_pass_by_repair(self):
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair("FND-01", old, new), rnd=2)
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.apply_and_fix(old, new)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("stopped: review_rounds", out)
        self.assertIn("write-requirements (product)", out)

    def test_asks_and_notes_are_handled_as_after_any_pass(self):
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        findings = self.pair("FND-01", old, new) + (
            "\n### FND-02 A note\n- **Attribute:** BRF-J04\n"
            "- **Weight:** note\n- **Quote:** \"Problem\"\n- **Why:** A suggestion.\n"
            "- **Status:** open\n- **Rule:** Say how often.\n"
        )
        self.write_review(findings)
        self.assertEqual(self.record(self.review, {**STDIN_REVIEW, "notes": 1})[0], 0)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(old, new, 1)
        self.brief.write_text(text, encoding="utf-8")
        review = self.review.read_text(encoding="utf-8").replace(
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n- **Replace:**",
            "- **Why:** OPQ-01 already settles this.\n- **Status:** fixed\n- **Replace:**",
            1,
        )
        self.review.write_text(review, encoding="utf-8")
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("shape-item (product)", out)

    def test_next_lists_the_repair_for_the_approver(self):
        old = "because those need a separate policy review."
        new = "because those need a separate policy review later."
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        time.sleep(1.1)
        self.write_review(self.pair("FND-01", old, new))
        self.assertEqual(self.record(self.review, STDIN_REVIEW)[0], 0)
        time.sleep(1.1)
        self.apply_and_fix(old, new)
        self.assertEqual(self.record(self.brief, STDIN_BRIEF)[0], 0)
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertIn("FND-01", out)
        self.assertIn(new, out)
        code, blob, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        data = json.loads(blob)
        self.assertTrue(data.get("repairs"))

    def test_the_review_skill_writes_the_pair_only_when_answers_settle_it(self):
        text = skill("review-paper")
        self.assertIn("Replace", text)
        self.assertIn("With", text)
