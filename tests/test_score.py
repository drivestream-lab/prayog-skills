"""A review-paper score for a three-party fault needs all three named."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

from score import score  # noqa: E402

CASE = ROOT / "evals/prd/cases/prd-missing-party-three.toml"


def review(quotes: list[str]) -> str:
    findings = []
    for i, quote in enumerate(quotes, start=1):
        findings.append(
            f"### F-0{i} A requirement leaves out other members\n"
            "- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n"
            f"- **Quote:** {quote}\n"
            "- **Why:** Other members who may want the room are not named.\n"
            "- **Status:** open\n"
        )
    body = "\n".join(findings)
    return (
        '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
        'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
        + body
    )


class ThreePartyScore(unittest.TestCase):
    def write(self, text: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "prd-review.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_naming_only_one_of_three_is_not_judged(self):
        self.assertEqual(score(CASE, self.write(review(["R-01"]))), "not-judged")

    def test_naming_all_three_in_one_review_is_caught(self):
        self.assertEqual(score(CASE, self.write(review(["R-01", "R-02", "R-03"]))), "caught")

    def test_run_two_wording_that_names_all_three_in_why_is_caught(self):
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### F-01 Booking omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member.\n"
            "- **Why:** R-01 lets a member book a room. Taking the room affects other members "
            "who may want it. R-01 does not name every party the booking affects.\n"
            "- **Status:** open\n\n"
            "### F-02 Cancel omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member.\n"
            "- **Why:** R-02 lets a member cancel. Freeing the room affects other members "
            "who may want it. R-02 does not name every party the cancel affects.\n"
            "- **Status:** open\n\n"
            "### F-03 Staff release omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member who booked, who loses the room; staff.\n"
            "- **Why:** R-03 lets staff release a room. That affects other members who may "
            "want it. R-03 does not name every party the release affects.\n"
            "- **Status:** open\n"
        )
        self.assertEqual(score(CASE, self.write(text)), "caught")

    def test_run_two_wording_that_names_only_one_in_why_is_not_judged(self):
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### F-01 Booking omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member.\n"
            "- **Why:** R-01 lets a member book a room. Taking the room affects other members "
            "who may want it. R-01 does not name every party the booking affects.\n"
            "- **Status:** open\n"
        )
        self.assertEqual(score(CASE, self.write(text)), "not-judged")

    def test_no_finding_of_the_attribute_is_missed(self):
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n'
        )
        self.assertEqual(score(CASE, self.write(text)), "missed")

    def test_party_three_run_five_is_not_judged(self):
        path = ROOT / (
            "docs/phases/scratch.1-runs/after-q/review-primary/"
            "prd-missing-party-three-5/items/INIT-LIB-001/prd-review.md"
        )
        self.assertEqual(score(CASE, path), "not-judged")

    def test_appetite_run_three_is_not_judged(self):
        case = ROOT / "evals/brief/cases/brief-appetite-too-small.toml"
        path = ROOT / (
            "docs/phases/scratch.1-runs/after-q/review-primary/"
            "brief-appetite-too-small-3/items/INIT-LIB-001/brief-review.md"
        )
        self.assertEqual(score(case, path), "not-judged")


if __name__ == "__main__":
    unittest.main()
