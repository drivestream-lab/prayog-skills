"""P8: next lists assumed questions under ask first and open asks under holds approval."""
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

ASSUMED_DATA = """
## Open questions

### OPQ-01 Who may see who booked a room
- **Owner:** sponsor
- **Kind:** personal-data
- **Options:** (a) A member sees only their own bookings. (b) Every member sees who booked a room.
- **Weighing:**
  (a) Gives: a member's booking stays private. Costs: staff still see the name. Example: the free-room list names no member.
  (b) Gives: members see who has a room. Costs: one person's booking is shown to another. Example: a member opens Room 2 and sees Asha.
- **Recommendation:** (a) A booking names one member.
- **Reason:** no basis found
- **Answer:** A member sees only their own bookings.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""

ASK = """
### FND-01 How large the problem is today
- **Attribute:** BRF-J02
- **Weight:** ask
- **Quote:** "240 study room bookings a month"
- **Why:** The paper does not ask whether a smaller version would do.
- **Rule:** Ask the sponsor: would a smaller version do? Owner sponsor. Kind choice.
- **Status:** open
"""


class NextListsAsks(unittest.TestCase):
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
        self.item = item
        self.brief = item / "brief.md"
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, as_json=False):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            argv = ["next", "INIT-LIB-001"] + (["--json"] if as_json else [])
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named(self):
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + ASSUMED_DATA, encoding="utf-8")
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("ask first", text)
        self.assertIn("OPQ-01", text)
        self.assertIn("sponsor", text)
        self.assertIn("review-paper (reviewer)", text)
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        rows = data.get("ask_first") or []
        self.assertTrue(any(row.get("id") == "OPQ-01" and row.get("owner") == "sponsor" for row in rows), rows)
        self.assertEqual(data.get("skill"), "review-paper")

    def test_an_open_ask_stands_under_holds_approval_with_its_reason(self):
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n' + ASK,
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "100000.review-paper.brief.json").write_text(
            '{"at": "2026-12-27T10:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief", "round": 1}\n',
            encoding="utf-8",
        )
        code, text, err = self.run_next()
        self.assertEqual(code, 0, err)
        self.assertIn("holds approval", text)
        self.assertIn("FND-01", text)
        held = text.split("holds approval", 1)[1]
        self.assertIn("FND-01", held)
        self.assertTrue(
            "ask" in held.lower() or "smaller version" in held.lower(),
            held,
        )
        self.assertIn("shape-item (product)", text)
        code, blob, err = self.run_next(as_json=True)
        data = json.loads(blob)
        rows = data.get("holds_approval") or []
        match = [row for row in rows if row.get("id") == "FND-01"]
        self.assertTrue(match, rows)
        self.assertTrue(match[0].get("reason"))
        self.assertEqual(data.get("skill"), "shape-item")
