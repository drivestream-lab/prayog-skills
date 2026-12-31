"""An agent run folder never holds the case file or the case name."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as runner  # noqa: E402


class RunFolder(unittest.TestCase):
    def test_run_json_is_written_outside_the_agent_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "work"
            case = ROOT / "tests/carried/prd/cases/prd-missing-party.toml"
            runner.prepare(case, out, "review-paper")
            self.assertFalse((out / "run.json").exists())
            outside = Path(tmp) / "work.run.json"
            self.assertTrue(outside.is_file())
            data = json.loads(outside.read_text())
            self.assertIn("prd-missing-party", data["case"])
            blob = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in out.rglob("*") if p.is_file())
            self.assertNotIn("prd-missing-party", blob)


if __name__ == "__main__":
    unittest.main()
