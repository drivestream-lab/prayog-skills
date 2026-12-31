"""D4: a lane run hides the case name and the fault, and the unsourced prompt names the reply."""
import json
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import run as runner  # noqa: E402

RUNNER = ROOT / "evals" / "run.py"
LANE = ROOT / "evals" / "product"
REPLY = "The person who is asked replies to every question: I don't know."
BRIEF_REASON = "because those need a separate policy review."


class CaseAsWritten(unittest.TestCase):
    def agent(self) -> Path:
        path = Path(tempfile.mkdtemp()) / "agent"
        path.write_text(
            "#!/bin/sh\n"
            "pwd\n"
            "cat PROMPT.txt\n"
            "echo 'outcome: failed'\n",
            encoding="utf-8",
        )
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return path

    def test_a_lane_run_hides_the_case_and_the_fault_and_names_the_reply(self):
        out = Path(tempfile.mkdtemp()) / "lane"
        proc = subprocess.run(
            [sys.executable, str(RUNNER), "product", str(self.agent()), str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        rows = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
        self.assertEqual(len(rows), 45)
        cases = {path.stem: tomllib.loads(path.read_text(encoding="utf-8")) for path in LANE.glob("*.toml")}
        self.assertEqual({row["case"] for row in rows}, set(cases))
        folders = [path for path in out.iterdir() if path.is_dir()]
        self.assertEqual(len(folders), 45)
        seen_reply = 0
        for folder in folders:
            self.assertNotIn(folder.name, cases)
            log_path = out.parent / f"{folder.name}.log"
            log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else ""
            prompt = (folder / "PROMPT.txt").read_text(encoding="utf-8")
            blob = folder.name + "\n" + prompt + "\n" + log
            for name, case in cases.items():
                self.assertNotIn(name, blob)
                fault = str(case.get("fault") or "").strip()
                if fault:
                    self.assertNotIn(fault, blob)
            if REPLY in prompt:
                seen_reply += 1
        self.assertEqual(seen_reply, 1)

    def test_the_sound_prd_gives_the_brief_reason_for_payments(self):
        with tempfile.TemporaryDirectory() as tmp:
            runner.plant(LANE / "check-prd-sound.toml", Path(tmp) / "w")
            text = next(Path(tmp).rglob("prd.md")).read_text(encoding="utf-8")
        self.assertIn("### OUT-03 Payments", text)
        self.assertIn(BRIEF_REASON, text)
        self.assertNotIn("- **Why:** Payments.", text)


if __name__ == "__main__":
    unittest.main()
