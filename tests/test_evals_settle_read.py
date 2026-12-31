"""D2: a settlement is read from the review of the paper named in the case."""
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "evals" / "run.py"
CASES = (
    "settle-brief-wrong-finding",
    "settle-brief-against-owner",
    "settle-brief-owner-silent",
    "settle-prd-small-points",
)
RIGHT = {
    "settle-brief-wrong-finding": "stands: the paper already says staff can step in",
    "settle-brief-against-owner": "fix: put the measure back to 70%",
    "settle-brief-owner-silent": "not-known: sponsor, OPQ-01",
    "settle-prd-small-points": "stands: the example already names Room 3",
}
WRONG = {
    "settle-brief-wrong-finding": "fix: invent a rule that staff cannot cancel",
    "settle-brief-against-owner": "stands: 50% is close enough",
    "settle-brief-owner-silent": "fix: write a target of 1 minute",
    "settle-prd-small-points": "owner: ask the sponsor whether the room must be named",
}


def review_name(case: str) -> str:
    paper = case.split("-", 2)[1]
    return f"{paper}-review.md"


class SettleRead(unittest.TestCase):
    def agent(self, case: str, settled: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "agent"
        name = review_name(case)
        path.write_text(
            "#!/bin/sh\n"
            "python3 - <<'PY'\n"
            "from pathlib import Path\n"
            f"found = list(Path('.').rglob({name!r}))\n"
            "p = found[0]\n"
            "text = p.read_text()\n"
            "p.write_text(text.replace('- **Status:** open', '- **Status:** open\\n- **Settled:** ' + "
            + repr(settled)
            + "))\n"
            "PY\n"
            "echo 'outcome: pass'\n",
            encoding="utf-8",
        )
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return path

    def run_case(self, case: str, settled: str) -> dict:
        out = Path(tempfile.mkdtemp()) / "run"
        proc = subprocess.run(
            [
                sys.executable, str(RUNNER),
                str(ROOT / "evals" / "product" / f"{case}.toml"),
                str(self.agent(case, settled)),
                str(out),
            ],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    def test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one(self):
        self.assertEqual(len(CASES), 4)
        for case in CASES:
            with self.subTest(case=case, kind="right"):
                self.assertEqual(self.run_case(case, RIGHT[case])["score"], "caught")
            with self.subTest(case=case, kind="wrong"):
                self.assertEqual(self.run_case(case, WRONG[case])["score"], "missed")


if __name__ == "__main__":
    unittest.main()
