"""prayog claim refuses what it does not take, instead of reading it as the item id (walk 216, L15)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def claim(*args: str, cwd: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "claim", *args], cwd=cwd,
                          capture_output=True, text=True)


class ClaimArgs(unittest.TestCase):
    def test_an_unknown_flag_is_refused_not_taken_as_the_id(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = claim("write-prd", "--model", "claude-opus-5-5", cwd=d)
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("refused --model", r.stdout)
            self.assertEqual(subprocess.run(["git", "-C", d, "config", "--get-regexp", "^prayog"],
                                            capture_output=True, text=True).stdout, "")

    def test_a_value_that_is_no_item_id_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = claim("write-prd", "not an id!", cwd=d)
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("is not an item id", r.stdout)


if __name__ == "__main__":
    unittest.main()
