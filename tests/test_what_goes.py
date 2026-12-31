"""D3: the proofs, the extra turn, Replace and With, and the old next keys go."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402
from prayog import formats  # noqa: E402

PROGRAMME = """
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


class WhatGoes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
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

    def test_next_json_has_the_new_keys_and_not_the_old(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(set(data), {"place", "step", "waits", "list"})
        self.assertIn(data["place"], ("make", "check", "settle", "approve", "done"))
        if data["step"] is not None:
            self.assertEqual(
                set(data["step"]),
                {"skill", "role", "by", "paper", "inputs", "output", "capabilities", "later"},
            )
            self.assertIn(data["step"]["by"], ("any", "person"))
        for key in ("skill", "role", "output", "stopped", "holds_approval", "listed", "confirm"):
            self.assertNotIn(key, data)

    def test_the_review_format_has_no_replace_or_with(self):
        fmt = formats.load("review")
        fields = []
        for section in fmt.get("section") or []:
            fields.extend(section.get("fields") or [])
        self.assertNotIn("Replace", fields)
        self.assertNotIn("With", fields)
        ids = [attr["id"] for attr in fmt.get("attribute") or []]
        self.assertNotIn("REV-M09", ids)
        rules = [attr.get("rule") for attr in fmt.get("attribute") or []]
        self.assertNotIn("repair-pair", rules)

    def test_skills_do_not_ask_for_replace_and_with(self):
        for path in (ROOT / "skills").glob("*/SKILL.md"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Replace and With", text, path.name)
            self.assertNotIn("exact repair", text, path.name)

    def test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair(self):
        from prayog.place import text_sha
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "w.json").write_text(json.dumps({
            "at": "2026-12-27T10:00:00Z", "skill": "shape-item", "item": "INIT-LIB-001",
            "paper": "brief", "outcome": "pass", "text_sha": text_sha(self.brief),
        }) + "\n", encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        (folder / "r.json").write_text(json.dumps({
            "at": "2026-12-27T10:00:01Z", "skill": "review-paper", "item": "INIT-LIB-001",
            "paper": "brief", "outcome": "pass", "text_sha": text_sha(self.brief),
        }) + "\n", encoding="utf-8")
        text = self.brief.read_text(encoding="utf-8").replace(
            "Two desk staff leave in February.",
            "Two desk staff leave in March.",
        )
        self.brief.write_text(text, encoding="utf-8")
        (folder / "w2.json").write_text(json.dumps({
            "at": "2026-12-27T10:00:02Z", "skill": "shape-item", "item": "INIT-LIB-001",
            "paper": "brief", "outcome": "pass", "text_sha": text_sha(self.brief),
        }) + "\n", encoding="utf-8")
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["place"], "check")
        self.assertEqual((data.get("step") or {}).get("skill"), "review-paper")

    def test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn(self):
        from prayog.place import text_sha
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "w.json").write_text(json.dumps({
            "at": "2026-12-27T10:00:00Z", "skill": "shape-item", "item": "INIT-LIB-001",
            "paper": "brief", "outcome": "pass", "text_sha": text_sha(self.brief),
        }) + "\n", encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A note\n- **Attribute:** BRF-J04\n"
            "- **Weight:** note\n- **Quote:** Staff can still step in\n"
            "- **Why:** Say who is told.\n- **Rule:** Tell the member.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        (folder / "r.json").write_text(json.dumps({
            "at": "2026-12-27T10:00:01Z", "skill": "review-paper", "item": "INIT-LIB-001",
            "paper": "brief", "outcome": "pass", "text_sha": text_sha(self.brief),
        }) + "\n", encoding="utf-8")
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["place"], "approve")
        self.assertTrue(any(row.get("from") == "note" and row.get("id") == "FND-01" for row in data["list"]))
        self.assertEqual((data.get("step") or {}).get("skill"), "shape-item")


if __name__ == "__main__":
    unittest.main()
