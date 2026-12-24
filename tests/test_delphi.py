"""/run-delphi: placement between candidate 1 and its first readiness, the round artifacts under
docs/delphi/{id}/rounds/{n}/, and the round report's score, verdict and PM-question rules."""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm  # noqa: E402
from prayog.rules.papers import delphi  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "evaluate" / "good"
ID = "INIT-FX-030"


def manifest_of(p: Path) -> dict:
    return pm.manifest(p.read_text(encoding="utf-8"))[0] or {}


def write_manifest(p: Path, m: dict) -> None:
    text = p.read_text(encoding="utf-8")
    head = text.split("## manifest", 1)[0]
    p.write_text(head + "## manifest\n\n```json\n" + json.dumps(m, indent=2) + "\n```\n", encoding="utf-8")


class Placement(unittest.TestCase):
    def test_delphi_sits_between_candidate_one_and_its_first_readiness(self) -> None:
        g = pm.contract()["kind_graphs"]["initiative"]
        from prayog import graph
        names = [graph.node_name(b) for b in graph.flat(g) if b.get("skill")]
        i = names.index("write-prd@candidate-1")
        self.assertEqual(names[i + 1:i + 3], ["run-delphi", "run-readiness@candidate-1"])
        self.assertEqual(pm.contract()["nodes"]["write-prd"]["stages"]["candidate-1"]["pass"], "run-delphi")
        self.assertEqual(pm.contract()["nodes"]["run-delphi"]["outcomes"]["pass"], "run-readiness")

    def test_artifacts_live_under_docs_delphi_by_initiative_and_round(self) -> None:
        arts = pm.contract()["artifacts"]
        self.assertEqual(arts["delphi-summary"]["path"], "docs/delphi/{id}.md")
        self.assertEqual(arts["delphi-questions"]["path"], "docs/delphi/{id}/questions.md")
        for a, name in (("delphi-blockers", "blockers.md"), ("delphi-discussion", "discussion.md"),
                        ("delphi-report", "report.md")):
            self.assertEqual(arts[a]["path"], f"docs/delphi/{{id}}/rounds/{{n}}/{name}")
        self.assertEqual(arts["delphi-assessment"]["path"],
                         "docs/delphi/{id}/rounds/{n}/expert-{role}-assessment.md")
        for a in ("delphi-summary", "delphi-questions", "delphi-blockers", "delphi-assessment",
                  "delphi-discussion", "delphi-report"):
            self.assertEqual((arts[a]["role"], arts[a]["drop-at"]), ("meta", "prd"))
        self.assertIn("docs/delphi", pm.contract()["repo_layout"]["meta"]["folders"])


class RoundReport(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        self.repo = self.d / "fx-meta"
        shutil.copytree(FIX, self.repo, dirs_exist_ok=True)
        self.report = self.repo / "docs" / "delphi" / ID / "rounds" / "1" / "report.md"

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def codes(self) -> set[str]:
        return {e.split(":")[0] for e in delphi.lint(self.report)}

    def test_the_fixture_round_passes(self) -> None:
        self.assertEqual(delphi.lint(self.report), [])

    def test_a_missing_expert_assessment_is_refused(self) -> None:
        (self.report.parent / "expert-business-assessment.md").unlink()
        self.assertIn("missing-artifact", self.codes())

    def test_a_thin_panel_is_refused(self) -> None:
        m = manifest_of(self.report)
        m["panel"] = ["domain", "technology"]
        write_manifest(self.report, m)
        self.assertIn("thin-panel", self.codes())

    def test_the_score_is_recomputed(self) -> None:
        m = manifest_of(self.report)
        m["solved_pct"] = 90.0
        m["solved"] = 0
        write_manifest(self.report, m)
        self.assertIn("score-mismatch", self.codes())

    def test_eighty_percent_is_not_above_eighty(self) -> None:
        m = manifest_of(self.report)
        keys = [f"OPQ-{i:02d}" for i in range(1, 6)]
        m.update(key_blockers=keys, solved=4, solved_pct=80.0, verdict="accepted",
                 items=[{"id": k, "status": "consensus", "needs_pm": False} for k in keys[:4]]
                 + [{"id": keys[4], "status": "open-disagreement", "needs_pm": False}])
        write_manifest(self.report, m)
        self.assertIn("verdict-mismatch", self.codes())
        m["verdict"] = "repeat"
        m["handoff"]["outcome"] = "needs-input"
        write_manifest(self.report, m)
        self.assertNotIn("verdict-mismatch", self.codes())

    def test_a_kill_assumption_closed_by_the_panel_is_refused(self) -> None:
        cand = self.repo / "docs" / "prd" / ID / "1.md"
        cm = manifest_of(cand)
        kills = [a["id"] for a in cm.get("assumptions") or [] if a.get("kills_shape") is True]
        if not kills:
            for a in cm.get("assumptions") or []:
                a["kills_shape"] = True
                kills = [a["id"]]
                break
            write_manifest(cand, cm)
        m = manifest_of(self.report)
        for it in m["items"]:
            if it["id"] in kills:
                it["status"] = "consensus"
        write_manifest(self.report, m)
        self.assertIn("pm-authority-closed", self.codes())

    def test_passing_with_a_pm_question_unasked_is_refused(self) -> None:
        m = manifest_of(self.report)
        m["items"][0]["needs_pm"] = True
        write_manifest(self.report, m)
        log = self.repo / "docs" / "delphi" / ID / "questions.md"
        if log.is_file():
            log.write_text(re.sub(r"(?m)^- targets:.*$", "- targets: none", log.read_text(encoding="utf-8")),
                           encoding="utf-8")
        self.assertIn("pm-unasked", self.codes())

    def test_a_decision_from_delphi_is_the_owners_only_with_the_pms_question(self) -> None:
        self.assertTrue(pm.owner_decided({"source_stage": "delphi", "q": "Q2"}))
        self.assertFalse(pm.owner_decided({"source_stage": "delphi"}))


if __name__ == "__main__":
    unittest.main()
