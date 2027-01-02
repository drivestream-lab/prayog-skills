"""N8: nothing is written for the reviewer, and two brought quotations on one line are both found."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import checker  # noqa: E402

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


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class NothingForReviewer(unittest.TestCase):
    def test_both_writers_say_nothing_is_written_for_the_reviewer(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            self.assertIn("nothing is written for the reviewer", text, name)
            self.assertIn("what a reviewer must know stands in the paper", text, name)

    def test_two_brought_quotations_on_one_line_are_both_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
            (root / "runs").mkdir()
            (root / "context").mkdir()
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
            shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
            shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
            shutil.copy(
                ROOT / "evals/prd/base/context/programme.md",
                root / "context" / "programme.md",
            )
            prd = item / "prd.md"
            text = prd.read_text(encoding="utf-8").replace(
                "A member holds at most 2 upcoming bookings (FCT-02).",
                "A member holds at most 2 upcoming bookings (FCT-98) and staff may cancel (FCT-99).\n"
                '- **Source:** brought: "A member holds at most 2 upcoming bookings.", FCT-98, 2026-12-20 '
                'brought: "Staff may cancel any booking.", FCT-99, 2026-12-20',
            )
            prd.write_text(text, encoding="utf-8")
            details = " ".join(f.detail for f in checker.check(prd))
            self.assertNotIn("FCT-98", details)
            self.assertNotIn("FCT-99", details)
