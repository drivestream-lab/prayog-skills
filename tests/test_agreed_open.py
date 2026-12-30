"""N4: agreed-open is its own status, listed, and does not hold approval."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import checker  # noqa: E402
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

AGREED = """
## Open questions

### OPQ-01 May a member cancel after the booking starts?
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) A member may cancel until the booking ends. (b) A member may not cancel after the booking starts.
- **Weighing:**
  (a) Gives: a member who cannot come frees the room. Costs: more cancellations. Example: a member cancels 10 minutes after the start.
  (b) Gives: fewer late cancellations. Costs: a room stays held. Example: a member who cannot come leaves the room booked.
- **Recommendation:** (a) A room that is freed can be booked again.
- **Reason:** no basis found
- **Answer:** A member may cancel until the booking ends.
- **Source:** owner
- **Meanwhile:** A member may cancel until the booking ends.
- **Look again:** 8 weeks after launch
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** agreed-open
"""

CONFIRMED = """
## Open questions

### OPQ-01 May a member cancel after the booking starts?
- **Owner:** sponsor
- **Kind:** choice
- **Answer:** A member may cancel until the booking ends.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-29
- **Status:** confirmed
"""


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class AgreedOpen(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        (item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "100000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T10:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief"}\n',
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def write_agreed(self, extra_drop=()):
        text = self.brief.read_text(encoding="utf-8") + AGREED
        for field in extra_drop:
            lines = []
            skip = False
            for line in text.splitlines(keepends=True):
                if line.startswith(f"- **{field}:**"):
                    skip = True
                    continue
                if skip and line.startswith("  "):
                    continue
                skip = False
                lines.append(line)
            text = "".join(lines)
        self.brief.write_text(text, encoding="utf-8")

    def test_agreed_open_without_meanwhile_is_reported(self):
        self.write_agreed(("Meanwhile",))
        codes = {f.code for f in checker.check(self.brief)}
        self.assertTrue(codes & {"BRF-M54", "PRD-M50"})

    def test_agreed_open_without_look_again_is_reported(self):
        self.write_agreed(("Look again",))
        codes = {f.code for f in checker.check(self.brief)}
        self.assertTrue(codes & {"BRF-M54", "PRD-M50"})

    def test_agreed_open_without_decided_by_is_reported(self):
        self.write_agreed(("Decided by",))
        codes = {f.code for f in checker.check(self.brief)}
        self.assertTrue(codes & {"BRF-M54", "PRD-M50"})

    def test_a_complete_agreed_open_question_passes_check(self):
        self.write_agreed()
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])

    def test_an_approved_brief_with_agreed_open_does_not_hold_approval(self):
        self.write_agreed()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertNotEqual(data.get("stopped"), "unconfirmed")
        self.assertEqual(data.get("skill"), "write-requirements")

    def test_next_lists_agreed_open_with_owner_meanwhile_and_look_again(self):
        self.write_agreed()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("open, the owner agreed to go on", out)
        self.assertIn("OPQ-01", out)
        self.assertIn("sponsor", out)
        self.assertIn("A member may cancel until the booking ends", out)
        self.assertIn("8 weeks after launch", out)
        code, blob, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(blob)
        rows = data.get("agreed_open") or []
        self.assertTrue(rows)
        row = rows[0]
        self.assertEqual(row.get("id"), "OPQ-01")
        self.assertEqual(row.get("owner"), "sponsor")
        self.assertIn("cancel until the booking ends", row.get("meanwhile") or "")
        self.assertIn("8 weeks after launch", row.get("look_again") or "")

    def test_a_later_owner_answer_makes_it_confirmed(self):
        self.write_agreed()
        text = self.brief.read_text(encoding="utf-8")
        head = text.split("## Open questions", 1)[0]
        self.brief.write_text(head + CONFIRMED, encoding="utf-8")
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])
        block = self.brief.read_text(encoding="utf-8").split("### OPQ-01", 1)[1]
        self.assertIn("**Status:** confirmed", block)
        self.assertNotIn("**Status:** agreed-open", block)

    def test_writers_save_the_owners_yes_as_agreed_open(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn("agreed-open", text)
                self.assertIn("Meanwhile", text)
                self.assertIn("Look again", text)
                self.assertNotIn("The owner's yes is a confirmed answer that says so", text)

    def test_review_raises_must_fix_when_an_agreed_open_point_is_stated_as_settled(self):
        text = skill("review-paper").lower()
        self.assertIn("agreed-open", text)
        self.assertIn("must fix", text)
        self.assertIn("settled", text)

    def test_after_a_second_i_dont_know_the_product_may_go_on_only_on_a_choice(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("second", text)
                self.assertIn("i don't know", text)
                self.assertIn("in its own name", text)
                self.assertIn("only the owner", text)
                self.assertIn("holds approval", text)
