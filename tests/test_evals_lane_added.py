"""C5: a made-up lane is added by papers, a skill and a situations entry."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402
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

WALK_FORMAT = """
paper = "note"
version = 1
path = "items/{id}/note.md"
skill = "write-note"
role = "product"
home = "meta"
per = "item"
keeps = "record"
needs = []
blocks = false

[[section]]
key = "points"
title = "Points"
item_id = "PNT-\\\\d{2,}"
fields = ["Says"]

[[section]]
key = "questions"
title = "Open questions"
item_id = "OPQ-\\\\d{2,}"
fields = ["Owner", "Kind"]

[[attribute]]
id = "NTE-G01"
kind = "guarantee"
rule = "header-field"
fields = ["paper", "format", "id", "status"]
statement = "The header names the paper, its format version, its id and its status."

[[attribute]]
id = "NTE-G02"
kind = "guarantee"
rule = "header-vocab"
field = "status"
values = ["draft", "in-review", "approved"]
statement = "The status is draft, in-review or approved."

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

WALK_PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]
senior-product = ["ravi", "agent"]

[limits]
review_rounds = 2
"""

NOTE_DRAFT = """+++
paper = "note"
format = 1
id = "INIT-LIB-001"
status = "draft"
+++

## Points

### PNT-01 The desk keeps a paper list
- **Says:** The desk keeps a paper list of visits.
"""

STDIN_WRITE = {
    "skill": "write-note",
    "model": "test-model",
    "outcome": "pass",
    "seconds": 1,
    "cost": None,
    "caused_by": None,
}
STDIN_REVIEW = dict(STDIN_WRITE, skill="review-paper")
STDIN_SETTLE = dict(STDIN_WRITE, skill="settle-paper")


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

    def test_d6_the_made_up_lane_walks_from_make_to_done(self):
        prayog_before = _digest(ROOT / "prayog", "*.py")
        self._walk(settle=False)
        self._walk(settle=True)
        self.assertEqual(_digest(ROOT / "prayog", "*.py"), prayog_before)

    def _walk(self, settle):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            formats_dir = root / "formats"
            formats_dir.mkdir()
            shutil.copy(ROOT / "formats" / "review.toml", formats_dir / "review.toml")
            (formats_dir / "note.toml").write_text(WALK_FORMAT, encoding="utf-8")
            (root / "prayog.toml").write_text(WALK_PROGRAMME, encoding="utf-8")
            (root / "runs").mkdir()
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            note = item / "note.md"
            review = item / "note-review.md"
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "ravi"], cwd=root, check=True, capture_output=True)
            original = formats.FORMATS
            formats.FORMATS = formats_dir
            try:
                first = self._next(root)
                self.assertEqual(first.get("place"), "make", first)
                self.assertEqual((first.get("step") or {}).get("skill"), "write-note")
                note.write_text(NOTE_DRAFT, encoding="utf-8")
                self._record(root, note, STDIN_WRITE)
                note.write_text(NOTE_DRAFT.replace('status = "draft"', 'status = "in-review"'), encoding="utf-8")
                self._record(root, note, STDIN_WRITE)
                checked = self._next(root)
                self.assertEqual(checked.get("place"), "check", checked)
                if settle:
                    self._review(review, 1, "send-back", MUST_FIX)
                    self._record(root, review, dict(STDIN_REVIEW, outcome="findings"))
                    note.write_text(
                        note.read_text(encoding="utf-8").replace(
                            "The desk keeps a paper list of visits.",
                            "The desk keeps a paper list of visits at the door.",
                        ),
                        encoding="utf-8",
                    )
                    self._record(root, note, dict(STDIN_WRITE, tried=[{
                        "id": "PNT-01",
                        "case": "the list names the door",
                        "result": "pass",
                        "against": "The desk keeps a paper list of visits at the door.",
                    }]))
                    self._review(review, 2, "send-back", MUST_FIX)
                    self._record(root, review, dict(STDIN_REVIEW, outcome="findings"))
                    settling = self._next(root)
                    self.assertEqual(settling.get("place"), "settle", settling)
                    text = review.read_text(encoding="utf-8").replace(
                        "- **Status:** open\n",
                        "- **Status:** open\n- **Settled:** fix: name the door\n"
                        "- **Settled by:** senior-product, by a person, 2026-12-28\n",
                    )
                    review.write_text(text, encoding="utf-8")
                    self._override(root, review)
                    note.write_text(
                        note.read_text(encoding="utf-8").replace(
                            "The desk keeps a paper list of visits at the door.",
                            "The desk keeps a paper list of visits at the door, named. FND-01",
                        ),
                        encoding="utf-8",
                    )
                    review.write_text(
                        review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** fixed\n", 1),
                        encoding="utf-8",
                    )
                    self._record(root, note, dict(STDIN_WRITE, tried=[{
                        "id": "PNT-01",
                        "case": "the order is carried out",
                        "result": "pass",
                        "against": "FND-01 The desk keeps a paper list of visits at the door, named.",
                    }]))
                    self._review(review, 1, "pass", "")
                    self._record(root, review, STDIN_REVIEW)
                else:
                    self._review(review, 1, "pass", "")
                    self._record(root, review, STDIN_REVIEW)
                approved = self._next(root)
                self.assertEqual(approved.get("place"), "approve", approved)
                note.write_text(
                    note.read_text(encoding="utf-8").replace('status = "in-review"', 'status = "approved"'),
                    encoding="utf-8",
                )
                self._record(root, note, STDIN_WRITE)
                done = self._next(root)
                self.assertEqual(done.get("place"), "done", done)
            finally:
                formats.FORMATS = original

    def _next(self, root):
        code, out, err = self._cmd(root, ["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def _record(self, root, path, given):
        code, out, err = self._cmd(root, ["record", str(path)], json.dumps(given))
        self.assertEqual(code, 0, err + out)

    def _override(self, root, path):
        code, out, err = self._cmd(root, ["record", str(path), "--override", "settled"])
        self.assertEqual(code, 0, err + out)

    def _review(self, path, rnd, verdict, findings):
        path.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "note"\n'
            f'round = {rnd}\nverdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + findings,
            encoding="utf-8",
        )

    def _cmd(self, root, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()


MUST_FIX = (
    "### FND-01 The door is missing\n- **Attribute:** NTE-M01\n"
    "- **Weight:** must fix\n- **Quote:** The desk keeps a paper list\n"
    "- **Why:** The note does not say where the list is kept.\n- **Status:** open\n"
)


if __name__ == "__main__":
    unittest.main()
