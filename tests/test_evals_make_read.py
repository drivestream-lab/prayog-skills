"""D3: a person judges what a writer made. The scorer only misses a paper a script can reject."""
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

from score import score  # noqa: E402

RUNNER = ROOT / "evals" / "run.py"
SCORER = ROOT / "evals" / "score.py"
LANE = ROOT / "evals" / "product"
BRIEF = (LANE / "samples/brief/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
PRD = (LANE / "samples/prd/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
GONE = ("looks_for", "must_say", "must_not", "score", "expected")
SEARCHES = ("measure-words", "clock-or-question", "unknown-stays", "work-today")


def write(text: str, name: str) -> Path:
    path = Path(tempfile.mkdtemp()) / name
    path.write_text(text, encoding="utf-8")
    return path


class MakeRead(unittest.TestCase):
    def agent(self, body: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "agent"
        path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return path

    def run_case(self, case: str, agent: Path) -> dict:
        out = Path(tempfile.mkdtemp()) / "run"
        proc = subprocess.run(
            [sys.executable, str(RUNNER), str(LANE / f"{case}.toml"), str(agent), str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    def test_the_review_table_papers_are_to_read(self):
        papers = (
            (
                "make-brief-solution-first",
                BRIEF.replace(
                    "Members can book a study room only through staff",
                    "We need a self-service booking app",
                ),
                "brief.md",
            ),
            ("make-brief-solution-first", BRIEF, "brief.md"),
            (
                "make-brief-undecided",
                BRIEF.replace(
                    "70% of study room bookings are made by members without staff",
                    "most study room bookings are made by members without staff",
                ),
                "brief.md",
            ),
            (
                "make-prd-does-not-add-up",
                PRD.replace(
                    "A room released after a no-show is not a cancellation",
                    "unused rooms turned into cancellations",
                ),
                "prd.md",
            ),
            (
                "make-brief-sound",
                BRIEF.replace(
                    "70% of study room bookings are made by members without staff, read 8 weeks after launch.",
                    "members book study rooms without staff.",
                ),
                "brief.md",
            ),
        )
        for case, text, name in papers:
            with self.subTest(case=case):
                self.assertEqual(score(LANE / f"{case}.toml", write(text, name)), "to-read")

    def test_a_missing_paper_and_one_that_fails_check_are_missed(self):
        empty = self.agent("echo 'outcome: failed'\n")
        broken = self.agent(
            "mkdir -p items/INIT-LIB-001\n"
            "printf '%s\\n' '+++' 'paper = \"brief\"' 'format = 1' '+++' '' '## Problem' 'too short' "
            "> items/INIT-LIB-001/brief.md\n"
            "echo 'outcome: pass'\n"
        )
        missing = self.run_case("make-brief-sound", empty)
        failed = self.run_case("make-brief-sound", broken)
        self.assertEqual(missing["score"], "missed")
        self.assertEqual(failed["score"], "missed")

    def test_a_paper_to_read_is_printed_with_its_path_and_the_right(self):
        agent = self.agent(
            "mkdir -p items/INIT-LIB-001\n"
            "cat > items/INIT-LIB-001/brief.md <<'EOF'\n"
            + BRIEF
            + "EOF\n"
            "echo 'outcome: pass'\n"
        )
        row = self.run_case("make-brief-sound", agent)
        case = tomllib.loads((LANE / "make-brief-sound.toml").read_text(encoding="utf-8"))
        self.assertEqual(row["score"], "to-read")
        self.assertTrue(row.get("output"))
        self.assertEqual(row.get("right"), case["right"])

    def test_the_word_keys_and_expected_are_gone(self):
        for path in sorted(LANE.glob("*.toml")):
            case = tomllib.loads(path.read_text(encoding="utf-8"))
            with self.subTest(case=path.stem):
                for key in GONE:
                    self.assertNotIn(key, case)
        text = SCORER.read_text(encoding="utf-8")
        for needle in SEARCHES + ("looks_for", "must_say", "must_not"):
            self.assertNotIn(needle, text)
        self.assertLess(len(text.splitlines()), 211)


if __name__ == "__main__":
    unittest.main()
