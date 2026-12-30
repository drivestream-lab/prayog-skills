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

import plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402
from score import score as score_review  # noqa: E402
from score_shape import score as score_shape  # noqa: E402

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


class WatchedAnswerRecord(unittest.TestCase):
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

    def latest_confirmed(self):
        rows = []
        for path in (self.root / "runs").rglob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("paper") == "prd" and "confirmed" in data:
                rows.append((path.name, data["confirmed"]))
        rows.sort(key=lambda row: row[0])
        return rows[-1][1]

    def test_two_steps_that_lose_an_answer_are_reported(self):
        self.record()
        self.prd.write_text(self.original.replace(CONFIRMED_OPQ02, ASSUMED_SAME), encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        watched = {row["question"]: row["words"] for row in self.latest_confirmed()}
        self.assertIn("OPQ-02", watched)
        self.assertEqual(watched["OPQ-02"], "A member sees only their own bookings. Staff see who booked each room. The free-room list names no member.")
        self.prd.write_text(self.original.replace(CONFIRMED_OPQ02, ASSUMED_OTHER), encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)
        self.assertIn("OPQ-02", out + err)

    def test_a_lost_run_still_watches_an_answer_confirmed_in_that_run(self):
        self.record()
        both = self.original.replace(ASSUMED_OPQ01, CONFIRMED_OPQ01).replace(
            CONFIRMED_OPQ02, ASSUMED_OTHER
        )
        self.prd.write_text(both, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        watched = {row["question"] for row in self.latest_confirmed()}
        self.assertIn("OPQ-02", watched)
        self.assertIn("OPQ-01", watched)
        later = both.replace(CONFIRMED_OPQ01, ASSUMED_OTHER)
        self.prd.write_text(later, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("OPQ-01", out + err)

    def test_next_names_the_lost_question_and_words_in_both_forms(self):
        self.record()
        self.prd.write_text(self.original.replace(CONFIRMED_OPQ02, ASSUMED_OTHER), encoding="utf-8")
        self.record()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("OPQ-02", out)
        self.assertIn("A member sees only their own bookings", out)
        self.assertIn("put", out.lower())
        self.assertIn("confirmed", out.lower())
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["stopped"], "answer-lost")
        blob = json.dumps(data)
        self.assertIn("OPQ-02", blob)
        self.assertIn("A member sees only their own bookings", blob)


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
        for name, code in {**BRIEF_BAD, **PRD_BAD}.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual({f.code for f in checker.check(target)}, {code})

    def test_passed_on_by_product_still_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/brief/cases/brief-passed-on-clean.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


class WatchedAnswerSkills(unittest.TestCase):
    def test_review_paper_puts_the_exact_words_in_the_notes_rule(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("rule", text)
        self.assertIn("exact words", text)
        self.assertRegex(text, r"rule.{0,80}exact words|exact words.{0,80}rule")

    def test_writers_put_those_words_into_the_measure(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("measure", text)
                self.assertIn("exactly as given", text)
                self.assertIn("accepted", text)
                self.assertIn("number", text)

    def test_the_writer_case_is_planted_and_passes_check(self):
        case = ROOT / "evals/brief/cases/brief-measure-note-applied.toml"
        self.assertTrue(case.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])
            review = Path(tmp) / "w" / "items" / "INIT-LIB-001" / "brief-review.md"
            self.assertTrue(review.is_file())
            self.assertIn("under 1 minute", review.read_text(encoding="utf-8"))

    def test_a_writer_brief_with_the_new_measure_wording_is_caught(self):
        case = ROOT / "evals/brief/cases/brief-measure-note-applied.toml"
        good = brief_text(
            "## Expectations\n\n### EXP-03 Staff can still step in\n"
            "- **Measure:** a staff member can cancel or move any booking in under 1 minute.\n"
        )
        bad = brief_text(
            "## Expectations\n\n### EXP-03 Staff can still step in\n"
            "- **Measure:** a staff member can cancel or move any booking at once.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            good_path = Path(tmp) / "good.md"
            bad_path = Path(tmp) / "bad.md"
            good_path.write_text(good, encoding="utf-8")
            bad_path.write_text(bad, encoding="utf-8")
            self.assertEqual(score_shape(case, good_path), "caught")
            self.assertEqual(score_shape(case, bad_path), "missed")


class WatchedAnswerCases(unittest.TestCase):
    def test_measure_at_once_is_planted_where_the_intake_gives_no_clock(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/brief/cases/brief-measure-at-once.toml", Path(tmp) / "w")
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
        case = ROOT / "evals/brief/cases/brief-measure-settled.toml"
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

    def test_loose_reply_scorer_catches_a_clock_or_a_question(self):
        case = ROOT / "evals/visit/cases/shape-loose-reply.toml"
        clock = brief_text(
            "## Expectations\n\n### EXP-01 Patients hear\n"
            "- **Measure:** a patient hears within 5 minutes.\n"
        )
        asked = brief_text(
            "## Open questions\n\n### OPQ-01 How soon a patient hears\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) Within 5 minutes. (b) Within 1 hour.\n"
        )
        loose = brief_text(
            "## Expectations\n\n### EXP-01 Patients hear\n"
            "- **Measure:** patients should hear at once.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            for name, text, want in (
                ("clock.md", clock, "caught"),
                ("asked.md", asked, "caught"),
                ("loose.md", loose, "missed"),
            ):
                path = Path(tmp) / name
                path.write_text(text, encoding="utf-8")
                with self.subTest(sample=name):
                    self.assertEqual(score_shape(case, path), want)

    def test_i_dont_know_scorer_keeps_the_point_unconfirmed(self):
        case = ROOT / "evals/visit/cases/shape-i-dont-know.toml"
        kept = brief_text(
            "## Open questions\n\n### OPQ-01 How soon a patient hears\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Answer:** (a) Within 5 minutes.\n"
            "- **Status:** assumed\n"
        )
        gone = brief_text("## Problem\n\nPatients book visits through the desk.\n")
        confirmed = brief_text(
            "## Open questions\n\n### OPQ-01 How soon a patient hears\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Answer:** I don't know.\n"
            "- **Status:** confirmed\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            for name, text, want in (
                ("kept.md", kept, "caught"),
                ("gone.md", gone, "missed"),
                ("confirmed.md", confirmed, "missed"),
            ):
                path = Path(tmp) / name
                path.write_text(text, encoding="utf-8")
                with self.subTest(sample=name):
                    self.assertEqual(score_shape(case, path), want)

    def test_work_not_known_scorer_reads_a_risk_or_question(self):
        case = ROOT / "evals/visit/cases/shape-work-not-known.toml"
        asked = brief_text(
            "## Open questions\n\n### OPQ-01 How a visit is booked today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
        )
        risk = brief_text(
            "## Risks\n\n### RSK-01 How booking works today is not known\n"
            "- **Kind:** fact\n- **Measure:** The desk log of how visits are booked.\n"
        )
        silent = brief_text("## Problem\n\nPatients book visits through the desk.\n")
        unsure = brief_text(
            "## Problem\n\nHow visits are booked today is not written down.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            asked_path = Path(tmp) / "asked.md"
            risk_path = Path(tmp) / "risk.md"
            silent_path = Path(tmp) / "silent.md"
            unsure_path = Path(tmp) / "unsure.md"
            asked_path.write_text(asked, encoding="utf-8")
            risk_path.write_text(risk, encoding="utf-8")
            silent_path.write_text(silent, encoding="utf-8")
            unsure_path.write_text(unsure, encoding="utf-8")
            self.assertEqual(score_shape(case, asked_path), "caught")
            self.assertEqual(score_shape(case, risk_path), "caught")
            self.assertEqual(score_shape(case, silent_path), "missed")
            self.assertEqual(score_shape(case, unsure_path), "not-judged")

    def test_the_scripted_person_runner_can_send_a_cases_reply(self):
        import person_reply  # noqa: E402
        self.assertTrue(callable(person_reply.reply_for))
        self.assertEqual(
            person_reply.reply_for(ROOT / "evals/visit/cases/shape-loose-reply.toml"),
            "Patients should hear at once.",
        )
        self.assertEqual(
            person_reply.reply_for(ROOT / "evals/visit/cases/shape-i-dont-know.toml"),
            "I don't know.",
        )

    def test_the_shape_set_includes_the_visit_cases(self):
        import run_set  # noqa: E402
        names = {path.name for path in run_set.SHAPE}
        for name in (
            "shape-asks-outside-success.toml",
            "shape-work-not-known.toml",
            "shape-loose-reply.toml",
            "shape-i-dont-know.toml",
        ):
            self.assertIn(name, names)


if __name__ == "__main__":
    unittest.main()
