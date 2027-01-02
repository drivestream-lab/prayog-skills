"""Five behaviours next is asked to hold, each through next."""
import json
import unittest

from tests.test_place import BRIEF_STDIN, PASS_REVIEW, PlaceCase


CONTEXT_REVIEW = (
    '+++\npaper = "review"\nformat = 1\nof = "programme"\nround = 1\n'
    'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n'
)


class NextHoldsTheseFive(PlaceCase):
    def test_a_first_paper_from_the_intake_alone(self):
        self.brief.unlink()
        got = self.next_json()
        self.assertEqual(got.get("place"), "make")
        self.assertEqual((got.get("step") or {}).get("skill"), "shape-item")

    def test_the_intake_is_among_the_inputs_of_a_brief_review(self):
        self.hand_over()
        got = self.next_json()
        self.assertEqual((got.get("step") or {}).get("skill"), "review-paper")
        inputs = (got.get("step") or {}).get("inputs") or []
        self.assertTrue(
            any(name.endswith("intake.md") for name in inputs),
            inputs,
        )

    def test_a_standing_paper_in_review_is_asked_by_its_path(self):
        path = self.root / "context" / "programme.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"'),
            encoding="utf-8",
        )
        code, out, err = self.run_cmd(["next", "context/programme.md", "--json"])
        self.assertEqual(code, 0, err + out)
        got = json.loads(out)
        self.assertEqual(got.get("place"), "check")
        self.assertEqual((got.get("step") or {}).get("skill"), "review-paper")

    def test_next_lists_before_go_live_yes(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Before go-live:** not said",
            "- **Before go-live:** yes",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.hand_over()
        self.review_pass()
        got = self.next_json()
        listed = got.get("list") or []
        self.assertTrue(
            any(row.get("from") == "go-live" and row.get("id") == "OUT-01" for row in listed),
            listed,
        )
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("go-live", out)
        self.assertIn("OUT-01", out)

    def test_a_standing_paper_that_passed_is_not_offered_again(self):
        path = self.root / "context" / "programme.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"'),
            encoding="utf-8",
        )
        given = dict(BRIEF_STDIN, skill="none")
        code, out, err = self.run_cmd(["record", str(path)], json.dumps(given))
        self.assertEqual(code, 0, err + out)
        review = self.root / "context" / "programme-review.md"
        review.write_text(CONTEXT_REVIEW, encoding="utf-8")
        given = dict(BRIEF_STDIN, skill="review-paper")
        code, out, err = self.run_cmd(["record", str(review)], json.dumps(given))
        self.assertEqual(code, 0, err + out)
        code, out, err = self.run_cmd(["next", "context/programme.md", "--json"])
        self.assertEqual(code, 0, err + out)
        got = json.loads(out)
        skill = (got.get("step") or {}).get("skill")
        self.assertNotEqual(skill, "review-paper", got)


if __name__ == "__main__":
    unittest.main()
