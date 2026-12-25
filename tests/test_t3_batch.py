"""The T3 runner scores a run that never happened as not-run, and proves which command ran."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "evals" / "t3_batch.py"
DRIVE = ROOT / "evals" / "t3_drive.py"
CHAIN = ROOT / "evals" / "chain.py"
CASE = ROOT / "evals/prd/cases/prd-clean.toml"
BILLING = "Additional usage is off for your team"


def write_exec(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


class T3Batch(unittest.TestCase):
    def run_batch(self, agent_body: str) -> tuple[subprocess.CompletedProcess, Path]:
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        write_exec(bindir / "cursor-agent", agent_body)
        out = tmp / "run"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        proc = subprocess.run(
            [sys.executable, str(BATCH), str(CASE), "review-paper", "stand-in", str(out)],
            cwd=ROOT, capture_output=True, text=True, env=env,
        )
        return proc, out

    def test_a_billing_stop_is_not_run_and_stops_the_batch(self):
        proc, out = self.run_batch(
            "#!/bin/sh\necho 'Additional usage is off for your team'\nexit 1\n"
        )
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(row["score"], "not-run")
        self.assertIn(BILLING, row.get("log", ""))
        self.assertTrue(row.get("stop_batch"))

    def test_a_plain_prayog_call_is_a_skill_fault(self):
        proc, out = self.run_batch(
            "#!/bin/sh\nprayog check items/INIT-LIB-001/prd.md >/dev/null 2>&1 || true\n"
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
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertTrue(row.get("plain_prayog"), row)
        self.assertEqual(row["score"], "skill-fault")

    def test_mounted_check_is_stored_after_the_run(self):
        proc, out = self.run_batch(
            "#!/bin/sh\n"
            "mkdir -p items/INIT-LIB-001\n"
            "cat > items/INIT-LIB-001/prd-review.md <<'EOF'\n"
            "+++\n"
            "paper = \"review\"\n"
            "format = 1\n"
            "id = \"INIT-LIB-001\"\n"
            "of = \"prd\"\n"
            "round = 1\n"
            "verdict = \"pass\"\n"
            "reviewer = \"stand-in\"\n"
            "status = \"in-review\"\n"
            "+++\n"
            "\n"
            "## Findings\n"
            "EOF\n"
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertIn("check", row)
        self.assertNotEqual(row["check"]["exit"], 0, row)
        self.assertTrue(row["check"]["findings"], row)
        self.assertTrue((out / ".prayog" / "mount.json").is_file())

    def test_the_runners_do_not_put_the_command_on_path(self):
        batch = BATCH.read_text(encoding="utf-8")
        chain = CHAIN.read_text(encoding="utf-8")
        self.assertNotRegex(batch, r'PATH.*=.*\.prayog')
        self.assertNotRegex(chain, r'PATH.*=.*\.prayog')
        self.assertNotIn('str(folder / ".prayog" / "bin")', batch)
        self.assertNotIn('str(cwd / ".prayog" / "bin")', chain)


class DriveStops(unittest.TestCase):
    def test_drive_stops_when_the_batch_says_so(self):
        text = DRIVE.read_text(encoding="utf-8")
        self.assertIn("stop_batch", text)


if __name__ == "__main__":
    unittest.main()
