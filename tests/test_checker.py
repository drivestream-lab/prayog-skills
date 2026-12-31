"""The checker against the planted cases: every code fires on its fault and on nothing clean."""
import io
import json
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
from prayog.paper import Unreadable  # noqa: E402
from tests.codes import all_codes  # noqa: E402

PAPERS = set(formats.names())
sys.path.insert(0, str(ROOT / "tests"))
from form_lines import broken, form_attributes  # noqa: E402

CASES = form_attributes()
BASES = sorted(
    p for p in (ROOT / "evals").glob("*/base/**/*.md")
    if p.relative_to(ROOT / "evals").parts[0] in PAPERS and p.name != "intake.md"
)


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
        covered = {attr["id"] for _paper, _fmt, attr in CASES}
        # K1: these faults are decided by a script, so a unit test holds them.
        unit_tested = {
            "BRF-M30", "BRF-M41", "BRF-M50", "BRF-M51", "BRF-M52",
            "PRD-M48", "PRD-M49", "PRD-M50", "PRD-M51", "BRF-M43", "BRF-M53", "BRF-M54",
            "BRF-M55", "BRF-M56", "REV-M07", "REV-M08", "REV-M09",
            "BRF-M39", "PRD-M41", "REV-G03", "BRF-M57", "PRD-M52", "BRF-J06", "PRD-M08",
            "REV-M10",
        }
        judgement = {aid for aid, attr in attributes().items() if attr["kind"] == "judgement"}
        missing = sorted(set(attributes()) - covered - unit_tested - judgement)
        self.assertEqual(missing, [], "form attributes with no planted-fault case")

    def test_no_case_names_an_unknown_attribute(self):
        known = set(attributes()) | {"none"}
        for _paper, _fmt, attr in CASES:
            self.assertIn(attr["id"], known, attr["id"])

    def test_codes_helper_lists_every_attribute(self):
        self.assertEqual(sorted(all_codes()), sorted(attributes()))


class PlantedFaults(unittest.TestCase):
    def test_each_case(self):
        for _paper, _fmt, attr in CASES:
            with self.subTest(case=attr["id"]):
                target = broken(attr["id"])
                codes = {f.code for f in checker.check(target)}
                self.assertEqual(codes, {attr["id"]})

    def test_all_findings_are_reported_not_only_the_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = broken("PRD-G01")
            text = target.read_text().replace("- **Expectation:** EXP-03", "- **Expectation:** EXP-09")
            target.write_text(text)
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, {"PRD-G01", "PRD-M05", "PRD-M06"})

    def test_min_items_does_not_fire_on_an_absent_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/prd/cases/prd-brief-risk-dropped.toml", Path(tmp) / "w")
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, set())


class Formats(unittest.TestCase):
    def test_every_format_has_the_closed_list_keys(self):
        required = ("paper", "version", "path", "skill", "role", "home", "per", "keeps")
        for name in formats.names():
            fmt = formats.load(name)
            for key in required:
                self.assertIn(key, fmt, f"{name} lacks {key}")
            self.assertIn("needs", fmt)
            self.assertIn("blocks", fmt)

    def test_the_brief_starts_from_intake(self):
        self.assertEqual(formats.load("brief")["starts_from"], "items/{id}/intake.md")

    def test_prd_j05_says_an_answer_is_the_owners_decision(self):
        statement = next(
            a["statement"] for a in formats.load("prd")["attribute"] if a["id"] == "PRD-J05"
        )
        self.assertIn("Answer", statement)
        self.assertIn("owner", statement.lower())
        self.assertIn("confirmed", statement.lower())

    def test_the_brief_path_and_the_review_blocks_flag(self):
        self.assertEqual(formats.load("brief")["path"], "items/{id}/brief.md")
        self.assertIs(formats.load("review")["blocks"], True)

    def test_the_rule_tables_are_the_same_set(self):
        self.assertEqual(set(checker.RULES), formats.RULES)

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
                'id = "PRD-J01"\nkind = "judgement"\nrule = "min-items"\n',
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

    def planted(self, tmp, old, new, name="prd.md", case="evals/product/check-prd-sound.toml"):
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

    def test_brief_it_traces_to_is_unreadable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, "+++\npaper", "paper", name="brief.md")
            self.refused(["check", str(path)], "no-header")

    def test_review_opens_the_paper_named_in_of(self):
        with tempfile.TemporaryDirectory() as tmp:
            planted = plant.plant(ROOT / "tests/carried/review/cases/review-clean.toml", Path(tmp) / "w")
            review = planted.parent / "prd-review.md"
            (planted.parent / "prd.md").unlink()
            self.refused(["check", str(review)], "no-file")

    def with_formats(self, mutate):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        broken = Path(tmp.name) / "formats"
        shutil.copytree(ROOT / "formats", broken)
        mutate(broken)
        original = formats.FORMATS
        formats.FORMATS = broken
        self.addCleanup(lambda: setattr(formats, "FORMATS", original))
        return broken

    def test_unknown_rule_type_in_a_format(self):
        def mutate(folder):
            path = folder / "prd.toml"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace('rule = "header-field"', 'rule = "no-such-rule"', 1), encoding="utf-8")

        self.with_formats(mutate)
        with self.assertRaises(Unreadable) as raised:
            checker.check(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")
        self.assertEqual(raised.exception.code, "unknown-rule")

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

    def test_unreadable_context_file_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/product/check-context-sound.toml", Path(tmp) / "w")
            target.write_text(target.read_text().replace("+++\npaper", "paper", 1))
            self.refused(["check", str(target)], "no-header")

    def test_pass_and_findings_exit_codes(self):
        base = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
        code, _, _ = self.run_cmd(["check", str(base)])
        self.assertEqual(code, 0)
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted(tmp, 'status = "in-review"', 'status = "done"')
            code, _, _ = self.run_cmd(["check", str(path)])
            self.assertEqual(code, 1)

    def test_an_unexpected_error_is_a_refusal_with_a_code(self):
        from unittest.mock import patch
        err = io.StringIO()
        with patch.object(checker, "check", side_effect=RuntimeError("boom")):
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                code = checker.run("prd.md", False)
        self.assertEqual(code, 2)
        self.assertRegex(err.getvalue(), r"refused: [a-z0-9-]+:")

    def test_an_unexpected_checklist_error_is_a_refusal_with_a_code(self):
        from unittest.mock import patch
        from prayog import checklist
        err = io.StringIO()
        with patch.object(checklist, "attributes", side_effect=RuntimeError("boom")):
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                code = checklist.run("prd", False, False)
        self.assertEqual(code, 2)
        self.assertRegex(err.getvalue(), r"refused: [a-z0-9-]+:")

    def test_check_json_shape(self):
        base = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
        code, out, _ = self.run_cmd(["check", str(base), "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["findings"], [])
        self.assertIn("words", data)
        self.assertNotIn("max_words", data)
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


class ReviewFindings(unittest.TestCase):
    """Must-fix findings of the scratch.0 review, each with a test."""

    def run_cmd(self, argv) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def planted_prd(self, tmp):
        return plant.plant(ROOT / "evals/product/check-prd-sound.toml", Path(tmp) / "w")

    def planted_brief(self, tmp):
        return plant.plant(ROOT / "evals/product/check-brief-sound.toml", Path(tmp) / "w")

    def planted_review(self, tmp):
        return plant.plant(ROOT / "tests/carried/review/cases/review-clean.toml", Path(tmp) / "w")

    def codes(self, path):
        return {f.code for f in checker.check(path)}

    def refused(self, argv, code):
        exit_code, out, err = self.run_cmd(argv)
        self.assertEqual(exit_code, 2)
        self.assertIn(code, err + out)
        return err + out

    def with_formats(self, mutate):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        broken = Path(tmp.name) / "formats"
        shutil.copytree(ROOT / "formats", broken)
        mutate(broken)
        original = formats.FORMATS
        formats.FORMATS = broken
        self.addCleanup(lambda: setattr(formats, "FORMATS", original))

    def test_appetite_without_an_item_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_brief(tmp)
            text = path.read_text()
            path.write_text(text.replace(
                "### APP-01 Worth\n- **Time:** 6 weeks\n- **Cost:** not given\n",
                "To be agreed.\n",
            ))
            self.assertIn("BRF-M17", self.codes(path))

    def test_expectations_as_a_plain_bullet_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_brief(tmp)
            text = path.read_text()
            start = text.index("### EXP-01")
            end = text.index("## Appetite")
            path.write_text(text[:start] + "- To be written.\n\n" + text[end:])
            self.assertIn("BRF-M04", self.codes(path))

    def test_risks_as_a_plain_bullet_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_brief(tmp)
            text = path.read_text()
            path.write_text(text.replace(
                "### RSK-01 Members confirm arrival\n- **Kind:** bet\n- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.\n",
                "- None known.\n",
            ))
            self.assertIn("BRF-M16", self.codes(path))

    def test_requirements_as_prose_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            start = text.index("### REQ-01")
            end = text.index("## Risks")
            path.write_text(
                text[:start] + "TBD\n\n" + text[end:].replace(
                    "- **Why:** Payments.\n",
                    "- **Why:** Payments.\n- EXP-01, EXP-02 and EXP-03.\n",
                )
            )
            self.assertIn("PRD-M19", self.codes(path))

    def test_approved_question_as_prose_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text().replace('status = "in-review"', 'status = "approved"')
            start = text.index("### OPQ-01")
            path.write_text(text[:start] + "Should a member who misses bookings lose self-booking?\n")
            self.assertIn("PRD-M20", self.codes(path))

    def test_a_repeated_section_keeps_the_first_faults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            first = (
                "## Requirements\n\n"
                "### REQ-9 Broken\n"
                "- **Can:** Book a room.\n"
                "- **Example:** 1 booking.\n"
                "- **Expectation:** EXP-01\n"
                "- **Affects:** The member.\n\n"
            )
            path.write_text(text.replace("## Requirements\n", first, 1))
            codes = self.codes(path)
            self.assertIn("PRD-M02", codes)
            self.assertIn("PRD-M03", codes)

    def test_a_repeated_field_does_not_hide_the_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_brief(tmp)
            text = path.read_text()
            path.write_text(text.replace("- **Hold:** must\n", "- **Hold:** maybe\n- **Hold:** must\n", 1))
            self.assertIn("BRF-M07", self.codes(path))

    def test_a_paper_that_is_not_utf8_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            path.write_bytes(b"\xff\xfe not utf-8")
            self.refused(["check", str(path)], "no-file")

    def test_a_format_with_a_broken_pattern_is_refused(self):
        def mutate(folder):
            path = folder / "prd.toml"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace('pattern = "\\\\d"', 'pattern = "["', 1), encoding="utf-8")

        self.with_formats(mutate)
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            self.refused(["check", str(path)], "bad-format")

    def test_a_linked_brief_of_the_wrong_format_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            brief = path.parent / "brief.md"
            brief.write_text(brief.read_text().replace("format = 1", "format = 7", 1))
            self.refused(["check", str(path)], "wrong-format")

    def test_a_review_of_an_unknown_kind_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            planted = self.planted_review(tmp)
            review = planted.parent / "prd-review.md"
            prd = planted.parent / "prd.md"
            prd.write_text(prd.read_text().replace('paper = "prd"', 'paper = "memo"', 1))
            self.refused(["check", str(review)], "unknown-paper")

    def test_a_review_of_a_paper_with_the_wrong_format_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            planted = self.planted_review(tmp)
            review = planted.parent / "prd-review.md"
            prd = planted.parent / "prd.md"
            prd.write_text(prd.read_text().replace("format = 1", "format = 7", 1))
            self.refused(["check", str(review)], "wrong-format")

    def test_a_missing_required_key_after_version_is_refused(self):
        for key in ("home", "per", "keeps", "path", "skill", "role"):
            def mutate(folder, key=key):
                path = folder / "prd.toml"
                lines = [line for line in path.read_text(encoding="utf-8").splitlines(True) if not line.startswith(f"{key} =")]
                path.write_text("".join(lines), encoding="utf-8")

            with self.subTest(key=key):
                self.with_formats(mutate)
                with self.assertRaises(Unreadable) as raised:
                    formats.load("prd")
                self.assertEqual(raised.exception.code, "bad-format")

    def test_repeated_item_ids_are_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            path.write_text(text.replace("### REQ-02 See and cancel own bookings", "### REQ-01 See and cancel own bookings", 1))
            self.assertIn("PRD-M02", self.codes(path))

    def test_more_than_four_options_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            path.write_text(text.replace(
                "- **Options:** (a) No limit in the first release. (b) A 2-week pause after 3 missed bookings.",
                "- **Options:** (a) One. (b) Two. (c) Three. (d) Four. (e) Five.",
            ))
            self.assertIn("PRD-M12", self.codes(path))

    def test_an_empty_required_section_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            start = text.index("## Outcome")
            end = text.index("## Requirements")
            path.write_text(text[:start] + "## Outcome\n\n" + text[end:])
            self.assertIn("PRD-M01", self.codes(path))

    def test_each_prd_header_field_is_required(self):
        removals = {
            "id": 'id = "INIT-LIB-001"\n',
            "status": 'status = "in-review"\n',
            "brief": 'brief = "brief.md"\n',
            "author": 'author = "Product manager"\n',
        }
        for field, line in removals.items():
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                path = self.planted_prd(tmp)
                path.write_text(path.read_text().replace(line, "", 1))
                if field == "brief":
                    self.refused(["check", str(path)], "no-file")
                else:
                    self.assertIn("PRD-G01", self.codes(path))

    def test_word_count_does_not_include_the_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            long_author = "word " * 3000
            path.write_text(text.replace('author = "Product manager"', f'author = "{long_author.strip()}"', 1))
            self.assertEqual(self.codes(path), set())

    def test_an_unknown_section_is_refused_and_names_every_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_brief(tmp)
            text = path.read_text()
            path.write_text(text.replace("## Risks", "## Risk", 1) + "\n## Appendix\n\nNotes.\n")
            message = self.refused(["check", str(path)], "unknown-section")
            self.assertIn("Risk", message)
            self.assertIn("Appendix", message)

    def test_a_field_that_belongs_to_no_item_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            path.write_text(text.replace("## Outcome\n", "## Outcome\n\n- **Who:** A member.\n", 1))
            self.refused(["check", str(path)], "unknown-section")

    def test_out_of_scope_matches_whole_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            text = text.replace("- **Expectation:** EXP-03\n", "- **Expectation:** EXP-01\n", 1)
            text = text.replace("- **Why:** Payments.\n", "- **Why:** Payments.\n- EXP-030 is a later idea.\n", 1)
            path.write_text(text)
            self.assertIn("PRD-M06", self.codes(path))

    def test_an_option_letter_in_prose_is_not_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            text = path.read_text()
            path.write_text(text.replace(
                "- **Options:** (a) No limit in the first release. (b) A 2-week pause after 3 missed bookings.",
                "- **Options:** (a) No limit in the first release. Unlike (b), which was dropped.",
            ))
            self.assertIn("PRD-M12", self.codes(path))

    def test_an_unknown_format_key_is_refused(self):
        def mutate(folder):
            path = folder / "review.toml"
            text = path.read_text(encoding="utf-8")
            path.write_text("block = true\n" + text, encoding="utf-8")

        self.with_formats(mutate)
        with self.assertRaises(Unreadable) as raised:
            formats.load("review")
        self.assertEqual(raised.exception.code, "bad-format")

    def test_section_fields_as_text_are_refused(self):
        def mutate(folder):
            path = folder / "brief.toml"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace('fields = ["Time"]', 'fields = "Time"', 1), encoding="utf-8")

        self.with_formats(mutate)
        with self.assertRaises(Unreadable) as raised:
            formats.load("brief")
        self.assertEqual(raised.exception.code, "bad-format")

    def test_header_vocab_values_must_be_a_list(self):
        def mutate(folder):
            path = folder / "prd.toml"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace('values = ["draft", "in-review", "approved"]', "values = 3", 1), encoding="utf-8")

        self.with_formats(mutate)
        with self.assertRaises(Unreadable) as raised:
            formats.load("prd")
        self.assertEqual(raised.exception.code, "bad-format")
        code, out, err = self.run_cmd(["checklist", "prd"])
        self.assertEqual(code, 2)
        self.assertIn("bad-format", err + out)

    def test_home_per_and_keeps_must_be_allowed_values(self):
        originals = {"home": 'home = "meta"', "per": 'per = "item"', "keeps": 'keeps = "record"'}
        for key, bad in (("home", "attic"), ("per", "team"), ("keeps", "forever")):
            def mutate(folder, key=key, bad=bad):
                path = folder / "prd.toml"
                text = path.read_text(encoding="utf-8")
                path.write_text(text.replace(originals[key], f'{key} = "{bad}"', 1), encoding="utf-8")

            with self.subTest(key=key):
                self.with_formats(mutate)
                with self.assertRaises(Unreadable) as raised:
                    formats.load("prd")
                self.assertEqual(raised.exception.code, "bad-format")

    def test_an_indented_line_continues_a_field(self):
        from prayog.paper import read
        paper = read(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")
        example = paper.sections["requirements"].items[0].fields["Example"]
        self.assertIn("Thursday 14:00", example)
        self.assertIn("told it is taken", example)

    def test_each_brief_header_field_is_required(self):
        removals = {
            "id": 'id = "INIT-LIB-001"\n',
            "status": 'status = "approved"\n',
        }
        for field, line in removals.items():
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                path = self.planted_brief(tmp)
                path.write_text(path.read_text().replace(line, "", 1))
                self.assertIn("BRF-G01", self.codes(path))

    def test_each_review_header_field_is_required(self):
        removals = {
            "of": 'of = "prd"\n',
            "round": "round = 1\n",
            "verdict": 'verdict = "pass"\n',
            "reviewer": 'reviewer = "Reviewer"\n',
        }
        for field, line in removals.items():
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                planted = self.planted_review(tmp)
                review = planted.parent / "prd-review.md"
                review.write_text(review.read_text().replace(line, "", 1))
                self.assertIn("REV-G01", self.codes(review))

    def test_unknown_header_keys_are_each_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            planted = self.planted_review(tmp)
            review = planted.parent / "prd-review.md"
            review.write_text(
                review.read_text(encoding="utf-8").replace(
                    "reviewer = \"Reviewer\"\n",
                    "reviewer = \"Reviewer\"\nstatus = \"draft\"\nid = \"INIT-LIB-001\"\n",
                    1,
                ),
                encoding="utf-8",
            )
            findings = checker.check(review)
            details = " ".join(f.detail for f in findings)
            self.assertEqual({f.code for f in findings}, {"REV-G01"})
            self.assertIn("'status'", details)
            self.assertIn("'id'", details)
            self.assertEqual(len(findings), 2)

    def test_a_prd_unknown_header_key_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_prd(tmp)
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "author = \"Product manager\"\n",
                    "author = \"Product manager\"\nzzz = \"extra\"\n",
                    1,
                ),
                encoding="utf-8",
            )
            findings = checker.check(path)
            self.assertEqual({f.code for f in findings}, {"PRD-G01"})
            self.assertTrue(any("zzz" in f.detail for f in findings))

    def test_the_appetite_case_keeps_the_central_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = plant.plant(ROOT / "tests/carried/brief/cases/brief-appetite-too-small.toml", Path(tmp) / "w")
            text = path.read_text()
            self.assertIn("Central branch", text)
            self.assertNotIn("every branch", text)
            self.assertNotIn("all four branches", text)
            self.assertEqual(self.codes(path), set())

    def test_a_brief_header_kind_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.planted_brief(tmp)
            text = path.read_text().replace(
                'status = "approved"\n',
                'status = "approved"\nKind = "x"\n',
                1,
            )
            path.write_text(text)
            findings = checker.check(path)
            self.assertEqual({f.code for f in findings}, {"BRF-G01"})
            self.assertTrue(any("Kind" in f.detail for f in findings))

    def test_the_clean_shape_intake_names_the_sponsor_and_the_cost(self):
        text = (ROOT / "evals/shape/base/items/INIT-LIB-001/intake.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("This comes from the Head of library services, who sponsors it."))
        self.assertIn("about 240 study room bookings a month", text)
        self.assertIn("about 30 hours a month", text)

    def test_no_evidence_cases_remove_the_how_often_sentence(self):
        with tempfile.TemporaryDirectory() as tmp:
            brief = plant.plant(ROOT / "tests/carried/brief/cases/brief-no-evidence.toml", Path(tmp) / "b")
            self.assertNotIn("240 study room bookings", brief.read_text())
            intake = plant.plant(ROOT / "tests/carried/shape/cases/shape-no-evidence.toml", Path(tmp) / "s")
            self.assertNotIn("240 study room bookings", intake.read_text())

    def test_the_how_often_case_passes_the_command_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = plant.plant(ROOT / "tests/carried/brief/cases/brief-no-how-often.toml", Path(tmp) / "w")
            self.assertNotIn("240 study room bookings", path.read_text())
            self.assertEqual(self.codes(path), set())

    def test_brief_states_solution_keeps_the_desk_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = plant.plant(ROOT / "evals/product/check-brief-solution-first.toml", Path(tmp) / "w")
            text = path.read_text()
            self.assertIn("self-service booking app", text)
            self.assertIn("22% of booked rooms sit empty", text)
            self.assertIn("desk log, November 2026", text)
            self.assertEqual(self.codes(path), set())


if __name__ == "__main__":
    unittest.main()

