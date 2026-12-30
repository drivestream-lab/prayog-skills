"""Three faults from the person's walk: missing intake, Cursor mounting, and recommendation letters."""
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

PROGRAMME = '''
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

STDIN = {
    "skill": "write-requirements",
    "model": "test",
    "outcome": "needs-input",
    "must_fix": 0,
    "notes": 0,
    "questions": 1,
    "answered_from_context": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": {
        "member": {
            "first": "REQ-01",
            "first alone": "nothing",
            "when something changes": "REQ-02",
            "when something changes alone": "nothing",
            "when it is late": "REQ-03",
            "when it is late alone": "nothing",
            "when it is not known": "RUL-04",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-02",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-05",
            "when a limit is broken after launch alone": "nothing",
        },
        "staff": {
            "first": "REQ-04",
            "first alone": "nothing",
            "when something changes": "REQ-04",
            "when something changes alone": "nothing",
            "when it is late": "RUL-10",
            "when it is late alone": "nothing",
            "when it is not known": "design",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-04",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-06",
            "when a limit is broken after launch alone": "nothing",
        },
    },
}


class MissingIntake(unittest.TestCase):
    def test_next_names_the_missing_intake_from_the_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
            (root / "items" / "INIT-LIB-001").mkdir(parents=True)
            out, err = io.StringIO(), io.StringIO()
            cwd = Path.cwd()
            try:
                os.chdir(root)
                with redirect_stdout(out), redirect_stderr(err):
                    code = main(["next", "INIT-LIB-001"])
            finally:
                os.chdir(cwd)
            text = (out.getvalue() + err.getvalue()).lower()
            self.assertNotEqual(code, 0)
            self.assertNotIn("nothing to do", text)
            self.assertIn("intake", text)
            self.assertIn("items/init-lib-001/intake.md", text)


class RecommendationLetters(unittest.TestCase):
    def _count(self, recommendation: str, answer: str) -> int:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            (item / "brief.md").write_text(
                (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            paper = item / "prd.md"
            paper.write_text(
                '+++\npaper = "prd"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
                'brief = "brief.md"\nauthor = "Product manager"\n+++\n\n'
                "## Open questions\n\n### OPQ-01 Limit?\n- **Owner:** sponsor\n"
                "- **Options:** (a) Two. (b) Three.\n"
                f"- **Recommendation:** {recommendation}\n"
                f"- **Answer:** {answer}\n"
                "- **Source:** owner\n"
                "- **Decided by:** sponsor, by a person, 2026-12-27\n"
                "- **Status:** confirmed\n",
                encoding="utf-8",
            )
            out, err = io.StringIO(), io.StringIO()
            cwd = Path.cwd()
            try:
                os.chdir(root)
                with redirect_stdout(out), redirect_stderr(err):
                    sent = dict(STDIN)
                    sent["journey"] = {
                        "member": {
                            "first": "design",
                            "first alone": "nothing",
                            "when something changes": "design",
                            "when something changes alone": "nothing",
                            "when it is late": "design",
                            "when it is late alone": "nothing",
                            "when it is not known": "design",
                            "when it is not known alone": "nothing",
                            "when it ends": "design",
                            "when it ends alone": "nothing",
                            "when a limit is broken after launch": "design",
                            "when a limit is broken after launch alone": "nothing",
                        }
                    }
                    sys.stdin = io.StringIO(json.dumps(sent))
                    try:
                        code = main(["record", str(paper), "--json"])
                    finally:
                        sys.stdin = sys.__stdin__
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 0, err.getvalue())
            data = json.loads(next((root / "runs").rglob("*.json")).read_text())
            return data["recommendations_rejected"]

    def test_record_reads_the_letter_forms_the_skills_write(self):
        self.assertEqual(self._count("(a) Two.", "(b) Three."), 1)
        self.assertEqual(self._count("A. Two.", "B. Three."), 1)
        self.assertEqual(self._count("A Two.", "B Three."), 1)  # confirmed, no letter: rejected
        self.assertEqual(self._count("A. Two.", "A. Two."), 0)


class CursorMounting(unittest.TestCase):
    def test_mounting_says_how_to_see_the_skill_in_cursor(self):
        text = (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8").lower()
        self.assertIn("cursor", text)
        self.assertIn("reload", text)
        self.assertIn("third-party", text)
        self.assertNotIn("a person's interactive cursor session was not tried", text)
