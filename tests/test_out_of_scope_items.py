"""V4: the paper says what it does not build."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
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
senior-product = ["meera", "agent"]

[limits]
review_rounds = 2
"""

STDIN_BRIEF = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

STDIN_PRD = dict(STDIN_BRIEF, skill="write-requirements")

JOURNEY = {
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
}

BRIEF_OUT = """### OUT-01 The event hall, other branches, and fines for no-shows
- **Why:** Those need a separate policy review.
- **Leaves:** nothing
- **Before go-live:** not said
"""

PRD_OUT = """### OUT-01
"""

OLD_BRIEF = """### OUT-01 The event hall, other branches, and fines for no-shows
- **Why:** because those need a separate policy review.
- **Leaves:** nothing
- **Before go-live:** not said
"""
OLD_PRD = """### OUT-01

### OUT-02 Fines or penalties for no-shows
- **Why:** Fines or penalties for no-shows.
- **Leaves:** nothing
- **Before go-live:** not said

### OUT-03 Payments
- **Why:** Payments.
- **Leaves:** nothing
- **Before go-live:** not said
"""


class OutOfScopeItems(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        shutil.copy(
            ROOT / "evals/context/base/context/programme.md",
            self.root / "context" / "programme.md",
        )
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "meera"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "t@example.test"],
            cwd=self.root, check=True, capture_output=True,
        )
        self.brief = item / "brief.md"
        self.prd = item / "prd.md"

    def tearDown(self):
        self.tmp.cleanup()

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

    def codes(self, path):
        return {f.code for f in checker.check(path)}

    def write_full_brief(self):
        text = self.brief.read_text(encoding="utf-8").replace(OLD_BRIEF, BRIEF_OUT)
        self.brief.write_text(text, encoding="utf-8")

    def write_full_prd(self):
        text = self.prd.read_text(encoding="utf-8").replace(OLD_PRD, PRD_OUT)
        self.prd.write_text(text, encoding="utf-8")

    def test_a_bullet_entry_is_not_whole(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            OLD_BRIEF,
            "- The event hall, other branches, and fines for no-shows, because those need a separate policy review.\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertTrue(self.codes(self.brief))

    def test_a_brief_entry_missing_why_is_reported(self):
        self.write_full_brief()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Why:** Those need a separate policy review.\n", ""
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertTrue(self.codes(self.brief))

    def test_a_brief_entry_missing_leaves_is_reported(self):
        self.write_full_brief()
        text = self.brief.read_text(encoding="utf-8").replace("- **Leaves:** nothing\n", "")
        self.brief.write_text(text, encoding="utf-8")
        self.assertTrue(self.codes(self.brief))

    def test_a_brief_entry_missing_before_go_live_is_reported(self):
        self.write_full_brief()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Before go-live:** not said\n", ""
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertTrue(self.codes(self.brief))

    def test_a_full_entry_in_both_formats_passes(self):
        self.write_full_brief()
        self.write_full_prd()
        self.assertEqual(self.codes(self.brief), set())
        self.assertEqual(self.codes(self.prd), set())

    def test_check_judges_nothing_more_than_a_whole_entry(self):
        self.write_full_brief()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Why:** Those need a separate policy review.\n",
            "- **Why:** later.\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual(self.codes(self.brief), set())

    def test_the_prd_that_repeats_a_brief_entry_is_reported(self):
        self.write_full_brief()
        text = self.prd.read_text(encoding="utf-8").replace(OLD_PRD, BRIEF_OUT)
        self.prd.write_text(text, encoding="utf-8")
        self.assertTrue(self.codes(self.prd))

    def test_the_prd_that_omits_a_brief_id_is_reported(self):
        self.write_full_brief()
        self.write_full_prd()
        text = self.prd.read_text(encoding="utf-8").replace("### OUT-01\n", "")
        self.prd.write_text(text, encoding="utf-8")
        self.assertTrue(self.codes(self.prd))

    def test_a_journey_cell_may_be_an_out_of_scope_id(self):
        self.write_full_brief()
        self.write_full_prd()
        journey = json.loads(json.dumps(JOURNEY))
        journey["member"]["when it is not known"] = "OUT-01"
        given = dict(STDIN_PRD, journey=journey)
        time.sleep(1.1)
        code, out, err = self.run_cmd(["record", str(self.prd)], json.dumps(given))
        self.assertEqual(code, 0, err + out)

    def test_next_lists_before_go_live_yes(self):
        self.write_full_brief()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Before go-live:** not said\n",
            "- **Before go-live:** yes\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        time.sleep(1.1)
        self.assertEqual(self.run_cmd(["record", str(self.brief)], json.dumps(STDIN_BRIEF))[0], 0)
        code, text, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("OUT-01", text)
        self.assertIn("Before go-live: yes", text)
        data = json.loads(self.run_cmd(["next", "INIT-LIB-001", "--json"])[1])
        blob = json.dumps(data)
        self.assertIn("OUT-01", blob)
        self.assertIn("yes", blob)
