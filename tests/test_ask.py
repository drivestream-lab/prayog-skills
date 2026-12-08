"""ask.py record checks an answered question's body and writes the log."""

from __future__ import annotations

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
**Decision:** scope — the product manager's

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
    def test_record_refuses_a_short_body(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            short = BODY.replace("| **A** | Add the prefix to the public list | one app | the prefix is public |",
                                 "| **A** | Add the prefix to the public list |  |  |")
            r = run("record", str(log), text=short.replace(
                "**Why:** one app keeps a single deploy and the rest stays signed", "") + META.format(answer="A"))
            self.assertEqual(r.returncode, 1)
            for code in ("thin-option", "missing: why"):
                self.assertIn(code, r.stdout)
            self.assertIn("unnamed-id", run("record", str(log), text=BODY.replace("contract CTR-01", "CTR-01")
                                            + META.format(answer="A")).stdout)
            both = run("record", str(log), text=BODY.replace("contract CTR-01", "CTR-01 and REQ-02")
                       + META.format(answer="A")).stdout
            self.assertIn("unnamed-id: CTR-01, REQ-02", both)
            self.assertIn("'contract CTR-01', 'requirement REQ-02'", both)
            self.assertIn("missing: answer", run("record", str(log), text=BODY).stdout)
            self.assertFalse(log.exists())

    def test_a_pause_records_open_and_the_next_run_fills_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            unanswered = META.replace("answer: {answer}\n", "")
            r = run("record", str(log), "--open", text=BODY + unanswered)
            self.assertIn("PASS  recorded open Q1", r.stdout)
            self.assertIn("- answer: \n", log.read_text(encoding="utf-8"))
            self.assertIn("bad-field", run("record", str(log), "--open", text=BODY + META.format(answer="A")).stdout)
            r = run("record", str(log), text=BODY + META.format(answer="A — one app"))
            self.assertIn("PASS  answered open Q1", r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertEqual(text.count("## Q"), 1)
            self.assertIn("- answer: A — one app", text)

    def test_help_prints_usage(self) -> None:
        r = run("record", "--help", text="")
        self.assertEqual(r.returncode, 2)
        self.assertIn("ask.py record LOG", r.stdout)

    def test_record_writes_a_lint_clean_log_and_numbers_on(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            second = BODY.replace("## Q1 of 2 — How the save skips sign-in", "## Q2 of 2 — Second")
            self.assertIn("bad-numbering", run("record", str(log), text=BODY + META.format(answer="A")).stdout)
            r = run("record", str(log), text=second + META.format(answer="B"))
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertIn("## Q2 of 2 — Second", text)
            self.assertIn("  - A: Add the prefix to the public list. Pros: one app. Cons: the prefix is public.", text)

    def test_kind_must_be_one_the_lane_asks(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            log.write_text("---\nlane: pm\n---\n\n# Questions\n\n", encoding="utf-8")
            bad = BODY.replace("**Decision:** scope", "**Decision:** interface")
            self.assertIn("bad-kind", run("record", str(log), text=bad + META.format(answer="A")).stdout)
            self.assertIn("bad-kind", run("record", str(log), text=BODY.replace("**Decision:** scope", "**Decision:** nonsense")
                                          + META.format(answer="A")).stdout)
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            self.assertIn("- kind: scope", log.read_text(encoding="utf-8"))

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
