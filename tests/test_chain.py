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


if __name__ == "__main__":
    unittest.main()
