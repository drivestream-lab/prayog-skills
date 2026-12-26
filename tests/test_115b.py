"""Step 1.15 Part B: next prints who answers."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

PERSON = '''
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
'''

AGENT = PERSON.replace('sponsor = ["asha"]', 'sponsor = ["asha", "agent"]')

DRAFT = '''+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Open questions

### OPQ-01 Raise the appetite
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Raise the appetite to 8 weeks. (b) Keep 6 weeks and flex a must.
- **Weighing:**
  (a) Gives: the must expectations can be built. Costs: two more weeks. Example: launch in week 8.
  (b) Gives: the 6-week appetite holds. Costs: a must is flexed. Example: one must ships later.
- **Recommendation:** (a) The must expectations need more than 6 weeks.
'''

PROVISIONAL = DRAFT.replace(
    "- **Recommendation:** (a) The must expectations need more than 6 weeks.\n",
    "- **Recommendation:** (a) The must expectations need more than 6 weeks.\n"
    "- **Answer:** (a).\n"
    "- **Source:** CHC-01 \"Study rooms are booked in whole hours\"\n"
    "- **Decided by:** sponsor, by an agent, 2026-12-26\n"
    "- **Status:** provisional\n",
)


class NextAnswers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PERSON, encoding="utf-8")
        (self.root / "context").mkdir()
        (self.root / "items" / "INIT-LIB-001").mkdir(parents=True)
        (self.root / "items" / "INIT-LIB-001" / "intake.md").write_text("Need rooms.\n", encoding="utf-8")
        (self.root / "runs").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, as_json=True):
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

    def test_a_role_held_by_a_person_only(self):
        (self.root / "items" / "INIT-LIB-001" / "brief.md").write_text(DRAFT, encoding="utf-8")
        code, out, _ = self.run_next()
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["answers"]["skill"], "answer-questions")
        self.assertEqual(data["answers"]["role"], "sponsor")
        self.assertEqual(data["answers"]["holder"], "person")
        code, text, _ = self.run_next(as_json=False)
        self.assertEqual(code, 0)
        self.assertIn("OPQ-01", text)

    def test_a_role_with_agent_and_no_answering_run(self):
        (self.root / "prayog.toml").write_text(AGENT, encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "brief.md").write_text(DRAFT, encoding="utf-8")
        code, out, _ = self.run_next()
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["answers"]["holder"], "agent")
        self.assertEqual(data["answers"]["role"], "sponsor")

    def test_after_an_answering_run_the_holder_is_person(self):
        (self.root / "prayog.toml").write_text(AGENT, encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "brief.md").write_text(PROVISIONAL, encoding="utf-8")
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True)
        (folder / "agent.120000.answer-questions.json").write_text(
            json.dumps({
                "skill": "answer-questions",
                "item": "INIT-LIB-001",
                "paper": "brief",
            }) + "\n",
            encoding="utf-8",
        )
        code, out, _ = self.run_next()
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["answers"]["holder"], "person")
        code, text, _ = self.run_next(as_json=False)
        self.assertIn("OPQ-01", text)

    def test_a_paper_with_no_open_question_has_null_answers(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        (self.root / "items" / "INIT-LIB-001" / "brief.md").write_text(text, encoding="utf-8")
        code, out, _ = self.run_next()
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertIsNone(data["answers"])
