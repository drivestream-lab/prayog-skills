"""ask.py checks the body written in chat, then gives a slim picker; record writes the log."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASK = ROOT / "scripts" / "ask.py"
BODY = """## Q1 of 2 — How the save skips sign-in

How should the service accept a save with no account?

**When:** contract CTR-01 is a public save; the middleware signs every path.

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | Add the prefix to the public list | one app | the prefix is public |
| **B** | A second app | middleware untouched | two deploys |

**Example to paste:** The save prefix is on the public list.

**Recommendation:** A
**Why:** one app keeps a single deploy and the rest stays signed

Reply **A**, **B**, or your own words. I'll wait.
"""
META = """
<!-- meta
raiser: tech-lead
blocks: true
round: 1
applies-to: 1
answer: {answer}
-->
"""


def run(*args: str, text: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ASK), *args], input=text, capture_output=True, text=True)


class AskTest(unittest.TestCase):
    def test_check_passes_a_full_body_and_prints_a_slim_picker(self) -> None:
        r = run("check", text=BODY)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("never sees tool output", r.stdout)
        picker = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual(picker["title"], "Q1 of 2 — How the save skips sign-in")
        self.assertIn("Recommended: A", picker["prompt"])
        self.assertEqual(picker["options"][0]["label"], "A — Add the prefix to the public list (recommended)")
        self.assertNotIn("pros", json.dumps(picker).lower())

    def test_help_prints_usage(self) -> None:
        r = run("record", "--help", text="")
        self.assertEqual(r.returncode, 2)
        self.assertIn("ask.py check", r.stdout)

    def test_check_refuses_a_short_body(self) -> None:
        short = BODY.replace("| **A** | Add the prefix to the public list | one app | the prefix is public |",
                             "| **A** | Add the prefix to the public list |  |  |")
        r = run("check", text=short.replace("**Why:** one app keeps a single deploy and the rest stays signed", ""))
        self.assertEqual(r.returncode, 1)
        for code in ("thin-option", "missing: why"):
            self.assertIn(code, r.stdout)
        self.assertIn("unnamed-id", run("check", text=BODY.replace("contract CTR-01", "CTR-01")).stdout)
        self.assertIn("bad-numbering", run("check", text=BODY.replace("## Q1 of 2 — How", "## Q1 How")).stdout)

    def test_record_writes_a_lint_clean_log_and_numbers_on(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            second = BODY.replace("## Q1 of 2 — How the save skips sign-in", "## Q2 of 2 — Second")
            self.assertIn("bad-numbering", run("check", str(log), text=BODY).stdout)
            r = run("record", str(log), text=second + META.format(answer="B"))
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
            run("record", str(log), text=BODY + META.format(answer="A"))
            log.write_text(log.read_text(encoding="utf-8").replace("## Q1 of 2 — How the save skips sign-in", "## Q1"),
                           encoding="utf-8")
            self.assertTrue(any(e.startswith("bad-numbering") for e in questions_lint.lint(log)))


if __name__ == "__main__":
    unittest.main()
