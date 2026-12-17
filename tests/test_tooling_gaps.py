"""Traceability for the readiness tooling gaps of #207 item 4 (each one blocked an unattended run): where each is
resolved, held by a test. A gap whose test lives elsewhere names it.

| Gap (#207 item 4)                                         | Resolution                                                  | Held by |
|-----------------------------------------------------------|-------------------------------------------------------------|---------|
| the outline has no home for its question log              | the outline's own `questions` section (status questions-open on a pause) | OutlineQuestions |
| job-confirm and stage-scope questions have no kind         | `problem-evidence` (C11, a rewritten job) and `scope` (C9 stages), never `shape` | Kinds |
| "asked" plus "parked" on one check is unspecified          | a parked item needs its check parked (bad-manifest)          | AskedAndParked |
| triage's stamp lane and act differ from the PM lane's      | by design: each skill stamps its own act and lane from the contract (stamp.acts, lanes); another's is refused | TriageStamp |
| the judge's question bodies fail ask with unnamed-id       | ask names the fix (pm.name_them): name each id on first mention | tests/test_ask.py |
| headless readiness writes no report on a question turn     | a pause records each open question (`ask record --open`); the log is the run's state, the report follows the round | tests/test_ask.py (pause) |
| policy answers ignored for PM-owned kinds; round-5 escalation | no answer policy is recorded in rc.9 (unrecorded-policy); an unattended run is governed: the governor brings the owner's answers (docs/governor.md) | PolicyAnswers |
"""
from __future__ import annotations

import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import outline

ROOT = Path(__file__).resolve().parent.parent
OUTLINES = ROOT / "tests" / "fixtures" / "outline" / "outline"


def codes(errs: list[str]) -> set[str]:
    return {e.split(":")[0] for e in errs}


class OutlineQuestions(unittest.TestCase):
    def test_the_outline_holds_its_own_questions(self):
        self.assertIn("missing-section: questions", outline.lint(OUTLINES / "bad-no-questions-section.md"))


class Kinds(unittest.TestCase):
    def test_job_confirm_and_stage_scope_have_kinds_of_their_own(self):
        kinds = pm.contract()["decision_kinds"]
        self.assertIn("problem-evidence", kinds)
        self.assertIn("scope", kinds)


class AskedAndParked(unittest.TestCase):
    def test_a_parked_item_needs_its_check_parked(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "docs" / "outline" / "INIT-FX-010.md"
            p.parent.mkdir(parents=True)
            shutil.copy(OUTLINES / "INIT-FX-010.md", p)
            text = p.read_text(encoding="utf-8")
            m = pm.manifest(text)[0]
            m["problem"]["settled_by"] = "parked"
            block = re.search(r"```json\s*\n(.*?)\n```", text.split("## manifest", 1)[1], re.S).group(1)
            p.write_text(text.replace(block, json.dumps(m, indent=2)), encoding="utf-8")
            errs = outline.lint(p)
        self.assertTrue(any(re.match(r"bad-manifest: the problem's evidence is parked but C11 is (?!parked)", e)
                            for e in errs), errs)


class TriageStamp(unittest.TestCase):
    def test_each_skill_stamps_its_own_act_and_lane(self):
        acts = pm.contract()["stamp_acts"]
        for skill in ("triage-item", "write-outline", "write-prd"):
            own = {"skill": skill, "lane": pm.lane_of(skill), "act": acts[skill]}
            self.assertFalse([e for e in pm.check_stamp(own, skill) if "lane" in e or "act" in e], skill)
        borrowed = {"skill": "triage-item", "lane": pm.lane_of("write-outline"), "act": acts["write-outline"]}
        self.assertEqual(codes(e for e in pm.check_stamp(borrowed, "triage-item") if "lane" in e or "act" in e),
                         {"bad-stamp-lane", "bad-stamp"})


class PolicyAnswers(unittest.TestCase):
    def test_no_policy_answers_a_blocking_question_and_the_unattended_path_is_documented(self):
        errs = pm.policy_problems({"answered-by": "policy", "blocks": "true", "kind": "scope"}, "Q1")
        self.assertEqual(codes(errs), {"unrecorded-policy"})
        self.assertIn("PRAYOG_GOVERNOR", (ROOT / "docs" / "governor.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
