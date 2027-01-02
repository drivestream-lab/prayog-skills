"""An agent run folder never holds the case file or the case name."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as runner  # noqa: E402


class RunFolder(unittest.TestCase):
    def test_the_agent_folder_holds_neither_the_case_file_nor_the_case_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "work"
            case = ROOT / "evals/product/check-prd-undecided.toml"
            runner.prepare(case, out)
            self.assertFalse((out / "check-prd-undecided.toml").exists())
            blob = "\n".join(
                p.read_text(encoding="utf-8", errors="ignore")
                for p in out.rglob("*") if p.is_file()
            )
            self.assertNotIn("check-prd-undecided", blob)
            prompt = (out / "PROMPT.txt").read_text(encoding="utf-8")
            self.assertNotIn("check-prd-undecided", prompt)
            self.assertNotIn("three requirements", prompt)


if __name__ == "__main__":
    unittest.main()
