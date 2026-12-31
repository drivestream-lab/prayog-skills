"""D1: a case starts at its own step, and next names the skill of that case."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import run as runner  # noqa: E402

LANE = ROOT / "evals" / "product"


def cases() -> list[Path]:
    return sorted(LANE.glob("*.toml"))


def skill_named(text: str, skill: str) -> bool:
    return any(
        line.startswith(skill + " ") or line.startswith(skill + "(")
        for line in text.splitlines()
    )


class CaseStartsAtItsStep(unittest.TestCase):
    def test_each_prepared_case_names_the_skill_of_that_step(self):
        found = cases()
        self.assertEqual(len(found), 45)
        for path in found:
            with self.subTest(case=path.stem), tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "w"
                meta = runner.prepare(path, out)
                skill = meta["skill"]
                prompt = (out / "PROMPT.txt").read_text(encoding="utf-8")
                paper = path.stem.split("-", 2)[1]
                if paper == "context":
                    self.assertIn(skill, prompt)
                    self.assertIn("context/programme.md", prompt)
                    self.assertIn("programme-review.md", prompt)
                    self.assertNotIn("next", prompt)
                    continue
                proc = subprocess.run(
                    [str(out / ".prayog" / "bin" / "prayog"), "next", runner.next_arg(out)],
                    cwd=out, capture_output=True, text=True,
                )
                self.assertTrue(
                    skill_named(proc.stdout, skill),
                    (path.stem, skill, proc.stdout),
                )


if __name__ == "__main__":
    unittest.main()
