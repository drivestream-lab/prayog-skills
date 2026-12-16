"""A rival does the same job: what an earlier candidate's answers settled is carried, never asked twice. Only what
the rival's shape changes (its `reopens`) and what it newly raises is asked."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import readiness as readiness_lint

FX = ROOT / "tests" / "fixtures" / "readiness" / "good-scoped-answer"
ID = "INIT-FX-030"

ASKED_AGAIN = """
## Q3 — Is the history wanted · round 2, 2 of 2

- question: Do returning visitors want to re-check a past name (assumption ASM-01), on candidate 2?
- scenario: Candidate 2 rests on ASM-01 as candidate 1 does.
- example: A visitor comes back and picks a name they checked before.
- recommendation: A — accepted risk, as before.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | closes | pros | cons |
|---|---|---|---|---|
| **A** | Accepted risk | accepted-risk | known | unproven |
| **B** | Confirmed | confirmed | settled | needs a check |

- raiser: product-manager
- blocks: false
- kind: assumption
- answer: A — Accepted risk
- answered-by: owner
- round: 2
- applies-to: 2
"""

SETTLED_FIRST = ASKED_AGAIN.replace("Q3 — Is the history wanted · round 2, 2 of 2", "Q0 — Is the history wanted · round 1, 1 of 1") \
    .replace("on candidate 2?", "on candidate 1?").replace("- round: 2", "- round: 1").replace("- applies-to: 2", "- applies-to: 1")


class RivalCarries(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "fx")
        self.docs = self.d / "fx" / "docs"
        self.c1, self.c2 = (self.docs / "prd" / ID / f"{n}.md" for n in (1, 2))

    def tearDown(self):
        shutil.rmtree(self.d)

    def edit(self, path: Path, old: str, new: str):
        text = path.read_text()
        self.assertEqual(text.count(old), 1, old)
        path.write_text(text.replace(old, new))

    def drop_reopens(self):
        text = self.c2.read_text()
        self.c2.write_text(re.sub(r'  "reopens": \[.*?\],\n', "", text))

    def test_a_readiness_answer_not_carried_and_not_reopened_fails(self):
        self.drop_reopens()
        errs = prd_lint.lint(self.c2)
        self.assertTrue(any(e.startswith("uncarried-answer: PDC-04 (readiness Q1) was answered for candidate 1") for e in errs), errs)

    def test_a_reopened_answer_with_its_why_passes(self):
        self.assertFalse([e for e in prd_lint.lint(self.c2) if "uncarried-answer" in e])

    def test_a_reopen_without_why_is_refused(self):
        self.edit(self.c2, '"why": "the owner scoped', '"note": "the owner scoped')
        self.assertIn("bad-manifest: reopens[] is {ref: ASM-nn or a decision id, why: what this shape changes}",
                      prd_lint.lint(self.c2))

    def test_an_assumption_closed_earlier_and_open_on_the_rival_fails(self):
        self.edit(self.c1, '"status": "open"', '"status": "accepted-risk"')
        errs = prd_lint.lint(self.c2)
        self.assertTrue(any(e.startswith("uncarried-answer: ASM-01 is accepted-risk on candidate 1 but open here")
                            for e in errs), errs)

    def test_a_reopen_by_question_label_is_refused(self):
        """Question labels repeat across the outline's and readiness's logs: a reopen names the id."""
        self.edit(self.c2, '"ref": "PDC-04"', '"ref": "Q1"')
        errs = prd_lint.lint(self.c2)
        self.assertTrue(any(e.startswith("bad-reopen: Q1 names nothing an earlier candidate settled") for e in errs), errs)

    def test_a_reopened_decision_the_shape_keeps_is_refused(self):
        """Reopening a decision this candidate keeps unchanged changes nothing: it is carried, not reopened."""
        self.edit(self.c2, '"ref": "PDC-04"', '"ref": "PDC-01"')
        errs = prd_lint.lint(self.c2)
        self.assertTrue(any(e.startswith("bad-reopen: PDC-01 is reopened but this candidate keeps it") for e in errs), errs)

    def test_a_reopened_assumption_still_closed_is_refused(self):
        for c in (self.c1, self.c2):
            self.edit(c, '"status": "open"', '"status": "accepted-risk"')
        self.edit(self.c2, '"ref": "PDC-04"', '"ref": "ASM-01"')
        errs = prd_lint.lint(self.c2)
        self.assertTrue(any(e.startswith("bad-reopen: ASM-01 is reopened but accepted-risk here") for e in errs), errs)

    def test_the_first_candidate_carries_nothing(self):
        self.assertFalse([e for e in prd_lint.lint(self.c1) if "uncarried-answer" in e])


class DroppingIsNotReopening(unittest.TestCase):
    """Dropping an item (an exposure, a data flow) leaves the decision on the rest standing: a reopen needs an item
    added or changed."""

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "fx")
        self.c2 = self.d / "fx" / "docs" / "prd" / ID / "2.md"
        self.c1 = self.c2.with_name("1.md")

    def tearDown(self):
        shutil.rmtree(self.d)

    def manifest(self, path: Path, change):
        text = path.read_text()
        block = re.search(r"```json\n(.*?)\n```", text, re.S)
        m = json.loads(block.group(1))
        change(m)
        path.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])

    def reopen_exposure(self, items):
        """Candidate 2 reopens PDC-03 (exposure) and replaces it with PDC-93 deciding `items`."""
        def change(m):
            m["reopens"] = [{"ref": "PDC-03", "why": "this shape shows the result to fewer people"}]
            for d in m["decisions"]:
                if d["id"] == "PDC-03":
                    d["replaced_by"] = "PDC-93"
            m["decisions"].append({"id": "PDC-93", "kind": "exposure", "source_stage": "red-team"})
            m["exposures"] = [dict(i, decision="PDC-93") for i in items(m["exposures"])]
        self.manifest(self.c2, change)

    def bad_reopen(self):
        return [e for e in prd_lint.lint(self.c2) if e.startswith("bad-reopen: PDC-03")]

    def test_the_same_items_do_not_reopen(self):
        self.reopen_exposure(lambda xs: xs)
        self.assertTrue(self.bad_reopen())

    def test_dropping_an_item_does_not_reopen(self):
        self.manifest(self.c1, lambda m: m["exposures"].append(dict(m["exposures"][0], what="a second exposure")))
        self.reopen_exposure(lambda xs: xs)
        self.assertIn("dropping an item does not reopen the decision on the rest", self.bad_reopen()[0])

    def test_a_changed_item_reopens(self):
        self.reopen_exposure(lambda xs: [dict(xs[0], audience="public")] + xs[1:])
        self.assertEqual(self.bad_reopen(), [])


class RoundDoesNotReAsk(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX, self.d / "fx")
        self.docs = self.d / "fx" / "docs"
        self.qs = self.docs / "readiness" / ID / "questions.md"
        self.report = self.docs / "readiness" / ID / "report.md"

    def tearDown(self):
        shutil.rmtree(self.d)

    def log(self, *blocks: str):
        head, rest = self.qs.read_text().split("\n## Q1", 1)
        self.qs.write_text(head + blocks[0] + "\n## Q1" + rest + "".join(blocks[1:]))

    def reasked(self):
        return [e for e in readiness_lint.lint(self.report) if e.startswith("re-asked")]

    def test_an_assumption_settled_for_candidate_1_asked_again_for_the_rival_fails(self):
        self.log(SETTLED_FIRST, ASKED_AGAIN)
        self.assertEqual(len(self.reasked()), 1)
        self.assertIn("re-asked: Q3 asks ASM-01 (settled by Q0) again for candidate 2", self.reasked()[0])

    def test_the_rival_reopening_it_may_ask_it(self):
        self.log(SETTLED_FIRST, ASKED_AGAIN)
        c2 = self.docs / "prd" / ID / "2.md"
        c2.write_text(c2.read_text().replace('"reopens": [', '"reopens": [{"ref": "ASM-01", "why": "this shape keeps '
                                                                   'history longer, so the want is a different bet"}, ', 1))
        self.assertEqual(self.reasked(), [])

    def test_asked_once_is_not_re_asked(self):
        self.log(ASKED_AGAIN)
        self.assertEqual(self.reasked(), [])


if __name__ == "__main__":
    unittest.main()
