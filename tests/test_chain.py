"""The one runner takes a case, a lane, or a step of a lane."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import run as runner  # noqa: E402


class ChainRunner(unittest.TestCase):
    def test_a_lane_lists_its_cases_from_the_folder(self):
        found = runner.cases_of("product")
        self.assertEqual(len(found), 45)
        self.assertTrue(all(path.suffix == ".toml" for path in found))

    def test_a_step_of_a_lane_lists_only_that_step(self):
        found = runner.cases_of("product/make")
        self.assertTrue(found)
        self.assertTrue(all(path.stem.startswith("make-") for path in found))

    def test_the_runner_writes_no_answer(self):
        text = (ROOT / "evals/run.py").read_text(encoding="utf-8")
        self.assertNotIn("def fill_answers", text)
        self.assertNotIn("cursor-agent", text)


if __name__ == "__main__":
    unittest.main()
