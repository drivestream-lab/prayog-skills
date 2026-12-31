"""V5: the four skills judge inside the scope."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402

SKILLS = ROOT / "skills"
UNNAMED = ROOT / "evals/product/check-prd-unnamed-edge.toml"
NAMED = ROOT / "tests/carried/prd/cases/prd-named-scope-edge.toml"


def skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


class ScopeSkills(unittest.TestCase):
    def test_writers_cut_the_scope_first_and_name_each_edge(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("cut the scope first", text)
                self.assertIn("name each edge", text)
                self.assertIn("owner's word", text)

    def test_review_asks_nothing_on_what_is_out_and_holds_an_unnamed_edge(self):
        text = skill("review-paper").lower()
        self.assertIn("asks for nothing on what is out", text)
        self.assertIn("unnamed edge", text)
        self.assertIn("must fix", text)
        self.assertIn("start to end", text)

    def test_settling_may_let_a_finding_stand_because_it_is_out(self):
        text = skill("settle-paper").lower()
        self.assertIn("out of scope", text)
        self.assertIn("stands", text)

    def test_all_four_leave_a_small_point_after_a_pass_to_the_list(self):
        for name in ("shape-item", "write-requirements", "review-paper", "settle-paper"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("after a pass", text)
                self.assertIn("the list", text)


class ScopeCases(unittest.TestCase):
    def test_the_two_judgement_cases_pass_the_command_clean(self):
        for path in (UNNAMED, NAMED):
            with self.subTest(case=path.name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(path, Path(tmp) / "w")
                papers = [
                    paper for paper in Path(tmp).rglob("*.md")
                    if paper.name != "intake.md"
                ]
                self.assertTrue(papers, path.name)
                for paper in papers:
                    self.assertEqual([f.line() for f in checker.check(paper)], [], str(paper))

    def test_the_unnamed_edge_is_must_fix(self):
        case = plant.load(UNNAMED)
        self.assertEqual(case["id"], "check-prd-unnamed-edge")
        self.assertIn("must fix", (case.get("expected") or case.get("right") or "").lower())
        self.assertIn("unnamed", case["fault"].lower())

    def test_the_named_edge_asks_for_nothing_there(self):
        case = plant.load(NAMED)
        self.assertEqual(case["attribute"], "PRD-J23")
        self.assertIn("nothing", case["expected"].lower())
        self.assertIn("named", case["fault"].lower())


class MovedScriptFaults(unittest.TestCase):
    def test_an_out_of_scope_entry_does_not_say_why(self):
        with tempfile.TemporaryDirectory() as tmp:
            brief = Path(tmp) / "brief.md"
            text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
            brief.write_text(
                text.replace("- **Why:** because those need a separate policy review.\n", ""),
                encoding="utf-8",
            )
            found = checker.check(brief)
            self.assertTrue(found)
            self.assertTrue(any("Why" in f.detail or "why" in f.line().lower() for f in found), [f.line() for f in found])

    def test_out_of_scope_has_no_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "w"
            sys.path.insert(0, str(ROOT / "tests"))
            from form_lines import copy_sound
            _folder, prd = copy_sound("prd")
            work = prd.parent.parent.parent
            text = prd.read_text(encoding="utf-8")
            start = text.find("## Out of scope")
            end = text.find("## Open questions")
            prd.write_text(text[:start] + "## Out of scope\n\nNothing further is listed.\n\n" + text[end:], encoding="utf-8")
            found = {f.code for f in checker.check(prd)}
            self.assertIn("PRD-M08", found)
