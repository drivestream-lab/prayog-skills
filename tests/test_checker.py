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
from tests import codes  # noqa: E402

CASES = sorted((ROOT / "evals").glob("*/cases/*.toml"))
BASES = sorted((ROOT / "evals").glob("*/base/items/*/*.md"))
PRD_CLEAN = ROOT / "evals/prd/cases/prd-clean.toml"
PRD_BASE = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"


def attributes() -> dict[str, dict]:
    return {a["id"]: a for name in formats.names() for a in formats.load(name)["attribute"]}


class CleanBase(unittest.TestCase):
    def test_every_base_paper_passes(self):
        self.assertTrue(BASES)
        for path in BASES:
            with self.subTest(paper=str(path.relative_to(ROOT))):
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

    def test_the_codes_helper_lists_every_attribute(self):
        listed = {row[0] for row in codes.listing()}
        self.assertEqual(listed, set(attributes()))

    def test_removing_a_case_would_leave_a_code_uncovered(self):
        covered = {plant.load(c)["attribute"] for c in CASES if plant.load(c)["attribute"] != "none"}
        self.assertEqual(sorted(set(attributes()) - covered), [])


class PlantedFaults(unittest.TestCase):
    def test_each_case(self):
        attrs = attributes()
        for c in CASES:
            case = plant.load(c)
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(c, Path(tmp) / "w")
                codes_found = {f.code for f in checker.check(target)}
                attr = attrs.get(case["attribute"])
                if attr is None or attr["kind"] == "judgement":
                    self.assertEqual(codes_found, set())
                else:
                    self.assertEqual(codes_found, {case["attribute"]})

    def test_all_findings_are_reported_not_only_the_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/prd/cases/prd-no-author.toml", Path(tmp) / "w")
            text = target.read_text().replace("- **Expectation:** E-03", "- **Expectation:** E-09")
            target.write_text(text)
            found = {f.code for f in checker.check(target)}
            self.assertEqual(found, {"PRD-G01", "PRD-M05", "PRD-M06"})

    def test_a_judgement_case_passes_the_command_clean(self):
        attrs = attributes()
        for c in CASES:
            case = plant.load(c)
            attr = attrs.get(case["attribute"])
            if attr is None or attr["kind"] != "judgement":
                continue
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(c, Path(tmp) / "w")
                self.assertEqual(checker.check(target), [])


class RefusesWhenBlind(unittest.TestCase):
    """A guard that cannot read its input refuses (exit 2). It never passes."""

    def run_check(self, path) -> tuple[int, str]:
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = main(["check", str(path)])
        return code, err.getvalue()

    def planted(self, tmp, old, new, name="prd.md"):
        target = plant.plant(PRD_CLEAN, Path(tmp) / "w")
        paper = target.parent / name
        text = paper.read_text()
        self.assertIn(old, text)
        paper.write_text(text.replace(old, new, 1))
        return target.parent / "prd.md"

    def assert_refused(self, path, refusal):
        code, err = self.run_check(path)
        self.assertEqual(code, 2)
        self.assertIn(f"refused: {refusal}:", err)

    def test_missing_file(self):
        self.assert_refused(ROOT / "no-such-paper.md", "NO-FILE")

    def test_no_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assert_refused(self.planted(tmp, "+++\npaper", "paper"), "NO-HEADER")

    def test_broken_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assert_refused(self.planted(tmp, 'paper = "prd"', "paper = ["), "BAD-HEADER")

    def test_unknown_kind_of_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assert_refused(self.planted(tmp, 'paper = "prd"', 'paper = "memo"'), "UNKNOWN-PAPER")

    def test_format_version_without_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assert_refused(self.planted(tmp, "format = 1", "format = 7"), "BAD-FORMAT-VERSION")

    def test_brief_it_traces_to_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assert_refused(self.planted(tmp, 'brief = "brief.md"', 'brief = "gone.md"'), "NO-FILE")

    def test_brief_it_traces_to_is_unreadable(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assert_refused(self.planted(tmp, "+++\npaper", "paper", name="brief.md"), "NO-HEADER")

    def test_unknown_rule_type_in_a_format(self):
        fmt = formats.load("prd")
        fmt["attribute"][0]["rule"] = "no-such-rule"
        original = formats.load
        formats.load = lambda name: fmt if name == "prd" else original(name)
        try:
            with self.assertRaises(Unreadable) as caught:
                checker.check(PRD_BASE)
            self.assertEqual(caught.exception.code, "UNKNOWN-RULE")
        finally:
            formats.load = original

    def test_pass_and_findings_exit_codes(self):
        code, _ = self.run_check(PRD_BASE)
        self.assertEqual(code, 0)
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = self.run_check(self.planted(tmp, 'status = "in-review"', 'status = "done"'))
            self.assertEqual(code, 1)


class Checklist(unittest.TestCase):
    def test_all_lists_every_prd_attribute(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["checklist", "prd", "--all"]), 0)
        text = out.getvalue()
        for attr in formats.load("prd")["attribute"]:
            self.assertIn(attr["id"], text)

    def test_without_all_lists_only_judgement(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["checklist", "prd"]), 0)
        text = out.getvalue()
        for attr in formats.load("prd")["attribute"]:
            if attr["kind"] == "judgement":
                self.assertIn(attr["id"], text)
            else:
                self.assertNotIn(attr["id"], text)


class PathsAndFormats(unittest.TestCase):
    def test_the_prd_path_is_declared_in_its_format(self):
        text = (ROOT / "formats/prd.toml").read_text(encoding="utf-8")
        self.assertIn('path = "items/{id}/prd.md"', text)

    def test_the_command_does_not_contain_a_paper_path(self):
        for path in (ROOT / "prayog").glob("*.py"):
            body = path.read_text(encoding="utf-8")
            self.assertNotIn("items/{id}/", body, path.name)
            self.assertNotIn("items/INIT-", body, path.name)

    def test_a_judgement_format_with_a_rule_is_refused_when_loaded(self):
        with tempfile.TemporaryDirectory() as tmp:
            spoiled = Path(tmp) / "prd.toml"
            text = (ROOT / "formats/prd.toml").read_text(encoding="utf-8")
            spoiled.write_text(text.replace(
                'id = "PRD-J01"\nkind = "judgement"\n',
                'id = "PRD-J01"\nkind = "judgement"\nrule = "max-words"\n',
                1,
            ))
            original = formats.FORMATS
            formats.FORMATS = Path(tmp)
            try:
                with self.assertRaises(Unreadable) as caught:
                    formats.load("prd")
                self.assertEqual(caught.exception.code, "BAD-FORMAT")
            finally:
                formats.FORMATS = original


if __name__ == "__main__":
    unittest.main()
