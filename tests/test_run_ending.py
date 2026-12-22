"""PM-lane validators print the run ending; the forge baton is checked in the manifest."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"


def run(command: str, *args: str) -> str:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), command, *args],
                          capture_output=True, text=True).stdout


class RunEndingTest(unittest.TestCase):
    def test_live_prd_ends_with_the_pull_request_chain(self) -> None:
        out = run("lint", "prd", str(FIX / "promote" / "good-follow" / "docs" / "prd" / "INIT-FX-010.md"))
        self.assertIn("PASS", out)
        self.assertIn("Next: /commit-workspace → /open-pr → intent-decider approves the prd pull request", out)

    def test_readiness_ends_with_the_next_skill(self) -> None:
        report = next((FIX / "readiness").glob("good-*/docs/readiness/INIT-FX-030/report.md"))
        out = run("lint", "readiness", str(report))
        self.assertIn("PASS", out)
        self.assertRegex(out, r"\nNext: ")

    def test_no_ending_on_failure(self) -> None:
        out = run("lint", "readiness", str(FIX / "readiness" / "bad-borrowed" / "docs" / "readiness" / "INIT-FX-030" / "report.md"))
        self.assertIn("FAIL", out)
        self.assertNotIn("Next:", out)


if __name__ == "__main__":
    unittest.main()
