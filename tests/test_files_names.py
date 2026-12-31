"""Names: a test file is named after a command or a file, never a walk, a step or a date."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^test_[a-z0-9]+(?:_[a-z0-9_]+)?\.py$")
FORBIDDEN = re.compile(r"(^|_)(walk|step)(_|$)|20\d{2}|_\d{3}(_|$)", re.I)


class TestFileNames(unittest.TestCase):
    def test_each_test_file_follows_the_name_rule(self):
        files = sorted((ROOT / "tests").glob("test_*.py"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(name=path.name):
                self.assertRegex(path.name, NAME)
                self.assertIsNone(FORBIDDEN.search(path.stem), path.name)


if __name__ == "__main__":
    unittest.main()
