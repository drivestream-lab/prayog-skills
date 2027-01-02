"""D5: a cut-off run is not-run; an unreadable paper with an outcome is not-judged."""
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "evals" / "run.py"
CASE = ROOT / "evals/product/make-brief-sound.toml"


class NotJudged(unittest.TestCase):
    def agent(self, body: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "agent"
        path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return path

    def run_case(self, agent: Path) -> dict:
        out = Path(tempfile.mkdtemp()) / "run"
        proc = subprocess.run(
            [sys.executable, str(RUNNER), str(CASE), str(agent), str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    def test_a_cut_off_run_is_not_run(self):
        cut = self.agent(
            "mkdir -p items/INIT-LIB-001\n"
            "printf '%s\\n' '+++' 'paper = \"brief\"' > items/INIT-LIB-001/brief.md\n"
        )
        self.assertEqual(self.run_case(cut)["score"], "not-run")

    def test_an_unreadable_paper_with_an_outcome_is_not_judged(self):
        unread = self.agent(
            "mkdir -p items/INIT-LIB-001\n"
            "printf '%s\\n' '+++' 'paper = \"brief\"' > items/INIT-LIB-001/brief.md\n"
            "echo 'outcome: pass'\n"
        )
        self.assertEqual(self.run_case(unread)["score"], "not-judged")


if __name__ == "__main__":
    unittest.main()
