"""The programme file: independence of roles, and a bad file refused."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402
from prayog.paper import Unreadable  # noqa: E402
from prayog import programme  # noqa: E402

ONE = '''
programme = "LIB"
release = "4.0.0-scratch.1"
[roles]
sponsor = ["asha"]
product = ["asha"]
reviewer = ["asha"]
approver = ["asha"]
[limits]
review_rounds = 2
'''

TWO = '''
programme = "LIB"
release = "4.0.0-scratch.1"
[roles]
sponsor = ["asha"]
product = ["asha"]
reviewer = ["ravi"]
approver = ["ravi"]
[limits]
review_rounds = 2
'''

REVIEWER_LIST = '''
programme = "LIB"
release = "4.0.0-scratch.1"
[roles]
sponsor = ["asha"]
product = ["ravi"]
reviewer = ["agent"]
approver = ["ravi"]
[limits]
review_rounds = 2
'''

AGENT_APPROVER = '''
programme = "LIB"
release = "4.0.0-scratch.1"
[roles]
sponsor = ["asha"]
product = ["asha"]
reviewer = ["ravi"]
approver = ["agent"]
[limits]
review_rounds = 2
'''

OWN_REVIEW = '''
programme = "LIB"
release = "4.0.0-scratch.1"
[roles]
sponsor = ["asha"]
product = ["ravi"]
reviewer = ["ravi"]
approver = ["asha"]
[limits]
review_rounds = 2
'''


class ProgrammeFile(unittest.TestCase):
    def test_one_person_as_only_writer_and_approver_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(ONE, encoding="utf-8")
            with self.assertRaises(Unreadable) as caught:
                programme.load(root)
            self.assertEqual(caught.exception.code, "bad-programme-file")

    def test_reviewer_agent_does_not_make_the_approver_a_writer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(REVIEWER_LIST, encoding="utf-8")
            with self.assertRaises(Unreadable) as caught:
                programme.load(root)
            self.assertEqual(caught.exception.code, "bad-programme-file")

    def test_an_agent_as_the_only_approver_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(AGENT_APPROVER, encoding="utf-8")
            with self.assertRaises(Unreadable) as caught:
                programme.load(root)
            self.assertEqual(caught.exception.code, "bad-programme-file")

    def test_a_writer_reviewing_their_own_paper_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(OWN_REVIEW, encoding="utf-8")
            with self.assertRaises(Unreadable) as caught:
                programme.load(root)
            self.assertEqual(caught.exception.code, "bad-programme-file")

    def test_each_writing_role_is_checked_on_its_own(self):
        from unittest.mock import patch
        from prayog import steps

        text = '''
programme = "LIB"
release = "4.0.0-scratch.1"
[roles]
sponsor = ["asha"]
product = ["asha"]
tech-lead = ["ravi"]
reviewer = ["ravi"]
approver = ["mina"]
[limits]
review_rounds = 2
'''
        formats = [
            {"skill": "shape-item", "role": "product"},
            {"skill": "write-design", "role": "tech-lead"},
            {"role": "reviewer", "per": "paper"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(text, encoding="utf-8")
            with patch.object(steps, "load_all", return_value=formats), patch.object(
                steps, "writer_formats", return_value=formats[:2],
            ), patch.object(steps, "about_format", return_value=formats[2]):
                with self.assertRaises(Unreadable) as caught:
                    programme.load(root)
                self.assertEqual(caught.exception.code, "bad-programme-file")

    def test_a_team_of_two_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(TWO, encoding="utf-8")
            data = programme.load(root)
            self.assertEqual(data["programme"], "LIB")

    def test_next_refuses_the_one_person_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(ONE, encoding="utf-8")
            (root / "items" / "INIT-LIB-001").mkdir(parents=True)
            err = io.StringIO()
            cwd = Path.cwd()
            try:
                import os
                os.chdir(root)
                with redirect_stdout(io.StringIO()), redirect_stderr(err):
                    code = main(["next", "INIT-LIB-001"])
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 2)
            self.assertIn("bad-programme-file", err.getvalue())


if __name__ == "__main__":
    unittest.main()
