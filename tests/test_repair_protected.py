"""P5: a repair may not touch protected words, even through a field name."""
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

QUESTION = """
## Open questions

### OPQ-01 How many rooms a member may book
- **Owner:** sponsor
- **Kind:** choice
- **Answer:** Members may book two rooms.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""


class RepairProtected(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        self.brief = item / "brief.md"
        self.review = item / "brief-review.md"
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text + QUESTION, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write_review(self, replace, with_):
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            'round = 1\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n"
            "### FND-01 Settled words\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"rooms\"\n"
            "- **Why:** OPQ-01 already settles this.\n- **Status:** open\n"
            f"- **Replace:** {replace}\n- **With:** {with_}\n",
            encoding="utf-8",
        )

    def codes(self):
        return {f.code for f in checker.check(self.review)}

    def test_replace_that_names_the_answer_field_is_reported(self):
        self.write_review(
            "**Answer:** Members may book two rooms.",
            "**Answer:** Members may book one room.",
        )
        self.assertIn("REV-M09", self.codes())

    def test_replace_of_the_decider_words_is_reported(self):
        self.write_review(
            "sponsor, by a person, 2026-12-28",
            "product, by an agent, 2026-12-28",
        )
        self.assertIn("REV-M09", self.codes())

    def test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten(self):
        text = self.brief.read_text(encoding="utf-8").replace("Today 0 in 100", "Today none in 100")
        self.brief.write_text(text, encoding="utf-8")
        self.assertNotRegex(self.brief.read_text(encoding="utf-8"), r"(?<!\d)0(?!\d)")
        self.write_review(
            "because those need a separate policy review.",
            "because those need a separate policy review of 0 days.",
        )
        self.assertIn("REV-M09", self.codes())

    def test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported(self):
        self.write_review(
            "choice\n- **Answer:** Members may book two rooms.",
            "choice\n- **Answer:** Members may book one room.",
        )
        self.assertIn("REV-M09", self.codes())
