"""Held-back cases pass the command clean. They are not used while tuning."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402

HELD = sorted((ROOT / "evals" / "held").glob("*/cases/*.toml"))


class HeldCases(unittest.TestCase):
    def test_held_cases_exist(self):
        self.assertTrue(HELD)

    def test_each_held_case_passes_the_command_clean(self):
        for case in HELD:
            with self.subTest(case=case.name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(case, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [])


if __name__ == "__main__":
    unittest.main()
