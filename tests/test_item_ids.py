"""JJ-01 to JJ-06: the id convention, question lookup by section, and the generated register."""
import io
import json
import os
import re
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
from tests.generate_docs import formats_text  # noqa: E402

GROWING = re.compile(r"^[A-Z]{3}-\\d\{2,\}$")
FIXED = re.compile(r"^[A-Z]{3}-\d{2}$")
OLD_ITEM = re.compile(r"(?<![A-Z])[EALKQRBCF]-\d+")
PROGRAMME = '''
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
'''
STDIN = {
    "skill": "write-requirements",
    "model": "test",
    "outcome": "needs-input",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "answered_from_context": 0,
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


def prefix_of(pattern: str) -> str:
    return pattern.split("-", 1)[0]


class FormatIds(unittest.TestCase):
    def test_every_item_id_fits_the_shape_and_one_prefix_means_one_kind(self):
        seen = {}
        for name in formats.names():
            fmt = formats.load(name)
            for section in fmt.get("section") or []:
                pattern = section.get("item_id")
                if not pattern:
                    continue
                with self.subTest(paper=name, section=section["key"]):
                    compiled = re.compile(pattern)
                    prefix = prefix_of(pattern)
                    if GROWING.fullmatch(pattern):
                        self.assertTrue(compiled.fullmatch(f"{prefix}-01"), pattern)
                        self.assertTrue(compiled.fullmatch(f"{prefix}-100"), pattern)
                        self.assertIsNone(compiled.fullmatch(f"{prefix}-1"), pattern)
                    elif FIXED.fullmatch(pattern):
                        self.assertEqual(pattern, f"{prefix}-01", pattern)
                        self.assertTrue(compiled.fullmatch(f"{prefix}-01"), pattern)
                        self.assertIsNone(compiled.fullmatch(f"{prefix}-02"), pattern)
                        self.assertIsNone(compiled.fullmatch(f"{prefix}-1"), pattern)
                        self.assertIsNone(compiled.fullmatch(f"{prefix}-100"), pattern)
                    else:
                        self.fail(f"{pattern} is neither a growing number nor one fixed id")
                    kind = section["key"]
                    if prefix in seen:
                        self.assertEqual(seen[prefix], kind, prefix)
                    else:
                        seen[prefix] = kind
        self.assertEqual(
            set(seen),
            {"EXP", "APP", "LIM", "RSK", "OPQ", "BHV", "REQ", "RUL", "FND", "FCT", "CHC", "OUT"},
        )

    def test_the_prd_rule_source_accepts_a_question_id_that_may_grow(self):
        fmt = formats.load("prd")
        source = next(a for a in fmt["attribute"] if a["id"] == "PRD-M24")
        compiled = re.compile(source["pattern"])
        self.assertTrue(compiled.fullmatch("OPQ-01"))
        self.assertTrue(compiled.fullmatch("OPQ-100"))
        self.assertIsNone(compiled.fullmatch("Q-01"))
        self.assertIsNone(compiled.fullmatch("OPQ-1"))

    def test_the_generated_register_lists_every_prefix(self):
        text = formats_text()
        held = (ROOT / "docs" / "formats.md").read_text(encoding="utf-8")
        self.assertEqual(held, text)
        for prefix in ("EXP", "APP", "LIM", "RSK", "OPQ", "BHV", "REQ", "RUL", "FND", "FCT", "CHC", "OUT"):
            self.assertIn(prefix, text)
        self.assertIn("REQ-01", text)
        self.assertNotRegex(text, r"\bR-01\b")
        self.assertNotRegex(text, r"\bB-01\b")
        self.assertNotRegex(text, r"\bQ-01\b")


class QuestionLookup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "context").mkdir()
        (self.root / "context" / "programme.md").write_text(
            (ROOT / "evals/prd/base/context/programme.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.item = self.root / "items" / "INIT-LIB-001"
        self.item.mkdir(parents=True)
        brief = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        (self.item / "brief.md").write_text(brief, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write_draft(self, qid: str, answer: str = "") -> Path:
        path = self.item / "prd.md"
        extra = f"- **Answer:** {answer}\n" if answer else ""
        path.write_text(
            '+++\npaper = "prd"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            'brief = "brief.md"\nauthor = "Product manager"\n+++\n\n'
            f"## Open questions\n\n### {qid} Limit?\n- **Owner:** Head\n"
            "- **Options:** (a) Two. (b) Three.\n- **Recommendation:** (a).\n"
            + extra,
            encoding="utf-8",
        )
        return path

    def run_next(self):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["next", "INIT-LIB-001", "--json"])
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def test_next_waits_on_an_unanswered_opq_and_goes_on_once_it_is_answered(self):
        self.write_draft("OPQ-01")
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertTrue(data["waiting_for_answers"], data)
        self.assertEqual(data["questions"][0]["id"], "OPQ-01")
        self.write_draft("OPQ-01", "(a). Answered by Head on 2026-12-26.")
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertFalse(data["waiting_for_answers"], data)

    def test_record_counts_an_opq_question(self):
        path = self.write_draft("OPQ-01")
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                sent = dict(STDIN)
                sent["journey"] = {
                    "member": {
                        "first": "design",
                        "first alone": "nothing",
                        "when something changes": "design",
                        "when something changes alone": "nothing",
                        "when it is late": "design",
                        "when it is late alone": "nothing",
                        "when it is not known": "design",
                        "when it is not known alone": "nothing",
                        "when it ends": "design",
                        "when it ends alone": "nothing",
                        "when a limit is broken after launch": "design",
                        "when a limit is broken after launch alone": "nothing",
                    }
                }
                sys.stdin = io.StringIO(json.dumps(sent))
                try:
                    code = main(["record", str(path), "--json"])
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0, err.getvalue())
        runs = list((self.root / "runs").rglob("*.json"))
        self.assertEqual(len(runs), 1)
        data = json.loads(runs[0].read_text(encoding="utf-8"))
        self.assertEqual(data["questions"], 1)

    def test_the_command_and_the_chain_do_not_look_for_a_question_prefix(self):
        for path in (
            ROOT / "prayog" / "next.py",
            ROOT / "prayog" / "record.py",
            ROOT / "evals" / "run.py",
        ):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertNotIn('startswith("Q-")', text)
                self.assertNotIn("Q-\\d", text)
                self.assertNotIn("Q-\\d+", text)


class SampleAndCases(unittest.TestCase):
    def test_the_clean_papers_use_the_new_ids_and_pass_check(self):
        papers = [
            ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md",
            ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/prd/base/context/programme.md",
            ROOT / "evals/review/base/items/INIT-LIB-001/prd.md",
            ROOT / "evals/review/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/review/base/context/programme.md",
            ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/context/base/context/programme.md",
        ]
        for path in papers:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertIsNone(OLD_ITEM.search(text), text)
                self.assertEqual([f.line() for f in checker.check(path)], [])
        prd = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
        self.assertIn("### REQ-01 ", prd)
        self.assertIn("### RUL-01 ", prd)
        self.assertIn("### OPQ-01 ", prd)
        self.assertIn("EXP-01", prd)
        brief = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        self.assertIn("### EXP-01 ", brief)
        self.assertIn("### APP-01 ", brief)
        context = (ROOT / "evals/prd/base/context/programme.md").read_text(encoding="utf-8")
        self.assertIn("### FCT-01 ", context)
        self.assertIn("### CHC-01 ", context)

    def test_a_bad_id_case_still_plants_a_bad_id(self):
        rules = plant.load(ROOT / "evals/prd/cases/prd-rules-bad-id.toml")
        planted_rule = rules["edit"][0]["new"]
        self.assertTrue(planted_rule.startswith("### REQ-"), planted_rule)
        question = (ROOT / "evals/brief/cases/brief-question-bad-id.toml").read_text(encoding="utf-8")
        self.assertIn("### OPQ-1 ", question)
        self.assertNotIn("### OPQ-01 ", question)

    def test_each_planted_case_still_gives_exactly_its_own_finding(self):
        for path in sorted((ROOT / "evals").glob("**/cases/*.toml")):
            if "held" in path.parts or "shape" in path.parts or "answer" in path.parts or "visit" in path.parts:
                continue
            case = plant.load(path)
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(path, Path(tmp) / "w")
                codes = [f.code for f in checker.check(target)]
                attr = case.get("attribute")
                if not attr or attr == "none" or "-J" in attr:
                    self.assertEqual(codes, [], case["id"])
                else:
                    self.assertTrue(codes, case["id"])
                    self.assertEqual(set(codes), {attr}, (case["id"], codes))

    def test_the_paper_reader_example_uses_a_requirement_id(self):
        text = (ROOT / "prayog" / "paper.py").read_text(encoding="utf-8")
        self.assertIn("### REQ-01 ", text)
        self.assertNotIn("### R-01 ", text)


if __name__ == "__main__":
    unittest.main()
