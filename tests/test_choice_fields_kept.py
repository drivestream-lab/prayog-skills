"""P4: record keeps the four choice fields until a question is confirmed."""
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
"""

STDIN = {
    "skill": "write-requirements",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 2,
    "seconds": None,
    "cost": None,
    "caused_by": None,
    "journey": {
        "member": {
            "first": "REQ-01",
            "first alone": "nothing",
            "when something changes": "REQ-02",
            "when something changes alone": "nothing",
            "when it is late": "REQ-03",
            "when it is late alone": "nothing",
            "when it is not known": "RUL-04",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-02",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-05",
            "when a limit is broken after launch alone": "nothing",
        },
        "staff": {
            "first": "REQ-04",
            "first alone": "nothing",
            "when something changes": "REQ-04",
            "when something changes alone": "nothing",
            "when it is late": "RUL-10",
            "when it is late alone": "nothing",
            "when it is not known": "design",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-04",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-06",
            "when a limit is broken after launch alone": "nothing",
        },
    },
}

FOUR = ("options", "weighing", "recommendation", "reason")


class ChoiceFieldsKept(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.prd = item / "prd.md"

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

    def record(self):
        return self.run_cmd(["record", str(self.prd)], json.dumps(STDIN))

    def latest(self):
        files = sorted((self.root / "runs").rglob("*.json"), key=lambda p: p.name)
        return json.loads(files[-1].read_text(encoding="utf-8"))

    def row(self, ident="OPQ-01"):
        held = self.latest().get("confirmed_choice") or []
        return next(item for item in held if item.get("id") == ident)

    def strip_four(self, text: str) -> str:
        start = text.index("### OPQ-01")
        end = text.index("### OPQ-02")
        block = text[start:end]
        for name in ("Options", "Weighing", "Recommendation", "Reason"):
            lines = []
            skip = False
            for line in block.splitlines(True):
                if line.startswith(f"- **{name}:**"):
                    skip = True
                    continue
                if skip:
                    if line.startswith("- **") or line.startswith("### "):
                        skip = False
                    else:
                        continue
                lines.append(line)
            block = "".join(lines)
        return text[:start] + block + text[end:]

    def confirm_opq01(self):
        text = self.strip_four(self.prd.read_text(encoding="utf-8"))
        text = text.replace(
            "- **Answer:** (a).\n- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-27\n"
            "- **Status:** assumed\n",
            "- **Answer:** No limit in the first release.\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
        )
        text = text.replace("- **Status:** not-known\n", "- **Status:** confirmed\n")
        text = text.replace("- **Status:** agreed-open\n", "- **Status:** confirmed\n")
        if "- **Meanwhile:**" in text:
            lines = []
            skip = False
            for line in text.splitlines(True):
                if line.startswith("- **Meanwhile:**") or line.startswith("- **Look again:**"):
                    skip = True
                    continue
                if skip:
                    if line.startswith("- **") or line.startswith("### "):
                        skip = False
                    else:
                        continue
                lines.append(line)
            text = "".join(lines)
        self.prd.write_text(text, encoding="utf-8")

    def assert_four_held(self):
        row = self.row()
        for key in FOUR:
            self.assertTrue(row.get(key), f"{key} missing: {row}")
        self.assertIn("(a)", row.get("options") or "")

    def test_from_assumed_to_confirmed_the_four_fields_stay_in_the_record(self):
        self.assertEqual(self.record()[0], 0)
        self.assert_four_held()
        time.sleep(1.1)
        self.confirm_opq01()
        self.assertEqual(self.record()[0], 0)
        self.assert_four_held()

    def test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record(self):
        text = self.prd.read_text(encoding="utf-8").replace(
            "- **Status:** assumed\n",
            "- **Status:** not-known\n",
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        self.assertEqual(self.record()[0], 0)
        self.assert_four_held()
        time.sleep(1.1)
        self.confirm_opq01()
        self.assertEqual(self.record()[0], 0)
        self.assert_four_held()

    def test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record(self):
        text = self.prd.read_text(encoding="utf-8").replace(
            "- **Decided by:** product, by an agent, 2026-12-27\n- **Status:** assumed\n",
            "- **Meanwhile:** No extra limit until the owner answers.\n"
            "- **Look again:** after 8 weeks of data\n"
            "- **Decided by:** sponsor, by a person, 2026-12-27\n"
            "- **Status:** agreed-open\n",
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        self.assertEqual(self.record()[0], 0)
        self.assert_four_held()
        time.sleep(1.1)
        self.confirm_opq01()
        self.assertEqual(self.record()[0], 0)
        self.assert_four_held()
