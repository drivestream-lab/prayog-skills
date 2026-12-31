"""CC-01 to CC-04 and DD-01 to DD-05: Otherwise, the new judgements, and size as a signal."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402

NEW_JUDGEMENTS = (
    "PRD-J09", "PRD-J10", "PRD-J11", "PRD-J12", "PRD-J13", "PRD-J14", "PRD-J15",
)
NEW_CASES = (
    "prd-not-enough",
    "prd-limit-dropped",
    "prd-measure-no-record",
    "prd-otherwise-silent",
    "prd-silent-decision",
    "prd-contradicts",
    "prd-missing-step",
)


def run_cmd(argv: list[str]) -> tuple[int, str, str]:
    from io import StringIO
    from contextlib import redirect_stderr, redirect_stdout

    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class PlantedCases(unittest.TestCase):
    def test_otherwise_is_a_command_finding(self):
        case = ROOT / "evals/prd/cases/prd-no-otherwise.toml"
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, {"PRD-M21"})

    def test_each_new_judgement_case_passes_the_command_clean(self):
        for name in NEW_CASES:
            mapped = {
                "prd-not-enough": "evals/product/check-prd-does-not-add-up.toml",
                "prd-limit-dropped": "evals/product/check-prd-dropped.toml",
            }
            case = ROOT / mapped.get(name, f"tests/carried/prd/cases/{name}.toml")
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(case, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [])


class FormatRules(unittest.TestCase):
    def test_the_prd_format_requires_otherwise_and_the_new_judgements(self):
        fmt = formats.load("prd")
        ids = [a["id"] for a in fmt["attribute"]]
        self.assertIn("PRD-M21", ids)
        for code in NEW_JUDGEMENTS:
            self.assertIn(code, ids)
        req = next(s for s in fmt["section"] if s["key"] == "requirements")
        self.assertIn("Otherwise", req["fields"])
        m21 = next(a for a in fmt["attribute"] if a["id"] == "PRD-M21")
        self.assertEqual(m21["kind"], "mechanical")
        self.assertEqual(m21["rule"], "item-field")
        self.assertEqual(m21["fields"], ["Otherwise"])

    def test_prd_m11_is_gone_and_is_not_reused(self):
        fmt = formats.load("prd")
        ids = [a["id"] for a in fmt["attribute"]]
        self.assertNotIn("PRD-M11", ids)
        self.assertFalse((ROOT / "evals/prd/cases/prd-too-long.toml").exists())
        self.assertNotIn("max_words", fmt)
        self.assertFalse(any(a.get("rule") == "max-words" for a in fmt["attribute"]))

    def test_a_long_prd_is_not_refused_for_length(self):
        base = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "prd.md"
            text = base.read_text(encoding="utf-8")
            path.write_text(text.replace("## Outcome\n", "## Outcome\n\n" + " ".join(["filler"] * 4100) + "\n", 1))
            brief = Path(tmp) / "brief.md"
            brief.write_text((ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"))
            (Path(tmp) / "prayog.toml").write_text((ROOT / "examples" / "prayog.toml").read_text(encoding="utf-8"), encoding="utf-8")
            shutil.copytree(ROOT / "evals/prd/base/context", Path(tmp) / "context")
            codes = {f.code for f in checker.check(path)}
            self.assertNotIn("PRD-M11", codes)
            self.assertEqual(codes, set())


class WordCount(unittest.TestCase):
    def test_check_prints_the_word_count_of_every_paper(self):
        papers = [
            ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md",
            ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/review/base/items/INIT-LIB-001/prd-review.md",
            ROOT / "evals/context/base/context/programme.md",
        ]
        for path in papers:
            with self.subTest(paper=path.name):
                code, out, _ = run_cmd(["check", str(path)])
                self.assertEqual(code, 0, out)
                self.assertRegex(out, r"(?m)^\d+ words; \d+ questions, \d+ words$")

    def test_check_json_gives_words(self):
        path = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
        code, out, _ = run_cmd(["check", str(path), "--json"])
        self.assertEqual(code, 0, out)
        data = json.loads(out)
        self.assertIn("words", data)
        self.assertNotIn("max_words", data)
        self.assertIsInstance(data["words"], int)
        self.assertGreater(data["words"], 0)


class SkillGuidance(unittest.TestCase):
    def test_write_requirements_walks_the_journey_and_asks_once(self):
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("walk", text)
        self.assertIn("journey", text)
        self.assertIn("clear, partial or missing", text)
        self.assertIn("costliest", text)
        self.assertIn("never fill a gap quietly", text)
        self.assertIn("otherwise", text)

    def test_review_paper_reads_as_the_next_person_first(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("as the person who must work from it", text)
        self.assertIn("guess", text)
        self.assertIn("a gap or a fault on the checklist", text)
        self.assertLess(text.index("guess"), text.index(".prayog/bin/prayog checklist"))


if __name__ == "__main__":
    unittest.main()
