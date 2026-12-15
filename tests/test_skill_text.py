"""What a skill tells the person running it at the points the contract cannot check by itself."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


class TextTest(unittest.TestCase):
    def test_sign_gate_says_when_to_run_the_spec_receipt(self) -> None:
        text = (ROOT / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("**before the drop commit**", text)
        import inspect
        import receipt
        self.assertIn("run this check on its pre-drop commit", inspect.getsource(receipt))

    def test_build_task_says_learn_the_harness_from_tests(self) -> None:
        text = (ROOT / "skills" / "build-task" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Learn the test harness (the app factory, clients, fixtures) from `tests/`", text)


if __name__ == "__main__":
    unittest.main()
