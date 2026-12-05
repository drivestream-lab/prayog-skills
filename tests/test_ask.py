"""ask.py renders every question with the full body and a self-contained picker, and records it."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASK = ROOT / "scripts" / "ask.py"
Q = {"total": 2, "title": "How the save skips sign-in", "question": "How should the service accept a save with no account?",
     "scenario": "contract CTR-01 is a public save; the middleware signs every path.",
     "example": "The save prefix is on the public list.",
     "options": [{"id": "A", "text": "Add the prefix to the public list", "pros": "one app", "cons": "the prefix is public"},
                 {"id": "B", "text": "A second app", "pros": "middleware untouched", "cons": "two deploys"}],
     "recommendation": "A", "why": "one app keeps a single deploy and the rest stays signed",
     "raiser": "tech-lead", "blocks": True, "round": 1, "applies-to": "1"}


def run(*args: str, data: dict) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ASK), *args], input=json.dumps(data), capture_output=True, text=True)


class AskTest(unittest.TestCase):
    def test_show_renders_body_and_self_contained_picker(self) -> None:
        r = run("show", data=Q)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("## Q1 of 2 — How the save skips sign-in", r.stdout)
        self.assertIn("| **A** | Add the prefix to the public list | one app | the prefix is public |", r.stdout)
        self.assertIn("**Recommendation:** A", r.stdout)
        self.assertTrue(r.stdout.startswith("===== 1. WRITE THIS IN YOUR REPLY"))
        self.assertIn("never sees tool output", r.stdout)
        picker = json.loads(r.stdout.strip().splitlines()[-2])
        self.assertIn("Recommendation: A", picker["prompt"])
        self.assertIn("pros: one app; cons: the prefix is public", picker["options"][0]["label"])

    def test_show_refuses_an_incomplete_question(self) -> None:
        bad = dict(Q, options=[{"id": "A", "text": "x", "pros": "", "cons": "y"}], why="ok")
        r = run("show", data=bad)
        self.assertEqual(r.returncode, 1)
        for code in ("thin-option", "bare-recommendation"):
            self.assertIn(code, r.stdout)
        r = run("show", data=dict(Q, scenario="CTR-01 is a public save."))
        self.assertIn("unnamed-id", r.stdout)

    def test_record_writes_a_lint_clean_log_and_numbers_on(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), data=dict(Q, answer="A — one app")).returncode, 0)
            r = run("record", str(log), data=dict(Q, title="Second", answer="B"))
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertIn("## Q2 of 2 — Second", text)
            self.assertIn("  - A: Add the prefix to the public list. Pros: one app. Cons: the prefix is public.", text)

    def test_bare_heading_fails_the_lint(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts"))
        import questions_lint
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            run("record", str(log), data=dict(Q, answer="A"))
            log.write_text(log.read_text(encoding="utf-8").replace("## Q1 of 2 — How the save skips sign-in", "## Q1"),
                           encoding="utf-8")
            self.assertTrue(any(e.startswith("bad-numbering") for e in questions_lint.lint(log)))


if __name__ == "__main__":
    unittest.main()
