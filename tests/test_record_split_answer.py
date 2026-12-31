"""Step 1.19: what walk 8 taught. Tests first. No new planted cases."""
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
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 1,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

DETAIL = "A detail inside a target already set is kind choice, owner product"
CASE_COUNT = 261


def statement(kind: str, code: str) -> str:
    return next(a["statement"] for a in formats.load(kind)["attribute"] if a["id"] == code)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class WalkEightFormats(unittest.TestCase):
    def test_j08_and_prd_j17_hold_who_owns_a_targets_details(self):
        for kind, code in (("brief", "BRF-J08"), ("prd", "PRD-J17")):
            text = statement(kind, code)
            with self.subTest(code=code):
                self.assertIn("detail inside a target already set", text)
                self.assertIn("kind choice", text)
                self.assertIn("owned by product", text)
                self.assertIn("unless the context says otherwise", text)
                self.assertIn("one owner", text.lower())
                self.assertIn("two questions", text)

    def test_j10_names_every_source_and_keeps_its_last_sentence(self):
        text = statement("brief", "BRF-J10")
        self.assertIn("no source gives", text)
        self.assertIn("intake", text)
        self.assertIn("context", text)
        self.assertIn("confirmed answer", text)
        self.assertIn("said:", text)
        self.assertIn("code:", text)
        self.assertIn("writer's own work", text)
        self.assertNotIn("neither the intake nor the context says", text)

    def test_j11_takes_a_said_as_given_unless_context_or_code_contradicts(self):
        text = statement("brief", "BRF-J11")
        self.assertIn("neither the intake nor the context", text)
        self.assertIn("said: role, date", text)
        self.assertIn("taken as given unless the context or the code contradicts it", text)

    def test_j16_and_prd_j20_name_both_clashing_answers(self):
        for kind, code in (("brief", "BRF-J16"), ("prd", "PRD-J20")):
            text = statement(kind, code)
            with self.subTest(code=code):
                self.assertIn("Two confirmed answers that clash", text)
                self.assertIn("names both", text)
                self.assertIn("does not say which holds", text)

    def test_j17_covers_a_result_as_well_as_a_target(self):
        text = statement("brief", "BRF-J17")
        self.assertIn("target or a result", text)
        self.assertIn("never written only as a behaviour item", text)


class WalkEightSkills(unittest.TestCase):
    def test_no_writer_holds_the_detail_owner_sentence(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertNotIn(DETAIL, text)
                self.assertNotIn("owner product, unless the context says otherwise", text)

    def test_a_persons_fact_is_never_taken_out_after_a_fix(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertNotIn("One without is taken out and becomes a question", text)
                self.assertIn("One that you added and no source gives is taken out", text)
                self.assertIn("What a person gave is never taken out", text)
                self.assertIn("said:", text)
                self.assertIn("When you cannot tell who said it, keep it and ask", text)
                self.assertIn("Never guess who", text)

    def test_a_no_change_note_is_accepted_and_changes_nothing(self):
        review = skill("review-paper")
        self.assertIn("List in one note for the approver every `said:`", review)
        self.assertIn("Its Rule is `no change`", review)
        self.assertIn("never as a rule to adopt", review)
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("no change", text)
                self.assertIn("accepted", text)
                self.assertIn("changes nothing", text)

    def test_writers_show_two_clashing_confirmed_answers(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("When two confirmed answers clash", text)
                self.assertIn("word for word", text)
                self.assertIn("Recommend only the wording that keeps both", text)
                self.assertIn("the measure stays as it is until the owner replies", text)
                self.assertIn("Do not change the measure before that", text)
                self.assertIn("An answer with two deciders is split into two questions. The one that keeps the id carries the old words in Replaced", text)
                self.assertIn("Never write a decider you know to be wrong", text)

    def test_shape_item_makes_a_result_an_expectation_and_gives_a_limit_todays_figure(self):
        text = skill("shape-item")
        self.assertIn("An ask that is a result is an expectation", text)
        self.assertIn("how the sponsor would judge it", text)
        self.assertIn("A behaviour says what happens in one situation", text)
        self.assertIn("a limit set against today carries today's figure when the context has it", text)


class WalkEightCases(unittest.TestCase):
    def test_the_planted_case_count_did_not_grow(self):
        found = list((ROOT / "evals" / "product").glob("*.toml"))
        self.assertEqual(len(found), 45)

    def test_the_two_clean_cases_hold_a_product_owned_detail_and_stay_clean(self):
        for name in (
            "tests/carried/brief/cases/brief-passed-on-clean.toml",
            "tests/carried/prd/cases/prd-answer-agrees-clean.toml",
        ):
            text = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(case=name):
                self.assertIn("Owner:** product", text)
                self.assertIn("Kind:** choice", text)
                if name.endswith("brief-passed-on-clean.toml"):
                    self.assertIn("Status:** later", text)
                else:
                    self.assertIn("product, by a person", text)
            with tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [], name)

    def test_said_clean_puts_the_said_time_in_the_sum(self):
        text = (ROOT / "tests/carried/brief/cases/brief-said-clean.toml").read_text(encoding="utf-8")
        self.assertIn("about 4 minutes (said: product, 2026-12-20)", text)
        self.assertIn("EXP-03", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-said-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_base_intake_does_not_hold_the_two_open_asks(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md").read_text(encoding="utf-8")
        self.assertNotIn("A member is told at once when their room is released", text)
        self.assertNotIn("Staff find a booking in one place", text)

    def test_open_clean_places_those_asks_in_the_intake(self):
        text = (ROOT / "tests/carried/brief/cases/brief-behaviour-open-clean.toml").read_text(encoding="utf-8")
        self.assertIn("[[place]]", text)
        self.assertIn("A member is told at once when their room is released", text)
        self.assertIn("Staff find a booking in one place", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-behaviour-open-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_the_opposite_target_case_says_zero_in_the_intake_and_the_sum(self):
        text = (ROOT / "tests/carried/brief/cases/brief-target-invites-opposite.toml").read_text(encoding="utf-8")
        self.assertIn("[[place]]", text)
        self.assertIn("0%", text)
        self.assertIn("Sum:", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(
                ROOT / "tests/carried/brief/cases/brief-target-invites-opposite.toml", Path(tmp) / "w"
            )
            self.assertEqual([f.line() for f in checker.check(target)], [])


class SplitAnswerRecord(unittest.TestCase):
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

    def test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost(self):
        text = self.brief.read_text(encoding="utf-8")
        text += (
            "\n## Open questions\n\n"
            "### OPQ-01 How the 70% is counted and by when\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) 70% without staff, read 8 weeks after launch. (b) 50%.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the intake target. Costs: members learn to book. Example: 7 in 10.\n"
            "  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.\n"
            "- **Recommendation:** (a) The intake asks for 70%.\n"
            "- **Reason:** The intake asks for 70%.\n"
            "- **Answer:** 70% without staff, read 8 weeks after launch.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.run_cmd(["record", str(self.brief)], json.dumps(STDIN))
        self.assertEqual(code, 0, err + out)
        split = text.replace(
            "### OPQ-01 How the 70% is counted and by when\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) 70% without staff, read 8 weeks after launch. (b) 50%.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the intake target. Costs: members learn to book. Example: 7 in 10.\n"
            "  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.\n"
            "- **Recommendation:** (a) The intake asks for 70%.\n"
            "- **Reason:** The intake asks for 70%.\n"
            "- **Answer:** 70% without staff, read 8 weeks after launch.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "### OPQ-01 The 70% target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) 70% without staff. (b) 50%.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the intake target. Costs: members learn to book. Example: 7 in 10.\n"
            "  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.\n"
            "- **Recommendation:** (a) The intake asks for 70%.\n"
            "- **Reason:** The intake asks for 70%.\n"
            "- **Answer:** 70% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** 70% without staff, read 8 weeks after launch. sponsor, by a person, 2026-12-28\n\n"
            "### OPQ-03 When the 70% is read\n"
            "- **Owner:** product\n- **Kind:** choice\n"
            "- **Options:** (a) 8 weeks after launch. (b) 4 weeks after launch.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the intake window. Costs: a longer wait. Example: week 8.\n"
            "  (b) Gives: an earlier read. Costs: a short window. Example: week 4.\n"
            "- **Recommendation:** (a) The intake asks for 8 weeks.\n"
            "- **Reason:** The intake asks for 8 weeks.\n"
            "- **Answer:** read 8 weeks after launch.\n"
            "- **Source:** owner\n"
            "- **Decided by:** product, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
        )
        self.brief.write_text(split, encoding="utf-8")
        code, out, err = self.run_cmd(["record", str(self.brief)], json.dumps(STDIN))
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)


class NotKnownStartsNext(unittest.TestCase):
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
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        self.brief = item / "brief.md"
        self.prd = item / "prd.md"
        self.item = item

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, as_json=True):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        argv = ["next", "INIT-LIB-001"] + (["--json"] if as_json else [])
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def add_not_known(self):
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace('status = "approved"', 'status = "in-review"')
        text += (
            "\n## Open questions\n\n"
            "### OPQ-01 A point the owner does not know\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) One way. (b) Another way.\n"
            "- **Weighing:**\n"
            "  (a) Gives: one result. Costs: one cost. Example: one case.\n"
            "  (b) Gives: another result. Costs: another cost. Example: another case.\n"
            "- **Recommendation:** (a) One way.\n"
            "- **Reason:** The owner did not know.\n"
            "- **Answer:** I don't know.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
            "- **Finds out:** sponsor\n"
        )
        self.brief.write_text(text, encoding="utf-8")

    def write_pass(self, paper, skill, stamp, name):
        (self.item / f"{paper}-review.md").write_text(
            f'+++\npaper = "review"\nformat = 1\nof = "{paper}"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stamp}.review-paper.{paper}.json").write_text(
            json.dumps({
                "at": f"2026-12-28T{stamp[:2]}:{stamp[2:4]}:00Z",
                "skill": "review-paper",
                "item": "INIT-LIB-001",
                "paper": paper,
            }) + "\n",
            encoding="utf-8",
        )
        (folder / f"{int(stamp)+10000}.{skill}.{paper}.json").write_text(
            json.dumps({
                "at": f"2026-12-28T{stamp[:2]}:{int(stamp[2:4])+1:02d}:00Z",
                "skill": skill,
                "item": "INIT-LIB-001",
                "paper": paper,
            }) + "\n",
            encoding="utf-8",
        )

    def test_after_a_pass_a_not_known_lets_the_prd_start(self):
        self.prd.unlink()
        self.add_not_known()
        self.write_pass("brief", "shape-item", "110000", "brief")
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data.get("skill"), "write-requirements")
        rows = data.get("not_known") or []
        self.assertTrue(any(row.get("id") == "OPQ-01" and row.get("role") == "sponsor" for row in rows), data)

    def test_when_nothing_else_is_left_next_waits_for_the_not_known_role(self):
        self.add_not_known()
        self.write_pass("brief", "shape-item", "110000", "brief")
        text = self.prd.read_text(encoding="utf-8").replace('status = "in-review"', 'status = "in-review"')
        self.prd.write_text(text, encoding="utf-8")
        prd = self.prd.read_text(encoding="utf-8").replace(
            "- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-27\n"
            "- **Status:** assumed\n",
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-27\n"
            "- **Status:** confirmed\n",
        )
        self.prd.write_text(prd, encoding="utf-8")
        self.write_pass("prd", "write-requirements", "130000", "prd")
        code, out, err = self.run_next(as_json=False)
        self.assertEqual(code, 0, err)
        low = out.lower()
        self.assertIn("wait", low)
        self.assertIn("sponsor", low)
        code, raw, err = self.run_next()
        data = json.loads(raw)
        self.assertIsNone(data.get("skill"))

    def test_a_reopened_answer_is_named_was_confirmed(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        confirmed = (
            "\n## Open questions\n\n"
            "### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) 70%. (b) 50%.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the intake target. Costs: members learn. Example: 7 in 10.\n"
            "  (b) Gives: a smaller change. Costs: the desk stays. Example: 5 in 10.\n"
            "- **Recommendation:** (a) 70%.\n"
            "- **Reason:** The intake asks for 70%.\n"
            "- **Answer:** (a) 70%.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
        )
        self.brief.write_text(text + confirmed, encoding="utf-8")
        code, out, err = self.run_cmd_record()
        self.assertEqual(code, 0, err + out)
        assumed = (text + confirmed).replace(
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-28\n"
            "- **Status:** assumed\n",
        )
        self.brief.write_text(assumed, encoding="utf-8")
        code, raw, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(raw)
        rows = data.get("unconfirmed") or []
        named = [qid for row in rows for qid in row.get("was_confirmed") or []]
        self.assertIn("OPQ-01", named, data)
        code, printed, err = self.run_next(as_json=False)
        self.assertIn("Was confirmed, now assumed:", printed)

    def test_a_never_confirmed_answer_is_not_named_was_confirmed(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        text += (
            "\n## Open questions\n\n"
            "### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) 70%. (b) 50%.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the intake target. Costs: members learn. Example: 7 in 10.\n"
            "  (b) Gives: a smaller change. Costs: the desk stays. Example: 5 in 10.\n"
            "- **Recommendation:** (a) 70%.\n"
            "- **Reason:** The intake asks for 70%.\n"
            "- **Answer:** (a) 70%.\n"
            "- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-28\n"
            "- **Status:** assumed\n"
        )
        self.brief.write_text(text, encoding="utf-8")
        code, raw, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(raw)
        named = [qid for row in data.get("unconfirmed") or [] for qid in row.get("was_confirmed") or []]
        self.assertNotIn("OPQ-01", named, data)
        code, printed, err = self.run_next(as_json=False)
        self.assertNotIn("Was confirmed, now assumed:", printed)

    def run_cmd_record(self):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(json.dumps(STDIN))
                try:
                    code = main(["record", str(self.brief)])
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()


if __name__ == "__main__":
    unittest.main()
