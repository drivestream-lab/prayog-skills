"""Kept T3 runs hold the papers and mount.json, not the mounted harness."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEPT = ROOT / "docs" / "phases" / "scratch.1-runs" / "after-cc"


class KeptRuns(unittest.TestCase):
    def test_kept_after_cc_runs_keep_only_mount_json_from_the_harness(self):
        self.assertTrue(KEPT.is_dir())
        mounts = list(KEPT.glob("**/.prayog/mount.json"))
        self.assertTrue(mounts)
        extras = [
            path for path in KEPT.glob("**/.prayog/**/*")
            if path.is_file() and path.name != "mount.json"
        ]
        self.assertEqual(extras, [])
        self.assertEqual(list(KEPT.glob("**/.claude/**/*")), [])
        self.assertEqual(list(KEPT.glob("**/.github/**/*")), [])


if __name__ == "__main__":
    unittest.main()
