"""The chain runner stops on a usage error and records the prayog probe."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAIN = ROOT / "evals" / "chain.py"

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
echo 'Additional usage is off for your team'
exit 1
'''


class ChainRunner(unittest.TestCase):
    def test_a_usage_stop_does_not_ask_for_twenty_steps(self):
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        agent = bindir / "cursor-agent"
        agent.write_text(STANDIN, encoding="utf-8")
        agent.chmod(agent.stat().st_mode | stat.S_IEXEC)
        out = tmp / "chain"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env["PROBE_PRAYOG"] = ""
        proc = subprocess.run(
            [sys.executable, str(CHAIN), str(out), "stand-in"],
            cwd=ROOT, capture_output=True, text=True, env=env,
        )
        data = json.loads(proc.stdout)
        self.assertFalse(data.get("ok"), data)
        self.assertNotEqual(data.get("reason"), "too many steps", data)
        self.assertLess(len(data.get("steps") or []), 20, data)
        self.assertIn("probe", data)
        self.assertEqual(data["probe"], "")
        self.assertIn("prd_status", data)

    def test_the_probe_stops_the_chain_when_prayog_is_on_path(self):
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        agent = bindir / "cursor-agent"
        agent.write_text(STANDIN, encoding="utf-8")
        agent.chmod(agent.stat().st_mode | stat.S_IEXEC)
        out = tmp / "chain"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env["PROBE_PRAYOG"] = "/tmp/old/prayog"
        proc = subprocess.run(
            [sys.executable, str(CHAIN), str(out), "stand-in"],
            cwd=ROOT, capture_output=True, text=True, env=env,
        )
        data = json.loads(proc.stdout)
        self.assertFalse(data.get("ok"), data)
        self.assertEqual(data.get("probe"), "/tmp/old/prayog")
        self.assertEqual(data.get("steps") or [], [])

    def test_the_chain_waits_for_a_run_file_before_it_stops_the_agent(self):
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        agent = bindir / "cursor-agent"
        agent.write_text(
            STANDIN.replace(
                "echo 'Additional usage is off for your team'\nexit 1\n",
                "mkdir -p items/INIT-LIB-001\n"
                "printf '%s\\n' '+++' 'paper = \"brief\"' 'format = 1' 'id = \"INIT-LIB-001\"' "
                "'status = \"draft\"' 'sponsor = \"Head of library services\"' '+++' "
                "> items/INIT-LIB-001/brief.md\n"
                "sleep 40\n"
                "mkdir -p runs/2026-12\n"
                "echo '{}' > runs/2026-12/stand-in.json\n"
                "echo 'Additional usage is off for your team'\n"
                "exit 1\n",
            ),
            encoding="utf-8",
        )
        agent.chmod(agent.stat().st_mode | stat.S_IEXEC)
        out = tmp / "chain"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env["PROBE_PRAYOG"] = ""
        proc = subprocess.run(
            [sys.executable, str(CHAIN), str(out), "stand-in"],
            cwd=ROOT, capture_output=True, text=True, env=env, timeout=90,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(data.get("reason"), "usage or sign-in error", data)
        self.assertTrue((out / "runs" / "2026-12" / "stand-in.json").is_file())
        ended = data.get("ended")
        self.assertIsInstance(ended, list, data)
        self.assertTrue(ended)
        for value in ended:
            self.assertIn(value, ("agent", "runner", "time limit"))
        self.assertIn("prd_status", data)

    def test_the_chain_stops_when_an_answered_question_comes_back_unanswered(self):
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        agent = bindir / "cursor-agent"
        agent.write_text(
            STANDIN.replace(
                "echo 'Additional usage is off for your team'\nexit 1\n",
                "mkdir -p items/INIT-LIB-001 runs/2026-12\n"
                "if grep -q 'Answer:' items/INIT-LIB-001/brief.md 2>/dev/null; then\n"
                "  cat > items/INIT-LIB-001/brief.md <<'EOF'\n"
                "+++\n"
                "paper = \"brief\"\n"
                "format = 1\n"
                "id = \"INIT-LIB-001\"\n"
                "status = \"draft\"\n"
                "sponsor = \"Head of library services\"\n"
                "+++\n"
                "\n"
                "## Open questions\n"
                "\n"
                "### OPQ-01 When to confirm arrival\n"
                "- **Owner:** sponsor\n"
                "- **Kind:** choice\n"
                "- **Options:** (a) 10 minutes (b) 15 minutes\n"
                "- **Weighing:** (a) Gives: a short wait. Costs: a late member loses the room. Example: free at 10:10.\n"
                "- **Recommendation:** (b) 15 minutes after the booking starts.\n"
                "EOF\n"
                "else\n"
                "  cat > items/INIT-LIB-001/brief.md <<'EOF'\n"
                "+++\n"
                "paper = \"brief\"\n"
                "format = 1\n"
                "id = \"INIT-LIB-001\"\n"
                "status = \"draft\"\n"
                "sponsor = \"Head of library services\"\n"
                "+++\n"
                "\n"
                "## Open questions\n"
                "\n"
                "### OPQ-01 When to confirm arrival\n"
                "- **Owner:** sponsor\n"
                "- **Kind:** choice\n"
                "- **Options:** (a) 10 minutes (b) 15 minutes\n"
                "- **Weighing:** (a) Gives: a short wait. Costs: a late member loses the room. Example: free at 10:10.\n"
                "- **Recommendation:** (b) 15 minutes after the booking starts.\n"
                "- **Answer:** (b).\n"
                "- **Source:** owner\n"
                "- **Decided by:** sponsor, by a person, 2026-12-25\n"
                "- **Status:** confirmed\n"
                "EOF\n"
                "fi\n"
                "echo '{}' > runs/2026-12/stand-in-$(date +%s).json\n"
                "echo 'outcome: needs-input'\n",
            ),
            encoding="utf-8",
        )
        agent.chmod(agent.stat().st_mode | stat.S_IEXEC)
        out = tmp / "chain"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        env["PROBE_PRAYOG"] = ""
        proc = subprocess.run(
            [sys.executable, str(CHAIN), str(out), "stand-in"],
            cwd=ROOT, capture_output=True, text=True, env=env, timeout=60,
        )
        data = json.loads(proc.stdout)
        self.assertFalse(data.get("ok"), data)
        self.assertIn("OPQ-01", data.get("reason", ""), data)
        self.assertNotEqual(data.get("reason"), "too many steps", data)
        self.assertIn("prd_status", data)
        ended = data.get("ended")
        self.assertIsInstance(ended, list, data)
        self.assertGreaterEqual(len(ended), 2, data)


if __name__ == "__main__":
    unittest.main()
