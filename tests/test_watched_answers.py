"""VV-01 to VV-05: a watched answer stays watched, and the new cases can be scored."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402
from score import score as score_review  # noqa: E402
from score import score as score_shape  # noqa: E402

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

STDIN = {
    "skill": "write-requirements",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 2,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": {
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
    },
}

CONFIRMED_OPQ02 = (
    "- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n"
    "- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed"
)
ASSUMED_SAME = (
    "- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n"
    "- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** assumed"
)
ASSUMED_OTHER = (
    "- **Answer:** (b).\n- **Source:** recommendation\n"
    "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed"
)
CONFIRMED_OPQ01 = (
    "- **Answer:** (a).\n- **Source:** owner\n"
    "- **Decided by:** sponsor, by a person, 2026-12-28\n- **Status:** confirmed"
)
ASSUMED_OPQ01 = (
    "- **Answer:** (a).\n- **Source:** recommendation\n"
    "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed"
)

BAD_PASSED_ON = (
    "sponsor, by a person, 2026-12-28, passed on by product, agent",
    "sponsor, by a person, 2026-12-28, passed on by product, an agent",
    "sponsor, by a person, 2026-12-28, passed on by product, shape-item",
    "sponsor, by an agent, 2026-12-28, passed on by product",
)

BRIEF_BAD = {
    "evals/brief/cases/brief-passed-on-name-agent.toml": "BRF-M38",
    "evals/brief/cases/brief-passed-on-an-agent.toml": "BRF-M38",
    "evals/brief/cases/brief-passed-on-skill.toml": "BRF-M38",
    "evals/brief/cases/brief-passed-on-agent-decider.toml": "BRF-M38",
}
PRD_BAD = {
    "evals/prd/cases/prd-passed-on-name-agent.toml": "PRD-M40",
    "evals/prd/cases/prd-passed-on-an-agent.toml": "PRD-M40",
    "evals/prd/cases/prd-passed-on-skill.toml": "PRD-M40",
    "evals/prd/cases/prd-passed-on-agent-decider.toml": "PRD-M40",
}


def brief_text(body: str, status: str = "draft") -> str:
    return (
        f'+++\npaper = "brief"\nformat = 1\nid = "INIT-CLN-001"\n'
        f'status = "{status}"\n+++\n\n'
        + body
    )




class PassedOnFormats(unittest.TestCase):
    def test_the_four_passed_on_lines_are_refused_on_both_formats(self):
        for kind, code in (("brief", "BRF-M38"), ("prd", "PRD-M40")):
            pattern = next(a["pattern"] for a in formats.load(kind)["attribute"] if a["id"] == code)
            compiled = __import__("re").compile(pattern)
            for line in BAD_PASSED_ON:
                with self.subTest(kind=kind, line=line):
                    self.assertIsNone(compiled.search(line), line)
            self.assertIsNotNone(
                compiled.search("sponsor, by a person, 2026-12-28, passed on by product")
            )

    def test_the_new_mechanical_cases_give_their_own_code(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from form_lines import broken
        for name, code in {**BRIEF_BAD, **PRD_BAD}.items():
            with self.subTest(case=name):
                target = broken(code)
                self.assertIn(code, {f.code for f in checker.check(target)})

    def test_passed_on_by_product_still_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-passed-on-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


class WatchedAnswerSkills(unittest.TestCase):
    def test_review_paper_puts_the_exact_words_in_the_notes_rule(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("rule", text)
        self.assertIn("exact words", text)
        self.assertRegex(text, r"rule.{0,80}exact words|exact words.{0,80}rule")


    def test_the_writer_case_is_planted_and_passes_check(self):
        case = ROOT / "tests/carried/brief/cases/brief-measure-note-applied.toml"
        self.assertTrue(case.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])
            review = Path(tmp) / "w" / "items" / "INIT-LIB-001" / "brief-review.md"
            self.assertTrue(review.is_file())
            self.assertIn("under 1 minute", review.read_text(encoding="utf-8"))



class WatchedAnswerCases(unittest.TestCase):
    def test_measure_at_once_is_planted_where_the_intake_gives_no_clock(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-measure-at-once.toml", Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            intake = (Path(tmp) / "w" / "items" / "INIT-LIB-001" / "intake.md").read_text(encoding="utf-8")
        self.assertIn("at once", text)
        self.assertIn("in under 1 minute", text)
        self.assertIn("under a minute", intake)
        self.assertNotIn(
            "a staff member can cancel or move any booking at once",
            text,
        )

    def test_measure_settled_asks_for_a_note_whose_rule_holds_the_words(self):
        case = ROOT / "tests/carried/brief/cases/brief-measure-settled.toml"
        note = (
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 The measure can be read two ways\n"
            "- **Attribute:** BRF-J01\n- **Weight:** note\n"
            "- **Quote:** at once\n"
            "- **Why:** The owner's recorded words settle the clock.\n"
            "- **Rule:** under 1 minute\n"
            "- **Status:** open\n"
        )
        must_fix = note.replace("**Weight:** note", "**Weight:** must fix").replace(
            'verdict = "pass"', 'verdict = "send-back"'
        )
        no_rule = note.replace("- **Rule:** under 1 minute\n", "")
        with tempfile.TemporaryDirectory() as tmp:
            note_path = Path(tmp) / "note.md"
            fix_path = Path(tmp) / "fix.md"
            bare_path = Path(tmp) / "bare.md"
            note_path.write_text(note, encoding="utf-8")
            fix_path.write_text(must_fix, encoding="utf-8")
            bare_path.write_text(no_rule, encoding="utf-8")
            self.assertEqual(score_review(case, note_path), "caught")
            self.assertNotEqual(score_review(case, fix_path), "caught")
            self.assertNotEqual(score_review(case, bare_path), "caught")




    def test_the_visit_cases_are_on_the_product_lane(self):
        for name in (
            "make-brief-dropped.toml",
            "make-brief-unsourced.toml",
        ):
            self.assertTrue((ROOT / "evals/product" / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
