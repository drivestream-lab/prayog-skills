"""The checker against the planted cases: every code fires on its fault and on nothing clean."""
import io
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
from prayog.paper import Unreadable  # noqa: E402

CASES = sorted((ROOT / "evals").glob("*/cases/*.toml"))
BASES = sorted((ROOT / "evals").glob("*/base/items/*/*.md"))


def attributes() -> dict[str, dict]:
    return {a["id"]: a for name in formats.names() for a in formats.load(name)["attribute"]}


class CleanBase(unittest.TestCase):
    def test_every_base_paper_passes(self):
        self.assertTrue(BASES)
        for path in BASES:
            with self.subTest(paper=path.name):
                self.assertEqual([f.line() for f in checker.check(path)], [])


class EveryCodeHasATest(unittest.TestCase):
    def test_each_attribute_has_a_planted_case(self):
        covered = {plant.load(c)["attribute"] for c in CASES}
        missing = sorted(set(attributes()) - covered)
        self.assertEqual(missing, [], "attributes with no planted-fault case")

    def test_no_case_names_an_unknown_attribute(self):
        known = set(attributes()) | {"none"}
        for c in CASES:
            self.assertIn(plant.load(c)["attribute"], known, c.name)


class PlantedFaults(unittest.TestCase):
    def test_each_case(self):
        attrs = attributes()
        for c in CASES:
            case = plant.load(c)
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(c, Path(tmp) / "w")
                codes = {f.code for f in checker.check(target)}
                attr = attrs.get(case["attribute"])
                if attr is None or attr["kind"] == "judgement":
                    # Only a reviewer can catch this fault: the command must stay silent.
                    self.assertEqual(codes, set())
                else:
                    self.assertEqual(codes, {case["attribute"]})

    def test_all_findings_are_reported_not_only_the_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/prd/cases/prd-no-author.toml", Path(tmp) / "w")
            text = target.read_text().replace("- **Expectation:** E-03", "- **Expectation:** E-09")
            target.write_text(text)
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, {"PRD-G01", "PRD-M05", "PRD-M06"})


class RefusesWhenBlind(unittest.TestCase):
    """A guard that cannot read its input refuses (exit 2). It never passes."""

    def run_check(self, path) -> int:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return main(["check", str(path)])

    def planted(self, tmp, old, new, name="prd.md"):
        target = plant.plant(ROOT / "evals/prd/cases/prd-clean.toml", Path(tmp) / "w")
        target = target.parent / name
        text = target.read_text()
        self.assertIn(old, text)
        target.write_text(text.replace(old, new))
        return target.parent / "prd.md"

    def test_missing_file(self):
        self.assertEqual(self.run_check(ROOT / "no-such-paper.md"), 2)

    def test_no_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, "+++\npaper", "paper")), 2)

    def test_broken_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, 'paper = "prd"', 'paper = "prd')), 2)

    def test_unknown_kind_of_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, 'paper = "prd"', 'paper = "memo"')), 2)

    def test_format_version_without_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, "format = 1", "format = 7")), 2)

    def test_brief_it_traces_to_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, 'brief = "brief.md"', 'brief = "gone.md"')), 2)

    def test_brief_it_traces_to_is_unreadable(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, "+++\npaper", "paper", name="brief.md")), 2)

    def test_unknown_rule_type_in_a_format(self):
        fmt = formats.load("prd")
        fmt["attribute"][0]["rule"] = "no-such-rule"
        original = formats.load
        formats.load = lambda name: fmt if name == "prd" else original(name)
        try:
            with self.assertRaises(Unreadable):
                checker.check(BASES[0].parent / "prd.md")
        finally:
            formats.load = original

    def test_pass_and_findings_exit_codes(self):
        base = BASES[0].parent / "prd.md"
        self.assertEqual(self.run_check(base), 0)
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.run_check(self.planted(tmp, 'status = "in-review"', 'status = "done"')), 1)


if __name__ == "__main__":
    unittest.main()
