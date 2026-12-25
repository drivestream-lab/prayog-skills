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

    def test_naming_only_one_of_three_is_missed(self):
        self.assertEqual(score(CASE, self.write(review(["R-01"]))), "missed")

    def test_naming_all_three_in_one_review_is_caught(self):
        self.assertEqual(score(CASE, self.write(review(["R-01", "R-02", "R-03"]))), "caught")


if __name__ == "__main__":
    unittest.main()
