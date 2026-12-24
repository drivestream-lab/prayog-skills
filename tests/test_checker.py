"""The checker against the planted cases: every code fires on its fault and on nothing clean."""
import io
import json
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
from tests.codes import all_codes  # noqa: E402

CASES = sorted((ROOT / "evals").glob("*/cases/*.toml"))
BASES = [
    path for path in sorted((ROOT / "evals").glob("*/base/**/*.md"))
    if path.name != "programme.md"
]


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

    def test_codes_helper_lists_every_attribute(self):
        self.assertEqual(sorted(all_codes()), sorted(attributes()))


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

    def test_min_items_does_not_fire_on_an_absent_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/prd/cases/prd-brief-risk-dropped.toml", Path(tmp) / "w")
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, set())


class Formats(unittest.TestCase):
    def test_every_format_has_the_closed_list_keys(self):
        required = ("paper", "version", "path", "max_words", "skill", "role", "home", "per", "keeps")
        for name in formats.names():
            fmt = formats.load(name)
            for key in required:
                self.assertIn(key, fmt, f"{name} lacks {key}")
            self.assertIn("needs", fmt)
            self.assertIn("blocks", fmt)

    def test_the_brief_starts_from_intake(self):
        self.assertEqual(formats.load("brief")["starts_from"], "items/{id}/intake.md")

    def test_no_record_format_links_to_a_working_paper(self):
        working = {name for name in formats.names() if formats.load(name).get("keeps") == "working"}
        for name in formats.names():
            fmt = formats.load(name)
            if fmt.get("keeps") not in ("record", "standing"):
                continue
            links = []
            links.extend(fmt.get("after") or [])
            for attr in fmt["attribute"]:
                target = attr.get("target")
                if target:
                    links.append(target.partition(":")[0])
            for other in working:
                self.assertNotIn(other, links, f"{name} names working paper {other}")

    def test_a_judgement_attribute_that_names_a_rule_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "formats"
            broken.mkdir()
            text = (ROOT / "formats" / "prd.toml").read_text(encoding="utf-8")
            text = text.replace(
                'id = "PRD-J01"\nkind = "judgement"\n',
                'id = "PRD-J01"\nkind = "judgement"\nrule = "max-words"\n',
            )
            (broken / "prd.toml").write_text(text, encoding="utf-8")
            original = formats.FORMATS
            formats.FORMATS = broken
            try:
                with self.assertRaises(Unreadable) as raised:
                    formats.load("prd")
                self.assertEqual(raised.exception.code, "bad-format")
            finally:
                formats.FORMATS = original


class RefusesWhenBlind(unittest.TestCase):
    """A guard that cannot read its input refuses (exit 2). It never passes."""

    def run_cmd(self, argv) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def planted(self, tmp, old, new, name="prd.md", case="evals/prd/cases/prd-clean.toml"):
        target = plant.plant(ROOT / case, Path(tmp) / "w")
        paper = target.parent / name
        text = paper.read_text()
        self.assertIn(old, text)
        paper.write_text(text.replace(old, new))
        return paper if name != "prd.md" else target.parent / "prd.md"

    def refused(self, argv, code):
        exit_code, out, err = self.run_cmd(argv)
        self.assertEqual(exit_code, 2)
        self.assertIn(code, err + out)
        return exit_code, out, err

    def test_missing_file(self):
        self.refused(["check", str(ROOT / "no-such-paper.md")], "no-file")

    def test_no_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, "+++\npaper", "paper")
            self.refused(["check", str(path)], "no-header")

    def test_broken_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, 'paper = "prd"', 'paper = "prd')
            self.refused(["check", str(path)], "bad-header")

    def test_unknown_kind_of_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, 'paper = "prd"', 'paper = "memo"')
            self.refused(["check", str(path)], "unknown-paper")

    def test_format_version_without_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, "format = 1", "format = 7")
            self.refused(["check", str(path)], "wrong-format")

    def test_brief_it_traces_to_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, 'brief = "brief.md"', 'brief = "gone.md"')
            self.refused(["check", str(path)], "no-file")

    def test_review_opens_the_paper_named_in_of(self):
        with tempfile.TemporaryDirectory() as tmp:
            planted = plant.plant(ROOT / "evals/review/cases/review-clean.toml", Path(tmp) / "w")
            review = planted.parent / "prd-review.md"
            (planted.parent / "prd.md").unlink()
            self.refused(["check", str(review)], "no-file")

    def test_unknown_rule_type_in_a_format(self):
        fmt = formats.load("prd")
        fmt["attribute"][0]["rule"] = "no-such-rule"
        original = formats.load
        formats.load = lambda name: fmt if name == "prd" else original(name)
        try:
            with self.assertRaises(Unreadable) as raised:
                checker.check(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")
            self.assertEqual(raised.exception.code, "unknown-rule")
        finally:
            formats.load = original

    def test_bad_format_missing_required_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "formats"
            broken.mkdir()
            (broken / "prd.toml").write_text('paper = "prd"\n', encoding="utf-8")
            original = formats.FORMATS
            formats.FORMATS = broken
            try:
                with self.assertRaises(Unreadable) as raised:
                    formats.load("prd")
                self.assertEqual(raised.exception.code, "bad-format")
            finally:
                formats.FORMATS = original

    def test_checklist_unknown_paper(self):
        self.refused(["checklist", "memo"], "unknown-paper")

    def test_pass_and_findings_exit_codes(self):
        base = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
        code, _, _ = self.run_cmd(["check", str(base)])
        self.assertEqual(code, 0)
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, 'status = "in-review"', 'status = "done"')
            code, _, _ = self.run_cmd(["check", str(path)])
            self.assertEqual(code, 1)

    def test_check_json_shape(self):
        base = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
        code, out, _ = self.run_cmd(["check", str(base), "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data, {"findings": []})
        code, out, err = self.run_cmd(["check", str(ROOT / "no-such-paper.md"), "--json"])
        self.assertEqual(code, 2)
        data = json.loads(out)
        self.assertEqual(data["refused"]["code"], "no-file")

    def test_checklist_json_shape(self):
        code, out, _ = self.run_cmd(["checklist", "prd", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIn("attributes", data)
        self.assertTrue(data["attributes"])
        row = data["attributes"][0]
        self.assertEqual(set(row), {"code", "kind", "must_fix", "statement"})
        code, out_all, _ = self.run_cmd(["checklist", "prd", "--all", "--json"])
        self.assertEqual(code, 0)
        all_rows = json.loads(out_all)["attributes"]
        self.assertGreater(len(all_rows), len(data["attributes"]))


if __name__ == "__main__":
    unittest.main()
