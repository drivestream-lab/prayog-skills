"""Step 1.17: a person's word survives, and the first draft is complete. Tests first."""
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
from score import score  # noqa: E402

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

NEW_ATTRS = {"BRF-J16", "PRD-J20"}

JUDGEMENT = (
    "tests/carried/brief/cases/brief-passed-on-clean.toml",
    "tests/carried/brief/cases/brief-answer-asks-less.toml",
    "tests/carried/brief/cases/brief-answer-agrees-clean.toml",
    "tests/carried/brief/cases/brief-measure-at-once.toml",
    "tests/carried/brief/cases/brief-measure-settled.toml",
    "tests/carried/prd/cases/prd-answer-asks-less.toml",
    "tests/carried/prd/cases/prd-answer-agrees-clean.toml",
)

MECHANICAL = {
    "evals/brief/cases/brief-passed-on-agent.toml": "BRF-M38",
    "evals/prd/cases/prd-passed-on-agent.toml": "PRD-M40",
}


class ConfirmedAnswerFormats(unittest.TestCase):
    def test_each_new_attribute_is_in_its_format(self):
        found = {a["id"] for name in formats.names() for a in formats.load(name)["attribute"]}
        self.assertTrue(NEW_ATTRS <= found, sorted(NEW_ATTRS - found))

    def test_the_new_attributes_say_the_paper_keeps_confirmed_answers(self):
        brief = next(a["statement"] for a in formats.load("brief")["attribute"] if a["id"] == "BRF-J16")
        prd = next(a["statement"] for a in formats.load("prd")["attribute"] if a["id"] == "PRD-J20")
        for text in (brief, prd):
            self.assertIn("confirmed", text.lower())
            self.assertIn("in full", text.lower())

    def test_j11_lets_a_person_pass_on_the_owners_decision(self):
        text = next(a["statement"] for a in formats.load("brief")["attribute"] if a["id"] == "BRF-J11")
        self.assertIn("passed on", text.lower())

    def test_decided_by_accepts_a_passed_on_answer(self):
        for kind, code in (("brief", "BRF-M38"), ("prd", "PRD-M40")):
            attr = next(a for a in formats.load(kind)["attribute"] if a["id"] == code)
            self.assertIn("passed on by", attr["pattern"])

    def test_no_format_keeps_max_words(self):
        for name in formats.names():
            fmt = formats.load(name)
            self.assertNotIn("max_words", fmt, name)
            self.assertFalse(any(a.get("rule") == "max-words" for a in fmt["attribute"]), name)
        self.assertNotIn("max-words", formats.RULES)
        self.assertEqual(len(formats.RULES), 23)

    def test_mechanical_cases_give_their_own_code(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from form_lines import broken
        for name, code in MECHANICAL.items():
            with self.subTest(case=name):
                target = broken(code)
                self.assertIn(code, {f.code for f in checker.check(target)})

    def test_judgement_cases_pass_the_command_clean(self):
        for name in JUDGEMENT:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [], name)

    def test_wrong_role_without_passing_on_is_still_a_case(self):
        case = plant.load(ROOT / "tests/carried/brief/cases/brief-target-wrong-role.toml")
        self.assertEqual(case["attribute"], "BRF-J11")
        planted = None
        with tempfile.TemporaryDirectory() as tmp:
            planted = plant.plant(ROOT / "tests/carried/brief/cases/brief-target-wrong-role.toml", Path(tmp) / "w")
            text = planted.read_text(encoding="utf-8")
        self.assertIn("product, by a person", text)
        self.assertNotIn("passed on by", text)


class ConfirmedAnswerRecord(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        (item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.prd = item / "prd.md"
        self.original = self.prd.read_text(encoding="utf-8")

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

    def record(self):
        return self.run_cmd(["record", str(self.prd)], json.dumps(STDIN))

    def test_record_keeps_each_confirmed_answer(self):
        code, out, err = self.record()
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertTrue(data.get("confirmed"))
        row = data["confirmed"][0]
        self.assertEqual(row["question"], "OPQ-02")
        self.assertIn("A member sees only their own bookings", row["words"])
        self.assertIn("by a person", row["decider"])

    def test_a_vanished_confirmed_answer_is_reported(self):
        self.record()
        text = self.original.replace("- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed\n", "")
        self.prd.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)
        self.assertIn("OPQ-02", out + err)

    def test_assumed_with_other_words_is_reported(self):
        self.record()
        text = self.original.replace(
            "- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed\n",
            "- **Answer:** (b).\n- **Source:** recommendation\n- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed\n",
            1,
        )
        # The first (a)/owner block is OPQ-01 assumed; replace the confirmed OPQ-02 block uniquely.
        text = self.original.replace(
            "- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed",
            "- **Answer:** (b).\n- **Source:** recommendation\n- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed",
        )
        self.prd.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_another_confirmed_answer_without_replaced_is_lost(self):
        # E2 of step 1.20 replaces the old rule that any new confirmed words kept the answer.
        self.record()
        text = self.original.replace(
            "- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed",
            "- **Answer:** (b).\n- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-28\n- **Status:** confirmed",
        )
        self.prd.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_assumed_with_the_same_words_is_not_lost(self):
        self.record()
        text = self.original.replace(
            "- **Status:** confirmed",
            "- **Status:** assumed",
        )
        self.prd.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)

    def test_next_stops_on_a_lost_answer_and_carries_on_when_restored(self):
        self.record()
        lost = self.original.replace(
            "- **Answer:** A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.\n- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed",
            "- **Answer:** (b).\n- **Source:** recommendation\n- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed",
        )
        self.prd.write_text(lost, encoding="utf-8")
        self.record()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["stopped"], "answer-lost")
        self.assertEqual(data["skill"], "write-requirements")
        self.prd.write_text(self.original, encoding="utf-8")
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertNotEqual(data.get("stopped"), "answer-lost")


class ConfirmedAnswerSkills(unittest.TestCase):
    def test_shape_item_lists_every_ask_of_the_intake(self):
        text = (ROOT / "skills/shape-item/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("every ask", text)
        self.assertIn("success", text)

    def test_writers_keep_a_persons_words(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("never the words", text)
                self.assertIn("passed on by", text)
                self.assertIn("i don't know", text)

    def test_shape_item_names_the_five_things_it_needs(self):
        text = (ROOT / "skills/shape-item/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("how the work is done today", text)
        self.assertIn("already promises", text)
        self.assertIn("who decides", text)
        self.assertIn("comes first", text)
        self.assertIn("do today", text)

    def test_writers_say_which_instruction_wins(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                later = text.index("later answer of the point's owner")
                settled = text.index("a settled order", later)
                person = text.index("a person's words", settled)
                limits = text.index("the limits", person)
                findings = text.index("the open findings", limits)
                rec = text.index("the skill's own recommendation", findings)
                self.assertLess(later, settled)
                self.assertLess(settled, person)
                self.assertLess(person, limits)
                self.assertLess(limits, findings)
                self.assertLess(findings, rec)

    def test_review_compares_the_paper_with_recorded_answers(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("recorded answer", text)

    def test_programme_needs_says_what_the_context_should_hold(self):
        text = (ROOT / "docs/programme-needs.md").read_text(encoding="utf-8").lower()
        self.assertIn("how the work is done today", text)
        self.assertIn("advice", text)

    def test_skills_have_no_line_or_word_cap_test(self):
        skills = (ROOT / "tests/test_skills.py").read_text(encoding="utf-8")
        self.assertNotIn("120", skills)
        sixteen = (ROOT / "tests/test_skills_think.py").read_text(encoding="utf-8")
        self.assertNotIn("670", sixteen)
        self.assertNotIn("2993", sixteen)


class AskOutsideSuccessScore(unittest.TestCase):
    def test_a_brief_that_drops_an_ask_outside_the_success_list_is_missed(self):
        case = ROOT / "evals/product/make-brief-dropped.toml"
        self.assertTrue(case.is_file())
        brief = ROOT / "tests/fixtures/briefs/shape-clean-1.md"
        self.assertEqual(score(case, brief), "to-read")

    def test_a_brief_with_no_risk_or_question_on_how_work_is_done_is_to_read(self):
        case = ROOT / "tests/carried/visit/cases/shape-work-not-known.toml"
        self.assertTrue(case.is_file())
        brief = ROOT / "tests/fixtures/briefs/shape-clean-1.md"
        self.assertEqual(score(case, brief), "to-read")

    def test_the_loose_reply_and_i_dont_know_cases_are_written(self):
        self.assertTrue((ROOT / "tests/carried/visit/cases/shape-loose-reply.toml").is_file())
        self.assertTrue((ROOT / "evals/product/make-brief-unsourced.toml").is_file())


if __name__ == "__main__":
    unittest.main()
