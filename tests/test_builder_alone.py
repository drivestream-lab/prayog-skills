"""Q5: the reviewer reads as the builder does."""
import io
import json
import os
import shutil
import sys
import tempfile
import time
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

JOURNEY = {
    "member": {
        "first": "REQ-01",
        "when something changes": "REQ-02",
        "when it is late": "REQ-03",
        "when it is not known": "RUL-04",
        "when it ends": "REQ-02",
        "when a limit is broken after launch": "REQ-05",
    },
    "staff": {
        "first": "REQ-04",
        "when something changes": "REQ-04",
        "when it is late": "RUL-10",
        "when it is not known": "design",
        "when it ends": "REQ-04",
        "when a limit is broken after launch": "REQ-06",
    },
}

STDIN_PRD = {
    "skill": "write-requirements",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 2,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

STDIN_REVIEW = {
    "skill": "review-paper",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}


def with_alone(table, value="nothing"):
    held = json.loads(json.dumps(table))
    for row in held.values():
        for moment in list(row):
            if str(moment).endswith(" alone"):
                continue
            row[f"{moment} alone"] = value
    return held


class BuilderAlone(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(
            ROOT / "evals/context/base/context/programme.md",
            self.root / "context" / "programme.md",
        )
        self.prd = item / "prd.md"
        self.review = item / "prd-review.md"
        text = self.prd.read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "draft"'
        )
        self.prd.write_text(text, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def record(self, path, given):
        time.sleep(1.1)
        return self.run_cmd(["record", str(path)], json.dumps(given))

    def test_record_refuses_a_writer_table_without_the_alone_cell(self):
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=JOURNEY))
        self.assertEqual(code, 2, err + out)
        self.assertIn("alone", (err + out).lower())

    def test_nothing_is_a_right_answer_for_the_writer(self):
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=with_alone(JOURNEY)))
        self.assertEqual(code, 0, err + out)

    def test_record_refuses_a_review_without_the_alone_cell(self):
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=with_alone(JOURNEY)))
        self.assertEqual(code, 0, err + out)
        self.prd.write_text(
            self.prd.read_text(encoding="utf-8").replace(
                'status = "draft"', 'status = "in-review"'
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=with_alone(JOURNEY)))
        self.assertEqual(code, 0, err + out)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\n'
            'round = 1\nverdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        code, out, err = self.record(self.review, STDIN_REVIEW)
        self.assertEqual(code, 2, err + out)
        self.assertIn("journey", (err + out).lower())

    def test_nothing_is_a_right_answer_for_the_reviewer(self):
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=with_alone(JOURNEY)))
        self.assertEqual(code, 0, err + out)
        self.prd.write_text(
            self.prd.read_text(encoding="utf-8").replace(
                'status = "draft"', 'status = "in-review"'
            ),
            encoding="utf-8",
        )
        code, out, err = self.record(self.prd, dict(STDIN_PRD, journey=with_alone(JOURNEY)))
        self.assertEqual(code, 0, err + out)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\n'
            'round = 1\nverdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        code, out, err = self.record(
            self.review, dict(STDIN_REVIEW, journey=with_alone(JOURNEY))
        )
        self.assertEqual(code, 0, err + out)

    def test_the_writer_and_the_reviewer_fill_the_alone_cell(self):
        writer = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        review = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        for text in (writer, review):
            self.assertIn("decide alone", text)
            self.assertIn("nothing", text)
        self.assertIn("must fix", review)
        self.assertIn("suggested rule", review)

    def test_an_open_question_without_reason_is_still_prd_m41(self):
        text = self.prd.read_text(encoding="utf-8").replace(
            "- **Reason:** Fines and penalties are out of scope, and the release rule already frees the room. Decide again with 8 weeks of data.\n",
            "",
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        self.assertIn("PRD-M41", {f.code for f in checker.check(self.prd)})

    def test_the_judgement_case_passes_the_command_clean(self):
        path = ROOT / "tests/carried/prd/cases/prd-builder-alone.toml"
        self.assertTrue(path.is_file())
        case = plant.load(path)
        self.assertEqual(case["id"], "prd-builder-alone")
        self.assertFalse((ROOT / "evals/prd/cases/prd-no-reason.toml").exists())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(path, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])
        table = formats.load("prd").get("journey") or {}
        self.assertTrue(table.get("alone"))
