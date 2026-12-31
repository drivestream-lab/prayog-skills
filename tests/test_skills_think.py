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
    "BRF-M40": "BRF-M40",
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

    def test_the_runner_starts_the_agent_with_the_prompt_and_no_case_name(self):
        text = (ROOT / "evals/run.py").read_text(encoding="utf-8")
        self.assertIn("PROMPT.txt", text)
        self.assertNotIn("check-prd-undecided", text)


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
