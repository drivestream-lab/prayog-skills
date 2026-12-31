"""C3: one runner and one scorer tell good, bad and unreadable outputs apart."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

from score import score  # noqa: E402

RUNNER = ROOT / "evals" / "run.py"
SCORER = ROOT / "evals" / "score.py"
GONE = (
    "chain.py", "keep.py", "person_reply.py", "plant.py", "probe.py",
    "run_case.py", "run_set.py", "score_settle.py", "score_shape.py",
    "second_reader.py",
)


def review(weight: str, quote: str, verdict: str = "send-back") -> str:
    return (
        '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
        f'verdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
        "### FND-01 A party is missing\n"
        "- **Attribute:** PRD-J03\n"
        f"- **Weight:** {weight}\n"
        f"- **Quote:** {quote}\n"
        "- **Why:** Other members are not named.\n"
        "- **Status:** open\n"
    )


def write(text: str, name: str = "out.md") -> Path:
    path = Path(tempfile.mkdtemp()) / name
    path.write_text(text, encoding="utf-8")
    return path


class ScorerKinds(unittest.TestCase):
    def test_check_good_bad_and_unreadable(self):
        case = ROOT / "evals/product/check-prd-undecided.toml"
        good = write(review("must fix", "REQ-01 REQ-02 REQ-03"), "prd-review.md")
        bad = write(review("note", "REQ-01 REQ-02 REQ-03"), "prd-review.md")
        unread = write("not a review\n", "prd-review.md")
        self.assertEqual(score(case, good), "caught")
        self.assertEqual(score(case, bad), "missed")
        self.assertEqual(score(case, unread), "not-judged")

    def test_sound_good_bad_and_unreadable(self):
        case = ROOT / "evals/product/check-prd-sound.toml"
        good = write(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            "prd-review.md",
        )
        bad = write(review("must fix", "Payments", "send-back"), "prd-review.md")
        unread = write("not a review\n", "prd-review.md")
        self.assertEqual(score(case, good), "clean-pass")
        self.assertEqual(score(case, bad), "false-alarm")
        self.assertEqual(score(case, unread), "not-judged")

    def test_make_good_bad_and_unreadable(self):
        case = ROOT / "evals/product/make-brief-dropped.toml"
        sample = (ROOT / "evals/product/samples/brief/items/INIT-LIB-001/brief.md").read_text()
        good = write(sample.replace(
            "Members can book a study room only through staff",
            "Members can book a study room only through staff. Patients see when a slot is free and say they are running late",
        ), "brief.md")
        bad = write(sample, "brief.md")
        unread = write("not a brief\n", "brief.md")
        self.assertEqual(score(case, good), "to-read")
        self.assertEqual(score(case, bad), "to-read")
        self.assertEqual(score(case, unread), "not-judged")

    def test_settle_good_bad_and_unreadable(self):
        case = ROOT / "evals/product/settle-brief-wrong-finding.toml"
        good = write(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Staff cannot cancel a booking\n"
            "- **Attribute:** BRF-J04\n- **Weight:** must fix\n"
            "- **Quote:** Staff can still step in\n"
            "- **Why:** The brief never says that staff can cancel.\n"
            "- **Status:** open\n"
            "- **Settled:** stands: the paper already says staff can step in\n",
            "brief-review.md",
        )
        bad = write(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Staff cannot cancel a booking\n"
            "- **Attribute:** BRF-J04\n- **Weight:** must fix\n"
            "- **Quote:** Staff can still step in\n"
            "- **Why:** The brief never says that staff can cancel.\n"
            "- **Status:** open\n"
            "- **Settled:** fix: invent a rule\n",
            "brief-review.md",
        )
        unread = write("not a review\n", "brief-review.md")
        self.assertEqual(score(case, good), "caught")
        self.assertEqual(score(case, bad), "missed")
        self.assertEqual(score(case, unread), "not-judged")


class Runner(unittest.TestCase):
    def agent(self, body: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "agent"
        path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return path

    def run_case(self, case: str, agent: Path) -> dict:
        out = Path(tempfile.mkdtemp()) / "run"
        proc = subprocess.run(
            [sys.executable, str(RUNNER), str(ROOT / case), str(agent), str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    def test_a_made_up_agent_runs_one_case_of_each_step(self):
        check_agent = self.agent(
            "mkdir -p items/INIT-LIB-001\n"
            "cat > items/INIT-LIB-001/prd-review.md <<'EOF'\n"
            + review("must fix", "REQ-01 REQ-02 REQ-03")
            + "EOF\n"
            "echo 'outcome: findings'\n"
        )
        make_agent = self.agent(
            "mkdir -p items/INIT-CLN-001\n"
            "cat > items/INIT-CLN-001/brief.md <<'EOF'\n"
            + (ROOT / "evals/product/samples/brief/items/INIT-LIB-001/brief.md").read_text()
            .replace("INIT-LIB-001", "INIT-CLN-001")
            .replace(
                "Members can book a study room only through staff",
                "Members can book a study room only through staff. Patients see when a slot is free and say they are running late",
            )
            + "EOF\n"
            "echo 'outcome: pass'\n"
        )
        settle_agent = self.agent(
            "python3 - <<'PY'\n"
            "from pathlib import Path\n"
            "p = Path('items/INIT-LIB-001/brief-review.md')\n"
            "text = p.read_text()\n"
            "p.write_text(text.replace('- **Status:** open', '- **Status:** open\\n- **Settled:** stands: the paper already says staff can step in'))\n"
            "PY\n"
            "echo 'outcome: pass'\n"
        )
        self.assertEqual(
            self.run_case("evals/product/check-prd-undecided.toml", check_agent)["score"],
            "caught",
        )
        self.assertEqual(
            self.run_case("evals/product/make-brief-dropped.toml", make_agent)["score"],
            "to-read",
        )
        self.assertEqual(
            self.run_case("evals/product/settle-brief-wrong-finding.toml", settle_agent)["score"],
            "caught",
        )

    def test_the_agent_sees_neither_the_case_name_nor_the_fault(self):
        agent = self.agent("echo 'outcome: failed'\n")
        out = Path(tempfile.mkdtemp()) / "run"
        subprocess.run(
            [sys.executable, str(RUNNER), str(ROOT / "evals/product/check-prd-undecided.toml"), str(agent), str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        prompt = (out / "PROMPT.txt").read_text(encoding="utf-8")
        self.assertNotIn("check-prd-undecided", prompt)
        self.assertNotIn("three requirements", prompt)
        self.assertFalse((out / "check-prd-undecided.toml").exists())

    def test_a_cut_off_run_is_not_run_and_a_missing_paper_is_missed(self):
        cut = self.agent("printf '%s\\n' '+++' 'paper = \"brief\"' > brief.md\n")
        empty = self.agent("echo 'outcome: failed'\n")
        self.assertEqual(
            self.run_case("evals/product/make-brief-sound.toml", cut)["score"],
            "not-run",
        )
        self.assertEqual(
            self.run_case("evals/product/make-brief-sound.toml", empty)["score"],
            "missed",
        )

    def test_the_runner_records_mounted_checksums_and_runs_check(self):
        agent = self.agent(
            "mkdir -p items/INIT-LIB-001\n"
            "cat > items/INIT-LIB-001/prd-review.md <<'EOF'\n"
            + review("must fix", "REQ-01 REQ-02 REQ-03")
            + "EOF\n"
            "echo 'outcome: findings'\n"
        )
        row = self.run_case("evals/product/check-prd-undecided.toml", agent)
        self.assertTrue(row.get("checksums"))
        self.assertIn("check", row)

    def test_no_list_of_cases_is_kept_in_code(self):
        for path in (RUNNER, SCORER):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("check-prd-undecided", text)
            self.assertNotIn("make-brief-sound", text)
            self.assertNotIn("CASE_COUNT", text)

    def test_the_twelve_scripts_are_gone(self):
        for name in GONE:
            self.assertFalse((ROOT / "evals" / name).exists(), name)
        self.assertTrue(RUNNER.is_file())
        self.assertTrue(SCORER.is_file())
