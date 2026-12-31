"""What the four proof walks taught: handover, Replaced, brought, the journey table, and small repairs."""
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
operations = ["ravi"]

[limits]
review_rounds = 2
"""

STDIN_BRIEF = {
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

STDIN_PRD = dict(STDIN_BRIEF, skill="write-requirements")
CASE_COUNT = 261

QUESTION = """
## Open questions

### OPQ-01 The self-booking target
- **Owner:** sponsor
- **Kind:** target
- **Options:** (a) 70% without staff. (b) 50% without staff.
- **Weighing:**
  (a) Gives: most bookings leave the desk. Costs: members must learn to book. Example: 7 in 10.
  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.
- **Recommendation:** (a) The intake asks for 70%.
- **Reason:** The intake asks for 70%.
- **Answer:** (a) 70% without staff.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


def statement(kind: str, code: str) -> str:
    return next(a["statement"] for a in formats.load(kind)["attribute"] if a["id"] == code)


class WriterAndReviewSkills(unittest.TestCase):
    def test_writers_hand_over_and_never_start_a_review(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("the run ends", text.lower())
                self.assertIn("never starts a review", text.lower())

    def test_review_paper_refuses_the_writers_session(self):
        text = skill("review-paper")
        self.assertIn("session that wrote the paper", text.lower())
        self.assertIn("failed", text)
        self.assertIn("write no review", text.lower())
        self.assertIn("record nothing", text.lower())

    def test_writers_keep_a_replaced_answer_and_a_split_on_the_same_id(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("Replaced", text)
                self.assertIn("the one that keeps the id", text.lower())
                self.assertNotIn(
                    "An answer with two deciders is split into two questions, each keeping its words and its decider",
                    text,
                )

    def test_skills_ask_for_standing_decisions_and_take_brought_as_given(self):
        for name in ("shape-item", "write-requirements", "review-paper"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("already decided or ruled", text.lower())
        review = skill("review-paper")
        self.assertIn("brought:", review)
        self.assertIn("unless the context contradicts it", review.lower())
        self.assertIn("look it up by its id", review.lower())
        self.assertIn("goes against", review.lower())

    def test_the_journey_leaves_a_table(self):
        writer = skill("write-requirements")
        review = skill("review-paper")
        self.assertNotIn("Follow one case over time", writer)
        for text in (writer, review):
            self.assertIn("one row", text.lower())
            self.assertIn("moment", text.lower())
            self.assertIn("design", text)
        self.assertNotIn("when a limit is broken after launch", writer.lower())
        self.assertNotIn("when a limit is broken after launch", review.lower())
        self.assertIn("through which channel is product", writer.lower())
        self.assertIn("through which channel is product", review.lower())
        self.assertIn("how it looks, sounds or is worded is design", writer.lower())
        self.assertIn("how it looks, sounds or is worded is design", review.lower())


class BroughtAndRoleFormats(unittest.TestCase):
    def test_said_places_also_allow_brought(self):
        j10 = statement("brief", "BRF-J10")
        j11 = statement("brief", "BRF-J11")
        self.assertIn("brought:", j10)
        self.assertIn("brought:", j11)
        brief = next(a for a in formats.load("brief")["attribute"] if a["id"] == "BRF-M45")
        prd = next(a for a in formats.load("prd")["attribute"] if a["id"] == "PRD-M24")
        self.assertIn("brought:", brief["pattern"])
        self.assertIn("brought:", prd["pattern"])
        self.assertIn("brought:", brief["statement"])
        self.assertIn("brought:", prd["statement"])

    def test_about_may_name_several(self):
        attr = next(a for a in formats.load("brief")["attribute"] if a["id"] == "BRF-M49")
        self.assertIn(",", attr["pattern"] + attr["statement"])

    def test_decided_by_is_not_tied_to_four_roles(self):
        for kind, code in (("brief", "BRF-M38"), ("prd", "PRD-M40")):
            pattern = next(a["pattern"] for a in formats.load(kind)["attribute"] if a["id"] == code)
            with self.subTest(code=code):
                self.assertNotIn("sponsor|product|reviewer|approver", pattern)


class PlantedCasesStay(unittest.TestCase):
    def test_the_planted_case_count_did_not_grow(self):
        found = list((ROOT / "evals" / "product").glob("*.toml"))
        self.assertEqual(len(found), 45)

    def test_said_clean_sum_says_what_has_to_change_and_fault_says_role(self):
        text = (ROOT / "tests/carried/brief/cases/brief-said-clean.toml").read_text(encoding="utf-8")
        self.assertIn("by how much", text)
        self.assertIn("role, not name", text)
        self.assertNotIn("role, name and date", text)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-said-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_bad_about_still_plants_its_fault(self):
        case = plant.load(ROOT / "evals/brief/cases/brief-behaviour-bad-about.toml")
        self.assertEqual(case["attribute"], "BRF-M49")
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/brief/cases/brief-behaviour-bad-about.toml", Path(tmp) / "w")
            self.assertEqual({f.code for f in checker.check(target)}, {"BRF-M49"})


class BroughtAboutAndDecidedBy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        self.prd = item / "prd.md"
        self.prd_brief = ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md"

    def tearDown(self):
        self.tmp.cleanup()

    def codes(self, path):
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            return {f.code for f in checker.check(path)}
        finally:
            os.chdir(cwd)

    def test_brought_is_accepted_with_an_id_with_no_id_and_for_not_known(self):
        shutil.copy(self.prd_brief, self.brief)
        text = self.prd.read_text(encoding="utf-8")
        for source in (
            'brought: "A member holds at most 2 upcoming bookings.", FCT-02, 2026-12-20',
            'brought: "Staff may cancel any booking.", no id, 2026-12-20',
            'brought: "not known", no id, 2026-12-20',
        ):
            planted = text.replace("- **Source:** proposed\n", f"- **Source:** {source}\n", 1)
            self.prd.write_text(planted, encoding="utf-8")
            with self.subTest(source=source):
                self.assertNotIn("PRD-M24", self.codes(self.prd), source)
        self.prd.write_text(text, encoding="utf-8")

    def test_brought_without_a_date_or_quoted_words_is_reported(self):
        shutil.copy(self.prd_brief, self.brief)
        text = self.prd.read_text(encoding="utf-8")
        for source in (
            'brought: "Staff may cancel any booking.", no id',
            "brought: Staff may cancel any booking., no id, 2026-12-20",
        ):
            planted = text.replace("- **Source:** proposed\n", f"- **Source:** {source}\n", 1)
            self.prd.write_text(planted, encoding="utf-8")
            with self.subTest(source=source):
                self.assertIn("PRD-M24", self.codes(self.prd), source)
        self.prd.write_text(text, encoding="utf-8")

    def test_about_with_one_id_several_and_one_that_does_not_exist(self):
        text = self.brief.read_text(encoding="utf-8")
        one = text.replace("- **About:** EXP-03", "- **About:** EXP-03")
        self.brief.write_text(one, encoding="utf-8")
        self.assertNotIn("BRF-M49", self.codes(self.brief))
        several = text.replace("- **About:** EXP-03", "- **About:** EXP-03, LIM-01")
        self.brief.write_text(several, encoding="utf-8")
        self.assertNotIn("BRF-M49", self.codes(self.brief))
        missing = text.replace("- **About:** EXP-03", "- **About:** EXP-99")
        self.brief.write_text(missing, encoding="utf-8")
        self.assertIn("BRF-M49", self.codes(self.brief))

    def test_decided_by_takes_a_role_the_programme_adds_and_refuses_one_it_lacks(self):
        text = self.brief.read_text(encoding="utf-8") + QUESTION.replace(
            "- **Decided by:** sponsor, by a person, 2026-12-28",
            "- **Decided by:** operations, by a person, 2026-12-28",
        ).replace("- **Owner:** sponsor", "- **Owner:** operations")
        self.brief.write_text(text, encoding="utf-8")
        self.assertNotIn("BRF-M38", self.codes(self.brief))
        bad = text.replace(
            "- **Decided by:** operations, by a person, 2026-12-28",
            "- **Decided by:** desk, by a person, 2026-12-28",
        )
        self.brief.write_text(bad, encoding="utf-8")
        self.assertIn("BRF-M38", self.codes(self.brief))


class ReplacedAnswers(unittest.TestCase):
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
        self.item = item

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
        return self.run_cmd(["record", str(self.brief)], json.dumps(STDIN_BRIEF))

    def write_confirmed(self, extra=""):
        text = self.brief.read_text(encoding="utf-8")
        if "## Open questions" not in text:
            text += QUESTION
        if extra:
            text = extra
        self.brief.write_text(text, encoding="utf-8")

    def test_a_changed_answer_without_replaced_is_lost(self):
        self.write_confirmed()
        self.record()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** (b) 50% without staff.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_a_changed_answer_with_replaced_is_not_lost(self):
        self.write_confirmed()
        self.record()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "- **Answer:** (b) 50% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** (a) 70% without staff. sponsor, by a person, 2026-12-28\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)

    def test_a_longer_answer_that_holds_the_old_words_in_full_is_not_lost(self):
        self.write_confirmed()
        self.record()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** (a) 70% without staff. Read 8 weeks after launch.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)

    def test_a_dropped_short_answer_is_lost(self):
        text = self.brief.read_text(encoding="utf-8") + QUESTION.replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** (a) 6 weeks.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.record()
        dropped = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 6 weeks.",
            "- **Answer:** (a).",
        )
        self.brief.write_text(dropped, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)
        self.assertIn("(a) 6 weeks.", out + err)

    def test_an_answer_moved_to_another_id_is_lost(self):
        self.write_confirmed()
        self.record()
        text = self.brief.read_text(encoding="utf-8").replace("### OPQ-01 ", "### OPQ-02 ")
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_an_answer_split_with_replaced_is_not_lost(self):
        text = self.brief.read_text(encoding="utf-8") + QUESTION.replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** 70% without staff, read 8 weeks after launch.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.record()
        split = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** 70% without staff, read 8 weeks after launch.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "- **Answer:** 70% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** 70% without staff, read 8 weeks after launch. sponsor, by a person, 2026-12-28\n\n"
            "### OPQ-02 When the 70% is read\n"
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
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)


class MissingReviewStopsNext(unittest.TestCase):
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
        self.item = item
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")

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

    def write_review_run(self, stamp="110000"):
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stamp}.review-paper.brief.json").write_text(
            json.dumps({
                "at": f"2026-12-28T{stamp[:2]}:{stamp[2:4]}:00Z",
                "skill": "review-paper",
                "item": "INIT-LIB-001",
                "paper": "brief",
            }) + "\n",
            encoding="utf-8",
        )

    def test_a_moved_review_stops_next(self):
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        self.write_review_run()
        (self.item / "brief-review.md").unlink()
        code, out, err = self.run_next(as_json=False)
        self.assertEqual(code, 0, err)
        self.assertIn("review-lost", out)
        self.assertIn("put", out.lower())
        code, raw, err = self.run_next()
        data = json.loads(raw)
        self.assertEqual(data.get("stopped"), "review-lost")
        self.assertIsNone(data.get("skill"))

    def test_after_an_overturn_a_missing_review_is_not_review_lost(self):
        self.write_review_run("110000")
        folder = self.root / "runs" / "2026-12"
        (folder / "100000.shape-item.brief.json").write_text(
            '{"at": "2026-12-28T10:00:00Z", "skill": "shape-item",'
            ' "item": "INIT-LIB-001", "paper": "brief", "recommendations_rejected": 0}\n',
            encoding="utf-8",
        )
        (folder / "120000.shape-item.brief.json").write_text(
            '{"at": "2026-12-28T12:00:00Z", "skill": "shape-item",'
            ' "item": "INIT-LIB-001", "paper": "brief", "recommendations_rejected": 1}\n',
            encoding="utf-8",
        )
        code, raw, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(raw)
        self.assertNotEqual(data.get("stopped"), "review-lost")
        self.assertEqual(data.get("skill"), "review-paper")


if __name__ == "__main__":
    unittest.main()
