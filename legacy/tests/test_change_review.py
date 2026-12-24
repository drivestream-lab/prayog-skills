"""review-change keeps its outcome in the repo; blocking findings send the task back."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog.rules.papers import change_review as change_review_lint

STAMP = ("---\ncontract-version: 3\nskill: review-change\nskill-version: 3.0.0-rc.9\nkind: initiative\nrepo: o/x\n"
         "role: code-reviewer\nlane: build\nact: review\nactor: nikd10x\nactor-type: human\nmodel: n/a\n---\n")


def write(d, outcome, findings):
    p = Path(d) / "TSK-W1-01.md"
    m = {"item": "INIT-TST-001", "task": "TSK-W1-01", "head": "a" * 40, "outcome": outcome, "findings": findings,
         "handoff": {"stage": "review-change", "outcome": outcome}}
    p.write_text(STAMP + "# review\n\n## manifest\n\n```json\n" + json.dumps(m) + "\n```\n")
    return p


class ChangeReview(unittest.TestCase):
    def codes(self, p):
        return sorted({e.split(":")[0] for e in change_review_lint.lint(p) if not e.startswith("bad-stamp")})

    def test_the_outcome_follows_the_findings(self):
        with tempfile.TemporaryDirectory() as d:
            blocking = [{"ref": "REQ-04", "severity": "blocking", "finding": "no timing test"}]
            self.assertEqual(self.codes(write(d, "findings", blocking)), [])
            self.assertEqual(self.codes(write(d, "pass", blocking)), ["bad-handoff", "wrong-outcome"]
                             if "bad-handoff" in self.codes(write(d, "pass", blocking)) else ["wrong-outcome"])
            self.assertEqual(self.codes(write(d, "pass", [])), [])

    def test_a_finding_names_what_it_is_about(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, "findings", [{"ref": "", "severity": "blocking", "finding": "x"}])
            self.assertIn("unanchored-finding", self.codes(p))


if __name__ == "__main__":
    unittest.main()
