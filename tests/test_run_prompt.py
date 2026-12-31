"""A T3 prompt names the paper or the item that next must be asked about."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import run as runner  # noqa: E402


class RunPrompt(unittest.TestCase):
    def prompt_for(self, case: Path, skill: str) -> str:
        out = Path(tempfile.mkdtemp()) / "run"
        runner.prepare(case, out)
        return (out / "PROMPT.txt").read_text(encoding="utf-8")

    def test_a_context_case_names_the_paper_and_the_review(self):
        text = self.prompt_for(ROOT / "evals/product/check-context-sound.toml", "review-paper")
        self.assertIn("context/programme.md", text)
        self.assertIn("programme-review.md", text)
        self.assertNotIn("next", text)

    def test_an_item_case_asks_next_about_the_item(self):
        text = self.prompt_for(ROOT / "evals/product/check-prd-sound.toml", "review-paper")
        self.assertIn(".prayog/bin/prayog next INIT-LIB-001", text)

    def test_a_shape_case_asks_next_about_the_item(self):
        text = self.prompt_for(ROOT / "evals/product/make-brief-sound.toml", "shape-item")
        self.assertIn(".prayog/bin/prayog next INIT-LIB-001", text)


if __name__ == "__main__":
    unittest.main()
