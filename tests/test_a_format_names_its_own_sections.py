"""check refuses a format whose rule names a section that this format does not define."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from prayog import checker, formats
from prayog.paper import Unreadable

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "evals" / "prd" / "base" / "items" / "INIT-LIB-001" / "prd.md"


class AFormatNamesItsOwnSections(unittest.TestCase):
    def test_a_misspelt_section_name_is_refused(self):
        with tempfile.TemporaryDirectory() as held:
            there = Path(held) / "formats"
            shutil.copytree(formats.FORMATS, there)
            path = there / "prd.toml"
            text = path.read_text(encoding="utf-8")
            right = 'section = "questions"'
            self.assertIn(right, text)
            path.write_text(text.replace(right, 'section = "questoins"', 1), encoding="utf-8")
            with mock.patch.object(formats, "FORMATS", there):
                with self.assertRaises(Unreadable) as said:
                    checker.check(PAPER)
            self.assertIn("questoins", str(said.exception))


if __name__ == "__main__":
    unittest.main()
