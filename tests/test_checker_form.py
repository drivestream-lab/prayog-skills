"""C4: the form of a paper is tested by its kinds of rule."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog import checker, formats  # noqa: E402
from form_lines import BASE, break_line, copy_sound, form_attributes  # noqa: E402

RULE_KINDS = sorted(formats.RULES)


class RuleKinds(unittest.TestCase):
    def test_each_rule_kind_has_a_sound_and_a_faulty_example(self):
        seen = {attr["rule"] for _paper, _fmt, attr in form_attributes()}
        self.assertEqual(sorted(seen), RULE_KINDS)
        by_rule = {}
        for paper, fmt, attr in form_attributes():
            by_rule.setdefault(attr["rule"], (paper, fmt, attr))
        for rule, (paper, fmt, attr) in by_rule.items():
            with self.subTest(rule=rule):
                _folder, sound = copy_sound(paper)
                self.assertEqual([f.code for f in checker.check(sound)], [])
                folder, path = copy_sound(paper)
                break_line(path, fmt, attr)
                codes = {f.code for f in checker.check(path)}
                self.assertIn(attr["id"], codes)


class EveryFormLine(unittest.TestCase):
    def test_every_form_line_is_broken_once_and_reported(self):
        rows = form_attributes()
        self.assertTrue(rows)
        for paper, fmt, attr in rows:
            with self.subTest(line=attr["id"]):
                folder, path = copy_sound(paper)
                break_line(path, fmt, attr)
                codes = {f.code for f in checker.check(path)}
                self.assertEqual(codes, {attr["id"]}, (attr["id"], sorted(codes)))

    def test_each_sound_paper_passes(self):
        for paper in BASE:
            with self.subTest(paper=paper):
                _folder, path = copy_sound(paper)
                self.assertEqual([f.line() for f in checker.check(path)], [])

    def test_a_said_source_that_names_a_programme_role_is_accepted(self):
        _folder, path = copy_sound("brief")
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "- **Source:** intake",
                "- **Source:** said: sponsor, 2026-12-28",
                1,
            ),
            encoding="utf-8",
        )
        self.assertEqual([f.line() for f in checker.check(path)], [])

    def test_a_said_source_that_names_a_person_is_prd_m24(self):
        _folder, path = copy_sound("prd")
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "- **Source:** proposed",
                "- **Source:** said: Priya Nair, 2026-12-28",
                1,
            ),
            encoding="utf-8",
        )
        self.assertEqual({f.code for f in checker.check(path)}, {"PRD-M24"})


if __name__ == "__main__":
    unittest.main()
