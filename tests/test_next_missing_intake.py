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






class CursorMounting(unittest.TestCase):
    def test_mounting_says_how_to_see_the_skill_in_cursor(self):
        text = (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8").lower()
        self.assertIn("cursor", text)
        self.assertIn("reload", text)
        self.assertIn("third-party", text)
        self.assertNotIn("a person's interactive cursor session was not tried", text)
