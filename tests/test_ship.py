"""What ships is exactly what release.json lists, and no shipped file names an installer."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHIP_ROOTS = ("bin", "prayog", "formats", "skills", "workflows", "examples")
NEVER = ("tests", "evals", "docs")


class ShipList(unittest.TestCase):
    def setUp(self):
        self.release = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
        self.listed = set(self.release["files"])

    def test_listed_files_exist(self):
        for name in self.listed:
            self.assertTrue((ROOT / name).is_file(), name)

    def test_shipped_folders_hold_only_listed_files(self):
        found = set()
        for folder in SHIP_ROOTS:
            base = ROOT / folder
            if not base.exists():
                continue
            for path in base.rglob("*"):
                if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix != ".pyc":
                    found.add(str(path.relative_to(ROOT)))
        extra = sorted(found - self.listed)
        missing_from_disk = sorted(n for n in self.listed if n.split("/")[0] in SHIP_ROOTS and n not in found)
        self.assertEqual(extra, [])
        self.assertEqual(missing_from_disk, [])

    def test_the_list_names_nothing_from_tests_evals_or_docs(self):
        for name in self.listed:
            self.assertNotIn(name.split("/")[0], NEVER, name)

    def test_no_shipped_file_names_an_installer(self):
        for name in self.listed:
            text = (ROOT / name).read_text(encoding="utf-8", errors="replace")
            self.assertNotIn("launchpad", text.lower(), name)


if __name__ == "__main__":
    unittest.main()
