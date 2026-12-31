"""C5: a made-up lane is added by papers, a skill and a situations entry."""
import hashlib
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog import checker, formats  # noqa: E402
from form_lines import break_line  # noqa: E402
from test_evals_situations import found_cases, required_cases  # noqa: E402

NOTE_FORMAT = """
paper = "note"
version = 1
path = "note.md"
skill = "write-note"
role = "product"
home = "meta"
per = "item"
keeps = "working"
needs = []
blocks = false

[[section]]
key = "points"
title = "Points"
item_id = "PNT-\\\\d{2,}"
fields = ["Says"]

[[attribute]]
id = "NTE-G01"
kind = "guarantee"
rule = "header-field"
fields = ["paper", "format", "id"]
statement = "The header names the paper, its format version and its id."

[[attribute]]
id = "NTE-M01"
kind = "mechanical"
rule = "section-required"
sections = ["points"]
statement = "The paper has a Points section."

[[attribute]]
id = "NTE-M02"
kind = "mechanical"
rule = "item-id"
section = "points"
statement = "Each point has an id of the form PNT-01."

[[attribute]]
id = "NTE-M03"
kind = "mechanical"
rule = "item-field"
section = "points"
fields = ["Says"]
statement = "Each point has Says."

[[attribute]]
id = "NTE-M04"
kind = "mechanical"
rule = "min-items"
section = "points"
min = 1
statement = "The paper has at least one point."
"""

NOTE_PAPER = """+++
paper = "note"
format = 1
id = "INIT-LIB-001"
+++

## Points

### PNT-01 The desk keeps a paper list
- **Says:** The desk keeps a paper list of visits.
"""

SKILL = """---
name: write-note
description: Write a note.
---

Write the note.
"""


def _digest(folder: Path, pattern: str) -> str:
    digest = hashlib.sha256()
    for path in sorted(folder.glob(pattern)):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


class MadeUpLane(unittest.TestCase):
    def test_c1_names_the_cases_the_lane_still_lacks_and_c4_tests_its_form(self):
        prayog_before = _digest(ROOT / "prayog", "*.py")
        evals_before = _digest(ROOT / "evals", "*.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            formats_dir = root / "formats"
            shutil.copytree(ROOT / "formats", formats_dir)
            (formats_dir / "note.toml").write_text(NOTE_FORMAT, encoding="utf-8")
            skill = root / "skills" / "write-note" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(SKILL, encoding="utf-8")
            situations = tomllib.loads((ROOT / "evals" / "situations.toml").read_text(encoding="utf-8"))
            situations["lane"].append({"name": "trial", "papers": ["note"]})
            lane = root / "evals" / "trial"
            lane.mkdir(parents=True)
            needed = {
                name for name in required_cases(situations)
                if name.split("-", 2)[1] == "note"
            }
            found = found_cases(root / "evals", ["trial"])
            missing = sorted(needed - set(found))
            self.assertEqual(
                missing,
                [
                    "check-note-contradiction",
                    "check-note-does-not-add-up",
                    "check-note-dropped",
                    "check-note-faulty-mend",
                    "check-note-owner-bypassed",
                    "check-note-sound",
                    "check-note-undecided",
                    "check-note-unnamed-edge",
                    "check-note-unsourced",
                    "make-note-does-not-add-up",
                    "make-note-dropped",
                    "make-note-faulty-mend",
                    "make-note-owner-bypassed",
                    "make-note-sound",
                    "make-note-undecided",
                    "make-note-unnamed-edge",
                    "make-note-unsourced",
                ],
            )
            original = formats.FORMATS
            formats.FORMATS = formats_dir
            try:
                fmt = formats.load("note")
                paper = root / "note.md"
                paper.write_text(NOTE_PAPER, encoding="utf-8")
                self.assertEqual([f.line() for f in checker.check(paper)], [])
                for attr in fmt["attribute"]:
                    if attr["kind"] == "judgement":
                        continue
                    with self.subTest(line=attr["id"]):
                        paper.write_text(NOTE_PAPER, encoding="utf-8")
                        break_line(paper, fmt, attr)
                        codes = {f.code for f in checker.check(paper)}
                        self.assertEqual(codes, {attr["id"]}, (attr["id"], sorted(codes)))
            finally:
                formats.FORMATS = original
        self.assertEqual(_digest(ROOT / "prayog", "*.py"), prayog_before)
        self.assertEqual(_digest(ROOT / "evals", "*.py"), evals_before)


if __name__ == "__main__":
    unittest.main()
