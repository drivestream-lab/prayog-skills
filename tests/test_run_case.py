"""The case runner scores a run that never happened as not-run, and probes the agent's shell."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "evals" / "run_case.py"
DRIVE = ROOT / "evals" / "run_set.py"
CHAIN = ROOT / "evals" / "chain.py"
CASE = ROOT / "evals/prd/cases/prd-clean.toml"
SHAPE = ROOT / "evals/shape/cases/shape-clean.toml"
BILLING = "Additional usage is off for your team"

STANDIN = r'''#!/bin/sh
prompt=""
while [ $# -gt 0 ]; do
  case "$1" in
    --model) shift 2 ;;
    -p|--trust|--force) shift ;;
    *) prompt="$1"; shift ;;
  esac
done
if printf '%s' "$prompt" | grep -q "command -v prayog"; then
  printf '%s\n' "${PROBE_PRAYOG-}"
  exit 0
fi
'''


def write_exec(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


class T3Batch(unittest.TestCase):
    def run_batch(self, agent_tail: str, case: Path = CASE, skill: str = "review-paper"):
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        write_exec(bindir / "cursor-agent", STANDIN + agent_tail)
        out = tmp / "run"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        proc = subprocess.run(
            [sys.executable, str(BATCH), str(case), skill, "stand-in", str(out)],
            cwd=ROOT, capture_output=True, text=True, env=env,
        )
        return proc, out

    def test_a_billing_stop_is_not_run_and_stops_the_batch(self):
        proc, out = self.run_batch(
            "echo 'Additional usage is off for your team'\nexit 1\n"
        )
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(row["score"], "not-run")
        self.assertIn(BILLING, row.get("log", ""))
        self.assertTrue(row.get("stop_batch"))

    def test_assigning_in_the_log_does_not_stop_the_batch(self):
        proc, out = self.run_batch(
            "echo 'assigning a room to a member'\n"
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
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertNotEqual(row["score"], "not-run", row)
        self.assertFalse(row.get("stop_batch"))

    def test_a_cut_off_paper_is_not_run(self):
        proc, out = self.run_batch(
            "mkdir -p items/INIT-LIB-001\n"
            "printf '%s\\n' '+++' 'paper = \"brief\"' > items/INIT-LIB-001/brief.md\n",
            case=SHAPE, skill="shape-item",
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(row["score"], "not-run", row)

    def test_mounted_check_runs_when_the_out_dir_is_relative(self):
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        write_exec(
            bindir / "cursor-agent",
            STANDIN
            + "mkdir -p items/INIT-LIB-001\n"
            + "cat > items/INIT-LIB-001/prd-review.md <<'EOF'\n"
            + "+++\n"
            + "paper = \"review\"\n"
            + "format = 1\n"
            + "of = \"prd\"\n"
            + "round = 1\n"
            + "verdict = \"pass\"\n"
            + "reviewer = \"stand-in\"\n"
            + "+++\n"
            + "\n"
            + "## Findings\n"
            + "EOF\n"
            + "echo 'outcome: pass'\n",
        )
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        proc = subprocess.run(
            [sys.executable, str(BATCH), str(CASE), "review-paper", "stand-in", "run"],
            cwd=tmp, capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertIn("check", row)
        self.assertNotEqual(row["score"], "failed", row)

    def test_mounted_check_is_stored_after_the_run(self):
        proc, out = self.run_batch(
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
            "echo 'outcome: pass'\n"
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertIn("check", row)
        self.assertNotEqual(row["check"]["exit"], 0, row)
        self.assertTrue(row["check"]["findings"], row)
        self.assertTrue((out / ".prayog" / "mount.json").is_file())
        self.assertFalse((out / ".prayog" / "bin" / "prayog").exists())
        self.assertFalse((out / ".claude").exists())
        self.assertFalse((out / ".github").exists())
        self.assertNotIn("plain_prayog", row)
        self.assertIn(row.get("ended"), ("agent", "runner", "time limit"))

    def test_a_paper_without_a_run_file_is_not_cut_off(self):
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
            "sleep 40\n"
            "mkdir -p runs/2026-12\n"
            "echo '{}' > runs/2026-12/stand-in.json\n"
            "echo 'outcome: pass'\n"
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertNotEqual(row["score"], "not-run", row)
        self.assertEqual(row.get("ended"), "agent", row)
        self.assertTrue((out / "runs" / "2026-12" / "stand-in.json").is_file())

    def test_a_quiet_run_with_a_run_file_is_stopped_by_the_runner(self):
        proc, out = self.run_batch(
            "mkdir -p items/INIT-LIB-001 runs/2026-12\n"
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
            "echo '{}' > runs/2026-12/stand-in.json\n"
            "echo 'outcome: pass'\n"
            "sleep 60\n"
        )
        row = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(row.get("ended"), "runner", row)
        self.assertNotEqual(row["score"], "not-run", row)

    def test_the_runners_do_not_put_the_command_on_path(self):
        batch = BATCH.read_text(encoding="utf-8")
        chain = CHAIN.read_text(encoding="utf-8")
        self.assertNotRegex(batch, r'PATH.*=.*\.prayog')
        self.assertNotRegex(chain, r'PATH.*=.*\.prayog')
        self.assertNotIn("stand_in", batch)
        self.assertNotIn("plain_prayog", batch)
        drive = DRIVE.read_text(encoding="utf-8")
        self.assertIn("brief-no-target", drive)
        self.assertIn("prd-answered-question", drive)


class DriveAndProbe(unittest.TestCase):
    def run_drive(self, agent_tail: str, probe: str = "") -> tuple[subprocess.CompletedProcess, Path]:
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        write_exec(bindir / "cursor-agent", STANDIN + agent_tail)
        work = tmp / "work"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env["PROBE_PRAYOG"] = probe
        proc = subprocess.run(
            [sys.executable, str(DRIVE), str(work), "stand-in", "shape"],
            cwd=ROOT, capture_output=True, text=True, env=env,
        )
        return proc, work

    def test_the_probe_stops_the_batch_when_prayog_is_on_path(self):
        proc, work = self.run_drive("echo unused\n", probe="/tmp/old/prayog")
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("/tmp/old/prayog", proc.stdout + proc.stderr)
        held = json.loads((work / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(held["probe"], "/tmp/old/prayog")

    def test_drive_stops_on_usage_and_keeps_every_started_run(self):
        proc, work = self.run_drive(
            "echo 'Additional usage is off for your team'\nexit 1\n"
        )
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        held = json.loads((work / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(held.get("probe"), "")
        runs = held["runs"]
        self.assertGreaterEqual(len(runs), 1)
        started = [p for p in work.iterdir() if p.is_dir() and p.name != "_probe"]
        self.assertEqual(len(runs), len(started), (len(runs), [p.name for p in started]))
        self.assertTrue(all(row.get("score") == "not-run" for row in runs), runs)


if __name__ == "__main__":
    unittest.main()
