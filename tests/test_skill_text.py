"""What a skill tells the person running it at the points the contract cannot check by itself."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class TextTest(unittest.TestCase):
    def test_sign_gate_says_when_to_run_the_spec_receipt(self) -> None:
        text = (ROOT / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("**before the drop commit**", text)
        import inspect
        from prayog.commands import receipt
        self.assertIn("run this check on its pre-drop commit", inspect.getsource(receipt))

    def test_build_task_says_learn_the_harness_from_tests(self) -> None:
        text = (ROOT / "skills" / "build-task" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Learn the test harness (the app factory, clients, fixtures) from `tests/`", text)

    def test_an_outcome_the_workflow_does_not_declare_is_refused(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        table = "## Outcome\n\n| Facts | `handoff.outcome` |\n|---|---|\n| a question is unanswered | `needs-input` |\n" \
                "| otherwise | `pass` |\n\n## Checks\n"
        errors: list[str] = []
        prove_skills.prove_outcomes_declared("x", table, {"pass": "y", "findings": "x", "failed": "stop"}, errors)
        self.assertTrue(any("writes `needs-input`, which the workflow does not declare" in e for e in errors), errors)
        self.assertTrue(any("declares `findings`" in e for e in errors), errors)
        errors = []
        prove_skills.prove_outcomes_declared("x", table, {"pass": "y", "needs-input": "x", "failed": "stop"}, errors)
        self.assertEqual(errors, [])
        judged = table.replace("## Outcome\n", "## Outcome (derived, never chosen)\n")
        self.assertEqual(prove_skills.outcome_table(judged), ["needs-input", "pass"])


if __name__ == "__main__":
    unittest.main()
