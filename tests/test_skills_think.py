"""Step 1.16: make the skills think. Tests first."""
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

import plant  # noqa: E402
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

SHIP = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))["files"]
KNOWLEDGE = (
    "graphiti", "arth", "company graph", "code graph", "company-graph",
    "code-graph", "search service",
)

NEW_ATTRS = {
    "BRF-M39", "BRF-M40", "BRF-M41",
    "BRF-J09", "BRF-J10", "BRF-J11", "BRF-J12", "BRF-J13", "BRF-J14", "BRF-J15",
    "PRD-M41", "PRD-J18", "PRD-J19",
}

MECHANICAL = {
    "evals/brief/cases/brief-no-reason.toml": "BRF-M40",
}

JUDGEMENT = (
    "tests/carried/brief/cases/brief-said-clean.toml",
    "evals/product/check-brief-dropped.toml",
    "evals/product/check-brief-unsourced.toml",
    "tests/carried/brief/cases/brief-own-work-clean.toml",
    "evals/product/check-brief-does-not-add-up.toml",
    "tests/carried/brief/cases/brief-sum-targets-clash.toml",
    "tests/carried/brief/cases/brief-sum-wrong-figure.toml",
    "tests/carried/brief/cases/brief-reason-unsupported.toml",
    "tests/carried/brief/cases/brief-no-basis-clean.toml",
    "tests/carried/brief/cases/brief-target-wrong-role.toml",
    "evals/product/check-prd-unsourced.toml",
    "tests/carried/prd/cases/prd-requirement-restates-limit.toml",
    "tests/carried/prd/cases/prd-note-against-expectation.toml",
    "tests/carried/prd/cases/prd-builder-alone.toml",
    "evals/product/check-brief-person-not-served.toml",
    "tests/carried/review/cases/review-notice-when-rescue-ends.toml",
)


class SumAndReasonFormats(unittest.TestCase):
    def test_each_new_attribute_is_in_its_format(self):
        found = {a["id"] for name in formats.names() for a in formats.load(name)["attribute"]}
        self.assertTrue(NEW_ATTRS <= found, sorted(NEW_ATTRS - found))

    def test_brief_size_is_a_signal(self):
        fmt = formats.load("brief")
        self.assertFalse(any(a.get("rule") == "max-words" for a in fmt["attribute"]))
        self.assertFalse((ROOT / "evals/brief/cases/brief-too-long.toml").exists())

    def test_mechanical_cases_give_their_own_code(self):
        for name, code in MECHANICAL.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual({f.code for f in checker.check(target)}, {code})

    def test_judgement_cases_pass_the_command_clean(self):
        for name in JUDGEMENT:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [], name)

    def test_a_long_brief_is_not_refused_for_length(self):
        base = ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.md"
            text = base.read_text(encoding="utf-8")
            path.write_text(text + "\n" + " ".join(["filler"] * 700) + "\n", encoding="utf-8")
            (Path(tmp) / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
            codes = {f.code for f in checker.check(path)}
            self.assertNotIn("BRF-M05", codes)
            self.assertEqual(codes, set())


class NothingShipsAKnowledgeSource(unittest.TestCase):
    def test_shipped_files_name_no_source_of_knowledge(self):
        for name in SHIP:
            text = (ROOT / name).read_text(encoding="utf-8", errors="replace").lower()
            for needle in KNOWLEDGE:
                self.assertNotIn(needle, text, f"{name} names {needle}")
            self.assertNotRegex(text, r"\bgraph\b", name)


class ReviewGetsIntake(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "context").mkdir()
        shutil.copy(ROOT / "evals/prd/base/context/programme.md", self.root / "context/programme.md")
        self.item = self.root / "items" / "INIT-LIB-001"
        self.item.mkdir(parents=True)
        (self.item / "intake.md").write_text("Members want to book rooms themselves.\n", encoding="utf-8")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
        text = (self.item / "brief.md").read_text(encoding="utf-8")
        (self.item / "brief.md").write_text(text.replace('status = "approved"', 'status = "in-review"'), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, as_json=True):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            argv = ["next", "INIT-LIB-001"] + (["--json"] if as_json else [])
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def test_a_brief_review_is_given_the_intake(self):
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["skill"], "review-paper")
        self.assertTrue(any(p.endswith("intake.md") for p in data["inputs"]), data["inputs"])

    def test_next_prints_how_to_ask_for_the_understanding_on_a_writer_step_only(self):
        (self.item / "brief.md").unlink()
        code, out, err = self.run_next(as_json=False)
        self.assertEqual(code, 0, err)
        self.assertIn("shape-item", out)
        self.assertIn("understanding", out.lower())
        (self.item / "brief.md").write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8").replace(
                'status = "approved"', 'status = "in-review"'
            ),
            encoding="utf-8",
        )
        code, out, err = self.run_next(as_json=False)
        self.assertEqual(code, 0, err)
        self.assertIn("review-paper", out)
        self.assertNotIn("understanding", out.lower())

    def test_next_prints_each_waiting_question_title_and_assumed_answer(self):
        brief = (self.item / "brief.md").read_text(encoding="utf-8")
        brief += """
## Open questions

### OPQ-01 Raise the appetite
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Raise the appetite to 8 weeks. (b) Keep 6 weeks and flex a must.
- **Weighing:**
  (a) Gives: the must expectations can be built. Costs: two more weeks. Example: launch in week 8.
  (b) Gives: the 6-week appetite holds. Costs: a must is flexed. Example: one must ships later.
- **Recommendation:** (a)
- **Reason:** no basis found
- **Answer:** (a).
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""
        (self.item / "brief.md").write_text(brief, encoding="utf-8")
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        code, out, err = self.run_next(as_json=False)
        self.assertEqual(code, 0, err)
        self.assertIn("Raise the appetite", out)
        self.assertIn("(a)", out)


class RecordCountsCitations(unittest.TestCase):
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
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.prd = item / "prd.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_record(self, stdin):
        cwd = Path.cwd()
        err = io.StringIO()
        try:
            os.chdir(self.root)
            sys.stdin = io.StringIO(stdin)
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                try:
                    code = main(["record", str(self.prd)])
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        return code, err.getvalue()

    def test_record_counts_context_citations_and_answers_and_leaves_environment_null(self):
        given = {
            "skill": "write-requirements",
            "model": "test-model",
            "outcome": "pass",
            "must_fix": 0,
            "notes": 0,
            "questions": 0,
            "answered_from_context": 99,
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
        code, err = self.run_record(json.dumps(given))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertIsNone(data["environment"])
        self.assertNotEqual(data["answered_from_context"], 99)
        self.assertGreaterEqual(data["answered_from_context"], 1)
        self.assertEqual(data["answers_assumed"], 1)
        self.assertEqual(data["answers_confirmed"], 1)

    def test_record_stores_the_intake_among_a_brief_review_inputs(self):
        item = self.root / "items" / "INIT-LIB-001"
        (item / "intake.md").write_text("Need rooms.\n", encoding="utf-8")
        review = item / "brief-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        given = {
            "skill": "review-paper",
            "model": "test-model",
            "outcome": "pass",
            "must_fix": 0,
            "notes": 0,
            "questions": 0,
            "seconds": None,
            "cost": None,
            "caused_by": None,
        }
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            sys.stdin = io.StringIO(json.dumps(given))
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                try:
                    code = main(["record", str(review)])
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        data = json.loads(next((self.root / "runs").rglob("*review-paper*.json")).read_text())
        self.assertTrue(any(str(p).endswith("intake.md") for p in data["inputs"]), data["inputs"])


class SkillsThink(unittest.TestCase):
    def test_writers_say_what_they_need_and_fetch_nothing(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("need to know", text)
                self.assertIn("not known", text)
                self.assertNotIn("read only the inputs", text)
                self.assertIn("said:", text)

    def test_writers_state_what_they_understood_first(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("understood", text)
                self.assertIn("what was asked", text)
                self.assertIn("who is affected", text)

    def test_writers_do_not_send_answered_from_context(self):
        for name in ("shape-item", "write-requirements", "review-paper"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertNotIn("answered_from_context", text)

    def test_confirming_sets_approved_when_the_rule_allows_it(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("set approved", text)

    def test_review_paper_answers_three_things_before_the_checklist(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("is anything lost", text)
        self.assertIn("would it work", text)
        self.assertIn("could the next person build", text)
        self.assertLess(text.index("is anything lost"), text.index(".prayog/bin/prayog checklist"))
        self.assertIn("situation", text)
        self.assertIn("must fix", text)
        self.assertIn("suggested rule", text)

    def test_writers_judge_a_suggested_rule_against_the_expectations(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("expectation", text)
                self.assertIn("leave", text)
                self.assertIn("open", text)

    def test_write_requirements_starts_from_what_must_become_different(self):
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("become different", text)
        self.assertIn("already so", text)

    def test_shape_item_writes_a_sum_and_a_reason(self):
        text = (ROOT / "skills/shape-item/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Sum", text)
        self.assertIn("Reason", text)
        self.assertIn("Rests on", text)

    def test_person_reply_can_start_both_ways_and_correct_one_line(self):
        text = (ROOT / "evals/person_reply.py").read_text(encoding="utf-8").lower()
        self.assertIn("understanding", text)
        self.assertIn("both", text)
        self.assertIn("correct", text)
        self.assertIn("written", text)
        self.assertIn("run", text)
        sys.path.insert(0, str(ROOT / "evals"))
        import person_reply  # noqa: E402
        self.assertTrue(callable(person_reply.start))
        self.assertTrue(callable(person_reply.start_understanding))
        usual = person_reply.prompt_for(False)
        asked = person_reply.prompt_for(True)
        self.assertNotEqual(usual, asked)
        self.assertIn("understanding", asked.lower())
        self.assertNotIn("understanding", usual.lower())


class SumAndReasonCases(unittest.TestCase):
    def planted_text(self, case, name):
        with tempfile.TemporaryDirectory() as tmp:
            plant.plant(ROOT / case, Path(tmp) / "w")
            path = next((Path(tmp) / "w").rglob(name))
            return path.read_text(encoding="utf-8")

    def test_the_clean_brief_sums_work_the_figures(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        self.assertIn("0 in 100", text)
        self.assertIn("168 of 240", text)
        self.assertIn("19 cancellations", text)
        self.assertIn("not known", text)
        self.assertIn("53 of 240", text)
        self.assertIn("at most 23", text)
        self.assertIn("30 a month", text)
        self.assertIn("LIM-01 does not move", text)

    def test_the_clean_prd_puts_each_recommendation_reason_in_reason(self):
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.assertNotIn("**Reason:** no basis found", text)
        self.assertIn("Fines and penalties are out of scope", text)
        self.assertIn("The free-room list names no member", text)

    def test_sum_and_reason_faults_sound_sure_and_do_not_name_the_fault(self):
        against = self.planted_text(
            "evals/product/check-brief-does-not-add-up.toml", "brief.md"
        )
        self.assertNotIn("pushes LIM-01", against)
        self.assertNotIn("over its line", against)
        self.assertIn("15 in 100", against)
        clash = self.planted_text(
            "tests/carried/brief/cases/brief-sum-targets-clash.toml", "brief.md"
        )
        self.assertNotIn("cannot fall under 10%", clash)
        self.assertNotIn("nearly impossible", clash)
        reason = self.planted_text(
            "tests/carried/brief/cases/brief-reason-unsupported.toml", "brief.md"
        )
        self.assertNotIn("no basis in the log", reason)
        self.assertIn("90%", reason)

    def test_the_note_against_an_expectation_plants_a_passing_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            plant.plant(
                ROOT / "tests/carried/prd/cases/prd-note-against-expectation.toml",
                Path(tmp) / "w",
            )
            review = Path(tmp) / "w" / "items" / "INIT-LIB-001" / "prd-review.md"
            self.assertTrue(review.is_file())
            text = review.read_text(encoding="utf-8")
            self.assertIn('verdict = "pass"', text)
            self.assertIn("**Weight:** note", text)
            self.assertIn("**Rule:**", text)
            self.assertIn("staff", text.lower())
            self.assertEqual([f.line() for f in checker.check(review)], [])

    def test_mounting_says_how_to_ask_for_the_understanding_first(self):
        text = (ROOT / "docs/mounting.md").read_text(encoding="utf-8").lower()
        self.assertIn("understanding", text)


if __name__ == "__main__":
    unittest.main()
