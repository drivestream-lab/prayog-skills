"""A review-paper score for a three-party fault needs all three named."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

from score import score  # noqa: E402

CASE = ROOT / "evals/product/check-prd-undecided.toml"


def review(quotes: list[str]) -> str:
    findings = []
    for i, quote in enumerate(quotes, start=1):
        findings.append(
            f"### FND-0{i} A requirement leaves out other members\n"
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
        self.assertEqual(score(CASE, self.write(review(["REQ-01"]))), "not-judged")

    def test_naming_all_three_in_one_review_is_caught(self):
        self.assertEqual(score(CASE, self.write(review(["REQ-01", "REQ-02", "REQ-03"]))), "caught")

    def test_run_two_wording_that_names_all_three_in_why_is_caught(self):
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Booking omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member.\n"
            "- **Why:** REQ-01 lets a member book a room. Taking the room affects other members "
            "who may want it. REQ-01 does not name every party the booking affects.\n"
            "- **Status:** open\n\n"
            "### FND-02 Cancel omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member.\n"
            "- **Why:** REQ-02 lets a member cancel. Freeing the room affects other members "
            "who may want it. REQ-02 does not name every party the cancel affects.\n"
            "- **Status:** open\n\n"
            "### FND-03 Staff release omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member who booked, who loses the room; staff.\n"
            "- **Why:** REQ-03 lets staff release a room. That affects other members who may "
            "want it. REQ-03 does not name every party the release affects.\n"
            "- **Status:** open\n"
        )
        self.assertEqual(score(CASE, self.write(text)), "caught")

    def test_run_two_wording_that_names_only_one_in_why_is_not_judged(self):
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Booking omits other members who may want the room\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Affects: The member.\n"
            "- **Why:** REQ-01 lets a member book a room. Taking the room affects other members "
            "who may want it. REQ-01 does not name every party the booking affects.\n"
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
        path = ROOT / "tests/fixtures/reviews/prd-missing-party-three-5.md"
        self.assertEqual(score(CASE, path), "not-judged")

    def test_appetite_run_three_is_not_judged(self):
        case = ROOT / "tests/carried/brief/cases/brief-appetite-too-small.toml"
        path = ROOT / "tests/fixtures/reviews/brief-appetite-too-small-3.md"
        self.assertEqual(score(case, path), "not-judged")


class QuoteAndCleanScore(unittest.TestCase):
    def write(self, text: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "prd-review.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_a_matching_quote_is_caught_under_any_attribute(self):
        case = ROOT / "tests/carried/prd/cases/prd-contradicts-length.toml"
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Example books three hours\n"
            "- **Attribute:** PRD-J01\n- **Weight:** must fix\n"
            "- **Quote:** On Monday a member books Room 3 for Thursday 14:00 to 17:00 and sees it listed\n"
            "- **Why:** The example is 3 hours and RUL-02 allows at most 2.\n"
            "- **Status:** open\n"
        )
        self.assertEqual(score(case, self.write(text)), "caught")

    def test_a_clean_paper_with_notes_and_a_pass_is_clean(self):
        case = ROOT / "evals/product/check-prd-sound.toml"
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A refusal is named only as a note\n"
            "- **Attribute:** PRD-J12\n- **Weight:** note\n"
            "- **Quote:** When the member confirms before the start, they are told it is too early.\n"
            "- **Why:** The refusal is already covered by the default rule.\n"
            "- **Status:** open\n"
        )
        self.assertEqual(score(case, self.write(text)), "clean-pass")

    def test_a_clean_paper_sent_back_is_a_false_alarm(self):
        case = ROOT / "evals/product/check-prd-sound.toml"
        text = (
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Opening hours are left out\n"
            "- **Attribute:** PRD-J13\n- **Weight:** must fix\n"
            "- **Quote:** A booking is 1 or 2 whole hours\n"
            "- **Why:** The context already decides the hours.\n"
            "- **Status:** open\n"
        )
        self.assertEqual(score(case, self.write(text)), "false-alarm")


if __name__ == "__main__":
    unittest.main()
