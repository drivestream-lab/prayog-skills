"""The case runner scores a cut-off run as not-run and a missing paper as missed."""
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "evals" / "run.py"
CASE = ROOT / "evals/product/check-prd-sound.toml"
SHAPE = ROOT / "evals/product/make-brief-sound.toml"


def write_exec(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


class T3Batch(unittest.TestCase):
    def run_batch(self, agent_tail: str, case: Path = CASE):
        tmp = Path(tempfile.mkdtemp())
        agent = tmp / "agent"
        write_exec(agent, "#!/bin/sh\n" + agent_tail)
        out = tmp / "run"
        proc = subprocess.run(
            [sys.executable, str(RUNNER), str(case), str(agent), str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        return proc, out

    def test_a_cut_off_paper_is_not_run(self):
        proc, out = self.run_batch(
            "printf '%s\\n' '+++' 'paper = \"brief\"' > brief.md\n",
            case=SHAPE,
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(row["score"], "not-run", row)

    def test_mounted_check_is_stored_after_the_run(self):
        proc, out = self.run_batch(
            "mkdir -p items/INIT-LIB-001\n"
            "cat > items/INIT-LIB-001/prd-review.md <<'EOF'\n"
            "+++\n"
            "paper = \"review\"\n"
            "format = 1\n"
            "of = \"prd\"\n"
            "round = 1\n"
            "verdict = \"pass\"\n"
            "reviewer = \"stand-in\"\n"
            "+++\n"
            "\n"
            "## Findings\n"
            "EOF\n"
            "echo 'outcome: pass'\n"
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertIn("check", row)
        self.assertTrue((out / ".prayog" / "mount.json").is_file())

    def test_the_runner_does_not_name_a_coding_tool(self):
        text = RUNNER.read_text(encoding="utf-8")
        self.assertNotIn("cursor-agent", text)
        self.assertNotIn("grok", text)


if __name__ == "__main__":
    unittest.main()
