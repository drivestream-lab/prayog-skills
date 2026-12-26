"""Step 1.15 Part E: the chain writes no scripted answer."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ChainNoScript(unittest.TestCase):
    def test_the_chain_runner_has_no_scripted_answer_writer(self):
        text = (ROOT / "evals/chain.py").read_text(encoding="utf-8")
        self.assertNotIn("def fill_answers", text)
        self.assertNotIn("Answered by", text)

    def test_three_chain_intakes_exist(self):
        folder = ROOT / "evals/chain"
        found = sorted(p.name for p in folder.glob("intake-*.md"))
        self.assertEqual(found, ["intake-1.md", "intake-2.md", "intake-3.md"])
