"""/write-prd-red writes candidate 2 (papers.prd): the red team's record in its manifest — a rival for the same job,
or the no-rival record alone — and readiness never judges a no-rival candidate 2."""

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
from prayog.rules.papers import prd as prd_lint  # noqa: E402
from prayog.rules.papers import readiness as readiness_lint  # noqa: E402

ID = "INIT-FX-030"
RIVAL = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2"
NO_RIVAL = ROOT / "tests" / "fixtures" / "walk" / "post-promote"
ONE = ROOT / "tests" / "fixtures" / "readiness" / "good-fold"


def edit(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")


class CandidateTwo(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def copy(self, src: Path) -> Path:
        shutil.copytree(src, self.d / "repo")
        return self.d / "repo" / "docs" / "prd" / ID / "2.md"

    def test_a_rival_is_accepted(self) -> None:
        self.assertEqual(prd_lint.lint(self.copy(RIVAL)), [])

    def test_the_no_rival_record_alone_is_accepted(self) -> None:
        self.assertEqual(prd_lint.lint(self.copy(NO_RIVAL)), [])

    def test_a_candidate_2_that_names_no_attack_is_refused(self) -> None:
        for src in (RIVAL, NO_RIVAL):
            with self.subTest(src=src.name):
                c2 = self.copy(src)
                edit(c2, lambda m: m["red_team"].update(attacks=[]))
                self.assertTrue(any(e.startswith("red-team-unattacked: candidate 2") for e in prd_lint.lint(c2)))
                shutil.rmtree(self.d / "repo")

    def test_a_candidate_2_without_the_red_team_record_is_refused(self) -> None:
        c2 = self.copy(RIVAL)
        edit(c2, lambda m: m.pop("red_team"))
        self.assertTrue(any(e.startswith("bad-manifest: candidate 2 needs red_team") for e in prd_lint.lint(c2)))

    def test_the_no_rival_record_carries_nothing_else(self) -> None:
        c2 = self.copy(NO_RIVAL)
        edit(c2, lambda m: m.update(decisions=[]))
        self.assertTrue(any(e.startswith("bad-manifest: a no-rival candidate 2 is the record alone")
                            for e in prd_lint.lint(c2)))

    def test_the_no_rival_record_hands_on_as_no_rival(self) -> None:
        c2 = self.copy(NO_RIVAL)
        edit(c2, lambda m: m["handoff"].update(outcome="pass"))
        self.assertIn("bad-handoff: outcome 'pass'; the artifact says 'no-rival'", prd_lint.lint(c2))

    def test_a_rival_that_only_rewords_candidate_1_is_refused(self) -> None:
        c2 = self.copy(RIVAL)   # C56: the rival dropped candidate 1's exposure; put it back and it is a rewording
        one = prd_lint.pm.manifest((c2.parent / "1.md").read_text(encoding="utf-8"))[0]
        edit(c2, lambda m: m.update(exposures=one["exposures"]))
        self.assertTrue(any(e.startswith("same-shape: candidate 2") for e in prd_lint.lint(c2)))

    def test_a_rival_with_a_shape_decision_of_its_own_differs(self) -> None:
        c2 = self.copy(RIVAL)
        one = prd_lint.pm.manifest((c2.parent / "1.md").read_text(encoding="utf-8"))[0]
        edit(c2, lambda m: m.update(exposures=one["exposures"]))
        m2 = prd_lint.pm.manifest(c2.read_text(encoding="utf-8"))[0]
        self.assertNotEqual(prd_lint.shape_of(dict(m2, decisions=m2["decisions"] + [
            {"id": "PDC-50", "kind": "shape", "source_stage": "write-prd-red"}])), prd_lint.shape_of(one))

    def test_an_attack_that_names_no_claim_of_candidate_1_is_refused(self) -> None:
        for src in (RIVAL, NO_RIVAL):   # C57: the claim attacked is candidate 1's, by its id
            with self.subTest(src=src.name):
                c2 = self.copy(src)
                edit(c2, lambda m: m["red_team"]["attacks"][0].update(claim="the shape is the cheapest way"))
                self.assertTrue(any(e.startswith("unanchored-attack: red_team.attacks[0]") for e in prd_lint.lint(c2)))
                edit(c2, lambda m: m["red_team"]["attacks"][0].update(claim="PDC-99: the shape is the cheapest way"))
                self.assertTrue(any(e.startswith("unanchored-attack") for e in prd_lint.lint(c2)))   # not defined
                shutil.rmtree(self.d / "repo")

    def test_a_no_rival_record_shows_the_contracts_number_of_failed_attacks(self) -> None:
        need = prd_lint.pm.contract()["nodes"]["write-prd-red"]["red-team"]["no-rival-min-attacks"]
        c2 = self.copy(NO_RIVAL)   # C58: N from the contract, each attack with why the claim held
        edit(c2, lambda m: m["red_team"].update(attacks=m["red_team"]["attacks"][:need - 1]))
        self.assertTrue(any(e.startswith(f"thin-no-rival: a no-rival record shows at least {need} attacks")
                            for e in prd_lint.lint(c2)))
        shutil.rmtree(self.d / "repo")
        c2 = self.copy(NO_RIVAL)
        edit(c2, lambda m: m["red_team"]["attacks"][0].pop("holds"))
        self.assertTrue(any(e.startswith("thin-no-rival") and "1 without holds" in e for e in prd_lint.lint(c2)))

    def test_candidate_2_is_written_by_write_prd_red(self) -> None:
        c2 = self.copy(RIVAL)
        c2.write_text(c2.read_text(encoding="utf-8").replace("skill: write-prd-red", "skill: write-prd", 1),
                      encoding="utf-8")
        self.assertIn("bad-stamp-lane: stamp skill 'write-prd' is not write-prd-red", prd_lint.lint(c2))


class JudgedStage(unittest.TestCase):
    """The readiness report names the workflow stage it judged: the latest candidate, never a no-rival record."""

    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(ONE, self.d / "repo")
        self.report = self.d / "repo" / "docs" / "readiness" / ID / "report.md"

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def test_a_report_without_its_stage_is_refused(self) -> None:
        edit(self.report, lambda m: m.pop("stage"))
        self.assertTrue(any(e.startswith("bad-stage: stage None") for e in readiness_lint.lint(self.report)))

    def test_the_stage_is_the_latest_candidate(self) -> None:
        edit(self.report, lambda m: m.update(stage="candidate-2"))
        self.assertTrue(any(e.startswith("bad-stage: stage candidate-2 — the latest candidate is 1")
                            for e in readiness_lint.lint(self.report)))

    def test_a_no_rival_candidate_2_is_never_judged(self) -> None:
        shutil.copy(NO_RIVAL / "docs" / "prd" / ID / "2.md", self.d / "repo" / "docs" / "prd" / ID / "2.md")
        self.assertEqual([e for e in readiness_lint.lint(self.report) if e.startswith("bad-stage")], [])

    def test_a_gate_walk_reads_the_judgement_of_the_promoted_prd(self) -> None:
        self.assertTrue(any(e.startswith("bad-stage: the prd gate's walk reads the judgement of the promoted PRD")
                            for e in readiness_lint.lint(self.report, gate="prd")))

    def test_promoted_needs_the_live_prd(self) -> None:
        edit(self.report, lambda m: m.update(stage="promoted"))
        self.assertTrue(any(e.startswith("bad-stage: stage promoted, but the live PRD")
                            for e in readiness_lint.lint(self.report)))


if __name__ == "__main__":
    unittest.main()
