"""Step 1.21: holes left by 1.20, and a senior role that settles a stopped paper."""
import io
import json
import os
import shutil
import time
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
"""

PROGRAMME_SENIOR = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["meera", "agent"]\n',
)

PROGRAMME_SENIOR_PERSON = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["meera"]\n',
)

STDIN_BRIEF = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 1,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

STDIN_SETTLE = dict(STDIN_BRIEF, skill="settle-paper")

QUESTION = """
## Open questions

### OPQ-01 The self-booking target
- **Owner:** sponsor
- **Kind:** target
- **Options:** (a) 70% without staff. (b) 50% without staff.
- **Weighing:**
  (a) Gives: most bookings leave the desk. Costs: members must learn to book. Example: 7 in 10.
  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.
- **Recommendation:** (a) The intake asks for 70%.
- **Reason:** The intake asks for 70%.
- **Answer:** (a) 70% without staff.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""

FINDING = (
    "### FND-01 A requirement names no other party\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
    "- **Status:** open\n"
)

SETTLED_FIX = FINDING + (
    "- **Settled:** fix: put the member back in the paper\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)
SETTLED_STANDS = FINDING + (
    "- **Settled:** stands: the paper already names the member in EXP-03\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)
SETTLED_UNKNOWN = FINDING + (
    "- **Settled:** not-known: sponsor, OPQ-02\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)

SPLIT_WHEN = (
    "An answer with two deciders is split into two questions. "
    "The one that keeps the id carries the old words in Replaced, "
    "with the earlier decider and date."
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class CommandCase(unittest.TestCase):
    programme = PROGRAMME

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(self.programme, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        self.item = item
        self.review = item / "brief-review.md"

    def tearDown(self):
        self.tmp.cleanup()

    def git_name(self, name: str):
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", name], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "t@example.test"], cwd=self.root, check=True, capture_output=True)

    def run_cmd(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def record(self, path=None, stdin=None):
        return self.run_cmd(["record", str(path or self.brief)], stdin or json.dumps(STDIN_BRIEF))

    def override(self, reason="settled"):
        return self.run_cmd(["record", str(self.review), "--override", reason])

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def next_text(self):
        return self.run_cmd(["next", "INIT-LIB-001"])

    def runs(self):
        return list((self.root / "runs").rglob("*.json"))

    def write_confirmed(self, extra=""):
        text = self.brief.read_text(encoding="utf-8")
        if extra:
            text = extra
        elif "## Open questions" not in text:
            text += QUESTION
        self.brief.write_text(text, encoding="utf-8")

    def stop_brief(self, finding=FINDING, rnd=2):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + finding,
            encoding="utf-8",
        )


class ReplacedHoles(CommandCase):




    def test_brought_takes_any_stable_id_without_comma_or_space(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        prd = self.item / "prd.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", prd)
        text = prd.read_text(encoding="utf-8")
        planted = text.replace(
            "- **Source:** proposed\n",
            '- **Source:** brought: "Staff may cancel any booking.", kg:room-limit, 2026-12-20\n',
            1,
        )
        prd.write_text(planted, encoding="utf-8")
        codes = {f.code for f in checker.check(prd)}
        self.assertNotIn("PRD-M24", codes)
        bad = text.replace(
            "- **Source:** proposed\n",
            '- **Source:** brought: "Staff may cancel any booking.", kg room, 2026-12-20\n',
            1,
        )
        prd.write_text(bad, encoding="utf-8")
        codes = {f.code for f in checker.check(prd)}
        self.assertIn("PRD-M24", codes)


    def test_writers_say_when_an_answer_is_split(self):
        for name in ("shape-item", "write-requirements"):
            with self.subTest(skill=name):
                self.assertIn(SPLIT_WHEN, skill(name))


class FieldsAndGrant(unittest.TestCase):
    def test_review_format_lists_settled_fields_and_the_step(self):
        fmt = formats.load("review")
        fields = next(sec["fields"] for sec in fmt["section"] if sec["key"] == "findings")
        self.assertIn("Settled", fields)
        self.assertIn("Settled by", fields)
        self.assertEqual(fmt.get("settle_skill"), "settle-paper")
        self.assertEqual(fmt.get("settle_prefix"), "senior-")
        ids = [a["id"] for a in fmt["attribute"]]
        self.assertFalse(any("Settled" in (a.get("statement") or "") for a in fmt["attribute"]))
        self.assertEqual(len(ids), len(set(ids)))

    def test_example_programme_names_senior_product(self):
        text = (ROOT / "examples/prayog.toml").read_text(encoding="utf-8")
        self.assertIn("senior-product", text)
        self.assertIn("#", text.split("senior-product", 1)[1].splitlines()[0])






class SettleSkills(unittest.TestCase):
    def test_settle_paper_is_there_and_short(self):
        text = skill("settle-paper")
        lower = text.lower()
        self.assertIn("wrote or reviewed", lower)
        self.assertIn("failed", lower)
        self.assertIn("never decide", lower)
        self.assertIn("target", lower)
        self.assertIn("limit", lower)
        self.assertIn("money", lower)
        self.assertIn("not-known", lower)
        self.assertIn("stands", lower)
        self.assertIn("fix", lower)
        self.assertIn("rounds", lower)
        self.assertIn(".prayog/bin/prayog next", text)
        self.assertIn(".prayog/bin/prayog record", text)
        self.assertIn("--override", text)

    def test_writers_do_each_fix_and_leave_stands(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("settled", text)
                self.assertIn("not-known", text)
                self.assertIn("stands", text)

    def test_review_after_settlement_reads_stands_and_keeps_the_fields(self):
        text = skill("review-paper").lower()
        self.assertIn("stands", text)
        self.assertIn("settled by", text)
        self.assertIn("not-known", text)


class PlantedSettleCases(unittest.TestCase):
    CASES = (
        "evals/product/settle-brief-against-owner.toml",
        "evals/product/settle-brief-wrong-finding.toml",
        "evals/product/settle-brief-owner-silent.toml",
    )

    def test_three_cases_and_no_others(self):
        found = sorted((ROOT / "evals/product").glob("settle-brief-*.toml"))
        self.assertEqual([p.name for p in found], [
            "settle-brief-against-owner.toml",
            "settle-brief-owner-silent.toml",
            "settle-brief-wrong-finding.toml",
        ])

    def test_each_case_says_which_word_is_right_and_passes_the_command(self):
        for name in self.CASES:
            case = plant.load(ROOT / name)
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertIn(case["right"], ("fix", "stands", "not-known"))
                brief = target.parent / "brief.md"
                review = target.parent / "brief-review.md"
                self.assertEqual([f.line() for f in checker.check(brief)], [])
                self.assertEqual([f.line() for f in checker.check(review)], [])
                findings = review.read_text(encoding="utf-8")
                self.assertIn("must fix", findings)
                self.assertIn('round = 2', findings)
                programme = (Path(tmp) / "w" / "prayog.toml").read_text(encoding="utf-8")
                self.assertIn("senior-product", programme)


if __name__ == "__main__":
    unittest.main()
