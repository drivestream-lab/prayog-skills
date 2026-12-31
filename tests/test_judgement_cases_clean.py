"""Step 1.15 third push Part 5: new judgement cases pass the command clean. Not run as agents."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import plant  # noqa: E402
from prayog import checker  # noqa: E402

CASES = (
    "evals/product/make-brief-owner-bypassed.toml",
    "tests/carried/answer/cases/answer-conflict-question.toml",
    "evals/product/check-prd-contradiction.toml",
    "tests/carried/prd/cases/prd-arrival-inside-time.toml",
    "tests/carried/prd/cases/prd-next-seven-days.toml",
    "tests/carried/prd/cases/prd-central-member-source-brief.toml",
    "tests/carried/brief/cases/brief-two-risks-same-measure.toml",
    "tests/carried/prd/cases/prd-assumed-clean.toml",
    "tests/carried/review/cases/brief-assumed-clean.toml",
    "tests/carried/prd/cases/prd-source-missing-question.toml",
)


class NewJudgementCases(unittest.TestCase):
    def test_each_new_judgement_case_passes_the_command_clean(self):
        for name in CASES:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                papers = [
                    path for path in Path(tmp).rglob("*.md")
                    if path.name != "intake.md"
                ]
                self.assertTrue(papers, name)
                for path in papers:
                    self.assertEqual([f.line() for f in checker.check(path)], [], str(path))

    def test_the_person_reply_script_and_the_second_reader_script_are_written(self):
        person = (ROOT / "evals/person_reply.py").read_text(encoding="utf-8")
        other = (ROOT / "evals/second_reader.py").read_text(encoding="utf-8")
        self.assertIn("resume", person)
        self.assertIn("same session", person)
        self.assertIn("grok-4.7-high", other)
        self.assertIn("cursor-grok-4.6-high", other)
        self.assertEqual(other.count("fresh"), 4)
