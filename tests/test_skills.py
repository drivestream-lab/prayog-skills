"""Skills hold judgement only: no paper path, attribute id, server or gh, and a length limit."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

SKILLS = ROOT / "skills"
PHASE_1 = ("shape-item", "write-requirements", "review-paper")
COMMANDS = ("check", "checklist", "next", "record", "mount")
ATTRIBUTE = re.compile(r"\b[A-Z]{3}-[GMJ]\d{2}\b")
PATHISH = re.compile(
    r"(items/|context/|runs/|formats/|skills/|evals/|docs/|"
    r"brief\.md|prd\.md|intake\.md|programme\.md|-review\.md)"
)


def skill_files() -> list[Path]:
    return sorted(SKILLS.glob("*/SKILL.md"))


class SkillsExist(unittest.TestCase):
    def test_the_three_phase_1_skills_are_there(self):
        names = {p.parent.name for p in skill_files()}
        for name in PHASE_1:
            self.assertIn(name, names)


class SkillRules(unittest.TestCase):
    def test_no_path_attribute_server_or_gh(self):
        self.assertTrue(skill_files())
        for path in skill_files():
            text = path.read_text(encoding="utf-8")
            with self.subTest(skill=path.parent.name):
                self.assertNotRegex(text, r"\bgh\b")
                self.assertIsNone(ATTRIBUTE.search(text), text)
                self.assertIsNone(PATHISH.search(text), text)
                self.assertNotIn("code-graph", text)
                self.assertNotIn("company-graph", text)
                self.assertIsNone(re.search(r"(?<![\w./])prayog\b", text), path.parent.name)
                self.assertIn(".prayog/bin/prayog", text)

    def test_each_skill_is_at_most_120_lines(self):
        for path in skill_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(lines), 120, path.parent.name)

    def test_folder_name_matches_the_header_name(self):
        for path in skill_files():
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), path)
            header = text.split("---", 2)[1]
            self.assertIn(f"name: {path.parent.name}", header)

    def test_every_named_command_is_accepted(self):
        named = re.compile(r"prayog ([a-z]+)")
        for path in skill_files():
            for command in named.findall(path.read_text(encoding="utf-8")):
                self.assertIn(command, COMMANDS, f"{path.parent.name} names {command}")
                self.assertNotEqual(main([command, "-h"]) if command != "mount" else 0, 2)

    def test_every_skill_asks_next_and_calls_record(self):
        for path in skill_files():
            text = path.read_text(encoding="utf-8")
            self.assertIn(".prayog/bin/prayog next", text, path.parent.name)
            self.assertIn(".prayog/bin/prayog record", text, path.parent.name)

    def test_writers_ask_the_full_checklist(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("checklist", text)
            self.assertIn("--all", text)

    def test_review_paper_reports_every_case_in_every_round(self):
        text = (SKILLS / "review-paper" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("every round", text)
        self.assertNotIn("first round", text)

    def test_review_paper_tests_the_same_line_against_every_other_item(self):
        text = (SKILLS / "review-paper" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("every other item", text)
        self.assertIn("same checklist line", text)

    def test_each_skill_says_never_to_estimate_seconds_or_cost(self):
        for path in skill_files():
            text = path.read_text(encoding="utf-8").lower()
            self.assertIn("never estimate", text, path.parent.name)
            self.assertIn("seconds", text)
            self.assertIn("cost", text)

    def test_shape_item_asks_for_a_number_when_the_intake_uses_a_word(self):
        text = (SKILLS / "shape-item" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("not a target", text)
        self.assertIn("most", text)
        self.assertIn("ask for the number", text)

    def test_shape_item_keeps_the_sponsors_limit_boundary(self):
        text = (SKILLS / "shape-item" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("as the sponsor gave it", text)
        self.assertIn("under 8 stays under 8", text)
        self.assertNotIn("the level it must not pass", text)

    def test_writers_never_write_change_or_remove_an_answer(self):
        for name in ("shape-item", "write-requirements"):
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("never write, change or remove an answer", text)
                self.assertIn("owner", text)

    def test_each_skill_says_how_to_end_and_holds_no_fixed_outcome(self):
        for path in skill_files():
            text = path.read_text(encoding="utf-8")
            self.assertIn("outcome:", text)
            last = [line.strip() for line in text.splitlines() if line.strip()][-1]
            self.assertFalse(last.startswith("outcome:"), path.parent.name)


if __name__ == "__main__":
    unittest.main()
