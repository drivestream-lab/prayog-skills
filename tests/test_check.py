"""prayog check: one check per workflow node, the same result as text (people) and JSON (walkers)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
PRAYOG = str(ROOT / "bin" / "prayog")
BASE = FIX / "spec-lane" / "base"

CASES = [  # node, id, repo, verdict
    ("write-outline", "INIT-FX-030", FIX / "walk" / "pre-promote" if (FIX / "walk" / "pre-promote").is_dir() else None, None),
    ("write-prd", "INIT-FX-010", FIX / "promote" / "good-follow", "PASS"),
    ("run-readiness", "INIT-FX-030", FIX / "readiness" / "good-answer-questions", "PASS"),
    ("prd", "INIT-FX-030", FIX / "walk" / "post-promote", "PASS"),
    ("ground-solution", "INIT-FX-030", BASE / "fx-api", "PASS"),
    ("write-spec", "INIT-FX-030", BASE / "fx-api", "PASS"),
    ("write-tests", "INIT-FX-030", BASE / "fx-api", "PASS"),
    ("review-spec", "INIT-FX-030", BASE / "fx-api", "PASS"),
    ("spec", "INIT-FX-030", BASE / "fx-api", "PASS"),
]
KEYS = {"schema_version", "node", "kind", "id", "validator", "verdict", "findings", "outcome", "handoff", "next", "frontier",
        "forge_refs", "unchecked", "record",
        "drop", "accepted_risks", "warnings", "summary"}


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, PRAYOG, "check", *args], capture_output=True, text=True)


class CheckTest(unittest.TestCase):
    def test_every_node_text_and_json_agree(self) -> None:
        for node, iid, repo, want in CASES:
            if repo is None:
                continue
            with self.subTest(node=node):
                text = run(node, iid, "--repo", str(repo))
                js = run(node, iid, "--repo", str(repo), "--json")
                r = json.loads(js.stdout)
                self.assertEqual(set(r), KEYS)
                self.assertEqual((r["schema_version"], r["node"]), (1, node))
                self.assertTrue(text.stdout.startswith(r["verdict"]), text.stdout[:80])
                self.assertEqual(text.returncode, js.returncode)
                if want:
                    self.assertEqual(r["verdict"], want, r["findings"][:3])

    def test_step_reports_its_handoff_and_gate_its_drop(self) -> None:
        r = json.loads(run("review-spec", "INIT-FX-030", "--repo", str(BASE / "fx-api"), "--json").stdout)
        self.assertEqual(r["handoff"], {"path": "docs/spec/INIT-FX-030/review.md", "artifact": "spec-review"})
        # rc.9: a passing step's next hop comes from the item's frontier; without a programme
        # around (a bare fixture), the validator's own Next line stays
        self.assertTrue(r.get("frontier") or any(n.startswith("Next:") for n in r["next"]))
        if r.get("frontier"):
            self.assertFalse(any(n.startswith("Next:") for n in r["next"]))
        g = json.loads(run("spec", "INIT-FX-030", "--repo", str(BASE / "fx-api"), "--json").stdout)
        self.assertEqual(g["kind"], "gate")
        self.assertIn("docs/spec/INIT-FX-030/review.md", g["drop"])
        p = json.loads(run("prd", "INIT-FX-030", "--repo", str(FIX / "walk" / "post-promote"), "--json").stdout)
        self.assertTrue(all(not d.startswith("/") for d in p["drop"]), p["drop"])

    def test_findings_have_codes_and_a_missing_artifact_fails(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            r = json.loads(run("write-spec", "INIT-NOPE-001", "--repo", d, "--json").stdout)
            self.assertEqual(r["verdict"], "FAIL")
            self.assertEqual(r["findings"][0]["code"], "missing-artifact")

    def test_unknown_node_and_ref(self) -> None:
        self.assertEqual(run("nonsense", "X").returncode, 2)
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "x-meta"
            shutil.copytree(FIX / "walk" / "post-promote", repo)
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True)  # noqa: E731
            g("init", "-q"); g("add", "-A"); g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "papers")
            sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            shutil.rmtree(repo / "docs" / "readiness")
            g("add", "-A"); g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "drop")
            self.assertEqual(json.loads(run("prd", "INIT-FX-030", "--repo", str(repo), "--json").stdout)["verdict"], "FAIL")
            after = json.loads(run("prd", "INIT-FX-030", "--repo", str(repo), "--json").stdout)
            self.assertTrue(all(not f["message"].count(str(repo)) for f in after["findings"]), after["findings"])
            at = json.loads(run("prd", "INIT-FX-030", "--repo", str(repo), "--ref", sha, "--json").stdout)
            self.assertEqual(at["verdict"], "PASS")
            self.assertIn("docs/readiness/INIT-FX-030/", at["drop"])  # repo-relative, not the temp copy
            self.assertTrue(all(not d.startswith("/") for d in at["drop"]), at["drop"])

    def test_an_unstamped_item_is_refused_not_guessed(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "x-meta"
            shutil.copytree(FIX / "walk" / "post-promote", repo)
            for p in (repo / "docs").rglob("*.md"):
                p.write_text(p.read_text(encoding="utf-8").replace("kind: initiative\n", ""), encoding="utf-8")
            text = run("prd", "INIT-FX-030", "--repo", str(repo))
            self.assertEqual(text.returncode, 1)
            self.assertIn("unknown-kind: INIT-FX-030 has no kind stamp; pass --kind <one of: initiative", text.stdout)
            self.assertIn("Next: prayog check prd INIT-FX-030 --kind <kind>", text.stdout)
            self.assertEqual(json.loads(run("prd", "INIT-FX-030", "--repo", str(repo), "--json").stdout)["drop"], [])
            # every paper but the intake passes with the kind given; the intake is the triage record, and a record
            # with no kind is refused (P1: the intake is stamped with the kind, so it names it for every later step)
            given = json.loads(run("prd", "INIT-FX-030", "--repo", str(repo), "--kind", "initiative", "--json").stdout)
            self.assertEqual({f["message"].split(":")[0] for f in given["findings"]},
                             {"unknown-kind", "bad-context-check"}, given["findings"])


if __name__ == "__main__":
    unittest.main()
