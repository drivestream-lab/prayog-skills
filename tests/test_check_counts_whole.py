"""N7: check counts the whole paper, and the questions beside it."""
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

QUESTIONS = """
## Open questions

### OPQ-01 Raise the appetite
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Raise the appetite to 8 weeks. (b) Keep 6 weeks and flex a must.
- **Weighing:**
  (a) Gives: the must expectations can be built. Costs: two more weeks. Example: launch in week 8.
  (b) Gives: the 6-week appetite holds. Costs: a must is flexed. Example: one must ships later.
- **Recommendation:** (a) The must expectations need more than 6 weeks.
- **Reason:** no basis found
- **Answer:** Raise the appetite to 8 weeks.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-27
- **Status:** assumed
"""


def question_words(text: str) -> int:
    start = text.find("## Open questions")
    if start < 0:
        return 0
    rest = text[start:]
    nxt = rest.find("\n## ", 1)
    block = rest if nxt < 0 else rest[:nxt]
    return len(block.split())


class CheckCountsWhole(unittest.TestCase):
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
        shutil.copy(
            ROOT / "evals/context/base/context/programme.md",
            self.root / "context" / "programme.md",
        )
        self.brief = item / "brief.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, path, as_json=False):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            argv = ["check", str(path)] + (["--json"] if as_json else [])
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def test_the_line_holds_the_whole_file_and_the_questions(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "draft"'
        ) + QUESTIONS
        self.brief.write_text(text, encoding="utf-8")
        whole = len(text.split())
        q_words = question_words(text)
        self.assertGreater(q_words, 0)
        self.assertGreater(whole, q_words)
        code, out, err = self.run_check(self.brief)
        self.assertEqual(code, 0, err + out)
        self.assertIn(f"{whole} words", out)
        self.assertIn("1 question", out)
        self.assertIn(f"{q_words} words", out)
        self.assertIn("pass", out)
        code, blob, err = self.run_check(self.brief, as_json=True)
        self.assertEqual(code, 0, err + blob)
        data = json.loads(blob)
        self.assertEqual(data.get("words"), whole)
        self.assertEqual(data.get("questions"), 1)
        self.assertEqual(data.get("question_words"), q_words)

    def test_a_paper_with_no_questions_still_prints_the_whole_file(self):
        text = self.brief.read_text(encoding="utf-8")
        whole = len(text.split())
        code, out, err = self.run_check(self.brief)
        self.assertEqual(code, 0, err + out)
        self.assertIn(f"{whole} words", out)
        self.assertIn("0 question", out)
