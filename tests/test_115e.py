"""Step 1.15 round two Part 6: the chain and the intakes."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ChainNoScript(unittest.TestCase):
    def test_the_chain_runner_has_no_scripted_answer_writer(self):
        text = (ROOT / "evals/chain.py").read_text(encoding="utf-8")
        self.assertNotIn("def fill_answers", text)
        self.assertNotIn("Answered by", text)
        self.assertNotIn("answer-questions", text)

    def test_three_chain_intakes_exist_and_do_not_say_what_is_missing(self):
        folder = ROOT / "evals/chain"
        found = sorted(p.name for p in folder.glob("intake-*.md"))
        self.assertEqual(found, ["intake-1.md", "intake-2.md", "intake-3.md"])
        for name in found:
            text = (folder / name).read_text(encoding="utf-8").lower()
            self.assertNotIn("not on record", text, name)

    def test_the_chain_has_its_own_programme_file(self):
        path = ROOT / "evals/chain/prayog.toml"
        self.assertTrue(path.is_file())
        text = path.read_text(encoding="utf-8")
        self.assertIn('sponsor = ["asha"]', text)
        example = (ROOT / "examples/prayog.toml").read_text(encoding="utf-8")
        self.assertIn('sponsor = ["asha"]', example)
        self.assertNotIn('sponsor = ["asha", "agent"]', example)

    def test_the_chain_ends_when_next_waits_for_the_person(self):
        text = (ROOT / "evals/chain.py").read_text(encoding="utf-8")
        self.assertIn("confirm", text)
