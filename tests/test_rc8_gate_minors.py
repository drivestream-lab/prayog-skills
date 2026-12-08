"""#182: the rc.8 forge gate re-check minors.

PK-3: receipt.py for an optional gate the repo does not have (the wave gate under wave_signoff none or label)
reports n/a and exits 0, never missing-receipt with a repair nobody can make.
PK-4: the integrate gate on a kind whose path writes no work-manifest (a chore) never refuses for the
manifest: its waves are its task records; after the drop the refusal names those and check.py points at the
commit before the drop.
PK-5: attest.py refuses `papers not dropped` while a path the gate drops is still at the head it would attest
(policy-gate refuses the same).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import check  # noqa: E402
import integrate_gate  # noqa: E402
import prayog_manifest as pm  # noqa: E402
from test_close_side import ID, Fixture  # noqa: E402
import test_failure_cases as tfc  # noqa: E402
from test_failure_cases import CHR, git  # noqa: E402
from test_forge_gate_fixes import fake_gh_run  # noqa: E402

FX = ROOT / "tests" / "fixtures"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], capture_output=True, text=True)


class WaveReceiptNaTest(unittest.TestCase):
    """PK-3."""

    def setUp(self) -> None:
        self.fx = Fixture("feature")
        self.addCleanup(self.fx.close)

    def test_no_wave_gate_is_na_not_a_missing_receipt(self) -> None:
        for setting in ("none", "label"):
            with self.subTest(wave_signoff=setting):
                self.fx.policy(wave_signoff=setting)
                out = run("receipt.py", "wave", ID, "--repo", str(self.fx.repo))
                self.assertEqual(out.returncode, 0, out.stdout)
                self.assertIn(f"N/A   wave receipt for {ID}: no wave gate (wave_signoff {setting})", out.stdout)
                self.assertNotIn("missing-receipt", out.stdout)
                self.assertNotIn("--repair", out.stdout)

    def test_a_wave_gate_still_needs_its_receipt(self) -> None:
        self.fx.policy(wave_signoff="gate")
        pr = self.fx.tmp / "pr.json"
        pr.write_text(json.dumps({"number": 4, "headRefOid": "a" * 40, "headRefName": f"initiative/{ID}-W1",
                                  "author": {"login": "builder"}, "commits": [], "reviews": [], "comments": []}))
        out = run("receipt.py", "wave", ID, "--repo", str(self.fx.repo), "--pr-json", str(pr))
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("REFUSE  missing-receipt:", out.stdout)

    def test_a_gate_that_is_not_optional_is_never_na(self) -> None:
        self.assertIsNone(pm.optional_gate_off("integrate", self.fx.repo))


class ChoreIntegrateTest(unittest.TestCase):
    """PK-4: the chore from test_failure_cases, on its shortcut branch, through the integrate gate."""

    setUp = tfc.ChoreTest.setUp

    def test_a_chore_integrate_never_asks_for_a_work_manifest(self) -> None:
        r = check.check("integrate", CHR, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        pre = git(self.repo, "rev-parse", "HEAD")
        for d in r["drop"]:
            git(self.repo, "rm", "-rq", d)
        git(self.repo, "commit", "-qm", "drop")
        found = integrate_gate.gate(CHR, "chore", self.repo, "integrate")
        self.assertFalse(any("no work-manifest docs" in f for f in found), found)
        self.assertIn(f"missing-artifact: no task record under docs/spec/{CHR}/tasks/ (a chore path writes no "
                      f"work-manifest: its waves are its task records)", found)
        r = check.check("integrate", CHR, self.repo)
        self.assertFalse(any("no work-manifest docs" in f["message"] for f in r["findings"]), r["findings"])
        drop = git(self.repo, "rev-parse", "--short=12", "HEAD")
        self.assertIn(f"--ref {drop}^", r["next"][0])  # check where the papers were: the commit before the drop
        out = run("check.py", "integrate", CHR, "--repo", str(self.repo), "--ref", pre)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn(f"PASS  integrate {CHR}", out.stdout)

    def test_an_initiative_still_needs_its_work_manifest(self) -> None:
        fx = Fixture("feature")
        self.addCleanup(fx.close)
        (fx.path(ID, "manifest.yaml")).unlink()
        found = integrate_gate.gate(ID, "initiative", fx.repo, "integrate")
        self.assertIn(f"missing-artifact: no work-manifest docs/spec/{ID}/manifest.yaml", found)


class AttestPapersNotDroppedTest(unittest.TestCase):
    """PK-5: the spec package; the spec gate drops the grounding and the spec lane's working papers."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for d in ("fx-api", "fx-meta"):  # the spec gate reads the PRD in the meta clone beside the repo
            shutil.copytree(FX / "spec-lane" / "base" / d, self.tmp / d)
        self.repo = self.tmp / "fx-api"
        (self.repo / ".github" / "prayog").mkdir(parents=True)
        (self.repo / ".github" / "prayog" / "policy.json").write_text(
            '{"gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider"], "attesters": []}}}')
        git(self.repo, "init", "-q")
        git(self.repo, "remote", "add", "origin", "https://github.com/drivestream-lab/fx-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "facts")
        self.facts = git(self.repo, "rev-parse", "HEAD")

    def attest(self) -> subprocess.CompletedProcess:
        head = git(self.repo, "rev-parse", "HEAD")
        pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"},
              "commits": [{"authors": [{"login": "builder"}], "committer": {"login": "builder"}}]}
        return fake_gh_run(self.tmp, pr, 0, "spec", "INIT-FX-030", "--pr", "8", "--facts-ref", self.facts,
                           "--signer", "decider", "--actor-type", "human", "--repo", str(self.repo),
                           "--upstream", f"acme/fx-meta#4@{self.facts}")

    def test_refuses_until_the_drop_is_committed(self) -> None:
        drops = check.check("spec", "INIT-FX-030", self.repo)["drop"]
        self.assertTrue(drops)
        out = self.attest()
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertEqual(out.stdout.strip(), f"FAIL  papers not dropped: {', '.join(drops)} — commit the drop "
                                             f"(the PR's opener or agent), then sign")
        self.assertNotIn("attestation:", out.stdout)
        for d in drops[1:]:  # half a drop is still not the drop
            git(self.repo, "rm", "-rq", d)
        git(self.repo, "commit", "-qm", "part of the drop")
        out = self.attest()
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn(f"FAIL  papers not dropped: {drops[0]} —", out.stdout)
        git(self.repo, "rm", "-rq", drops[0]); git(self.repo, "commit", "-qm", "the rest of the drop")
        out = self.attest()
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn(f"facts-head: {self.facts}", out.stdout)


if __name__ == "__main__":
    unittest.main()
