"""a step, a gate, a ticket type and a kind added in YAML alone work through check.py, attest.py,
walk_check.py, receipt.py and board_plan.py.

The test copies the framework (scripts, skills, profiles, references, contract, workflow) to a temporary
root and changes only the YAML there:
  - artifacts `toy-record` (signed by the toy gate, dropped at spec) and `toy-notes` (dropped at the toy gate)
  - step `toy-step` (validator toy_lint.py) and gate `toy-gate` (script toy_gate.py, signs toy-record)
  - kind `toy`: toy-step → toy-gate → write-tests → write-spec → review-spec → the shared spec gate
  - ticket type `toy` (one per manifest wave, under the item)
It regenerates the lock there with gen_contract_lock.py. The only new code is the toy validator and the
toy gate script: no tool changes. A real extension writes those two files the same way.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intake_grounding import ground_on_intake  # noqa: E402
from support import GH_TEAMS_SH  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FX = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
ID = "INIT-FX-030"

TOY_LINT = '''"""Toy step validator: the record is stamped by toy-step."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


def lint(path: Path) -> list[str]:
    fm = pm.frontmatter(path.read_text(encoding="utf-8"))
    return [] if fm.get("skill") == "toy-step" else [f"bad-stamp-lane: {path.name} is not stamped by toy-step"]


def after_pass(path: Path) -> list[str]:
    return [f"Next: /toy-gate {path.parent.name}"]
'''

TOY_GATE = '''"""Toy gate: refuses a draft record (references/gate-script.md)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    rec = repo / "docs" / "toy" / item / "record.md"
    if pm.frontmatter(rec.read_text(encoding="utf-8")).get("status") == "draft":
        return [f"toy-draft: {rec.name} is a draft; finish it, then re-run"]
    return []


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
'''

STAMP = "---\ncontract-version: 3\nskill: toy-step\nkind: toy\nrepo: drivestream-lab/fx-api\nstatus: {status}\n---\n\n# Toy\n"


def extend(root: Path) -> None:
    """The YAML-only extension, applied to the copy's contract and workflow."""
    cpath, wpath = root / "delivery-contract.yaml", root / "workflow.yaml"
    c, w = yaml.safe_load(cpath.read_text()), yaml.safe_load(wpath.read_text())
    c["artifacts"]["toy-record"] = {"role": "service", "path": "docs/toy/{id}/record.md", "lifecycle": "walk-time",
                                    "drop-at": "spec"}
    c["artifacts"]["toy-notes"] = {"role": "service", "path": "docs/toy/{id}/notes.md", "lifecycle": "walk-time",
                                   "drop-at": "toy-gate"}
    c["gates"]["toy-gate"] = {"class": "design", "decider": "design-decider", "blocking": True, "repo_role": "service",
                              "merge": {"from": "work", "into": "integration"}, "signs": ["toy-record"],
                              "script": "toy_gate.py", "enforced_by": "policy-gate", "profiles": ["app"]}
    c["kinds"].append("toy")
    c["kind_flows"]["toy"] = {"flow": "none", "done_at": "spec"}
    c["board"]["tickets"]["toy"] = {"repo_role": "service", "source": "work-manifest", "key": "{id}/{repo}/toy-{toy}",
                                    "title": "{id} toy {toy}: {repo}", "parent": "item"}
    c["board"]["derive"]["toy"] = {"toy-gate": "in-progress", "spec": "done"}
    spec_steps = [b for b in w["kinds"]["bug"]["graph"] if b.get("skill") in ("write-spec", "write-tests", "review-spec")]
    w["kinds"]["toy"] = {"graph": [
        {"block": "step", "skill": "toy-step", "role": "tech-lead", "produces": ["toy-record", "toy-notes"],
         "next": "toy-gate"},
        {"block": "gate", "id": "toy-gate", "next": "write-tests"},
        *spec_steps,
        {"block": "gate", "id": "spec", "next": "stop"},
        {"block": "stop", "id": "stop", "reason": "toy-complete"}]}
    c["steps"]["toy-step"] = {"type": "skill", "validator": "toy_lint.py", "handoff_from": "toy-record", "lane": "spec",
                              "profile": "app", "outcomes": {"pass": "toy-gate", "failed": "stop"}}
    c["steps"]["toy-gate"] = {"type": "gate", "forge": {"sync_board": "required"},
                              "outcomes": {"pass": "write-tests", "failed": "stop"}}
    cpath.write_text(yaml.safe_dump(c, sort_keys=False))
    wpath.write_text(yaml.safe_dump(w, sort_keys=False))
    (root / "scripts" / "toy_lint.py").write_text(TOY_LINT)
    (root / "scripts" / "toy_gate.py").write_text(TOY_GATE)
    gen = subprocess.run([sys.executable, str(root / "scripts" / "gen_contract_lock.py")], capture_output=True, text=True)
    assert gen.returncode == 0, gen.stdout + gen.stderr


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


class YamlOnlyExtensionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "framework"
        for d in ("scripts", "skills", "profiles", "references"):
            shutil.copytree(ROOT / d, cls.root / d, ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("delivery-contract.yaml", "workflow.yaml"):
            shutil.copy(ROOT / f, cls.root / f)
        extend(cls.root)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp)

    def setUp(self) -> None:
        self.work = Path(tempfile.mkdtemp())
        for d in ("fx-api", "fx-meta"):
            shutil.copytree(FX / d, self.work / d)
        # the item is a toy: no prd gate on its path, so its spec grounds on the triaged intake issue
        self.repo = ground_on_intake(self.work, ID, "toy")
        toy = self.repo / "docs" / "toy" / ID
        toy.mkdir(parents=True)
        (toy / "record.md").write_text(STAMP.format(status="final"))
        (toy / "notes.md").write_text("notes\n")
        pol = self.repo / ".github" / "prayog" / "policy.json"  # receipt.py reads the toy gate's signers here
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps({"agents": ["lead"], "autonomy": {"sign": {"toy-gate": {"*": "agent"}}},
                                   "gates": {"toy-gate": {"deciders": ["lead"], "attesters": ["lead"]},
                                             "spec": {"deciders": ["tl"], "attesters": []}}}))
        git(self.repo, "init", "-q"); git(self.repo, "config", "user.email", "t@t"); git(self.repo, "config", "user.name", "t")
        git(self.repo, "remote", "add", "origin", "https://github.com/drivestream-lab/fx-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "papers")

    def tearDown(self) -> None:
        shutil.rmtree(self.work)

    def run_script(self, script: str, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.root / "scripts" / script), *args], capture_output=True,
                              text=True, env=env)

    def check(self, node: str) -> dict:
        return json.loads(self.run_script("check.py", node, ID, "--repo", str(self.repo), "--json").stdout)

    def test_toy_step_and_gate_through_check(self) -> None:
        step = self.check("toy-step")
        self.assertEqual(step["verdict"], "PASS", step["findings"])
        self.assertEqual(step["handoff"], {"path": f"docs/toy/{ID}/record.md", "artifact": "toy-record"})
        g = self.check("toy-gate")
        self.assertEqual((g["verdict"], g["kind"], g["validator"]), ("PASS", "gate", "toy_gate.py"), g["findings"])
        self.assertEqual(g["drop"], [f"docs/toy/{ID}/notes.md"])  # the record is signed, kept until spec
        self.assertEqual(g["next"], [])  # a signed gate's check leaves signing (and what follows) to /sign-gate
        (self.repo / "docs" / "toy" / ID / "record.md").write_text(STAMP.format(status="draft"))
        g = self.check("toy-gate")
        self.assertEqual((g["verdict"], g["drop"]), ("FAIL", []))
        self.assertIn("toy-draft", [f["code"] for f in g["findings"]])

    def test_toy_kind_through_the_shared_spec_gate(self) -> None:
        g = self.check("spec")
        self.assertEqual(g["verdict"], "PASS", g["findings"])
        self.assertIn(f"docs/toy/{ID}/", g["drop"])  # everything in the toy folder is dropped at or before spec
        w = json.loads(self.run_script("walk_check.py", "spec", ID, "--repo", str(self.repo), "--json").stdout)
        self.assertEqual([c["check"] for c in w["checks"]], ["spec_lint", "tests_lint", "review_lint", "spec_gate"])  # the bug order, from the toy graph
        self.assertEqual(w["kind"], "toy")
        self.assertEqual(self.check("prd")["findings"][0]["code"], "gate-not-on-path")

    def test_attest_and_receipt(self) -> None:
        facts = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "rm", "-q", f"docs/toy/{ID}/notes.md"); git(self.repo, "commit", "-qm", "drop")
        head = git(self.repo, "rev-parse", "HEAD")
        bin_dir = self.work / "bin"
        bin_dir.mkdir()
        (bin_dir / "pr.json").write_text(json.dumps({"data": {"repository": {"pullRequest": {
            "headRefOid": head, "isDraft": False, "author": {"login": "builder"}, "commits": {"nodes": []}}}}}))
        (bin_dir / "gh").write_text(f"#!/bin/sh\n{GH_TEAMS_SH}cat '{bin_dir / 'pr.json'}'\n")
        (bin_dir / "gh").chmod(0o755)
        env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}
        out = self.run_script("attest.py", "toy-gate", ID, "--pr", "5", "--facts-ref", facts, "--signer", "lead",
                              "--actor-type", "agent", "--model", "toy-model", "--on-behalf-of", "toy-owner",
                              "--repo", str(self.repo), env=env)
        self.assertEqual(out.returncode, 0, out.stdout)
        for line in ("gate: toy-gate", "kind: toy", f"- docs/toy/{ID}/record.md", "role: design-decider",
                     "upstream-heads: []", "actor-type: agent", "on-behalf-of: toy-owner", "model: toy-model"):
            self.assertIn(line, out.stdout)
        (self.work / "pr.json").write_text(json.dumps({
            "number": 5, "headRefOid": head, "state": "MERGED", "author": {"login": "builder"}, "commits": [],
            "reviews": [], "comments": [{"author": {"login": "lead"}, "body": out.stdout,
                                         "createdAt": "2026-12-01T10:00:00Z"}]}))
        r = self.run_script("receipt.py", "toy-gate", ID, "--repo", str(self.repo), "--pr-json",
                            str(self.work / "pr.json"))
        self.assertEqual(r.returncode, 0, r.stdout)
        # spec on the toy path: prd is not on it, so the upstream is the triaged intake issue (upstream_else);
        # it signs once its own drop is committed (papers not dropped otherwise)
        sign = ("attest.py", "spec", ID, "--pr", "5", "--facts-ref", facts, "--signer", "tl",
                "--actor-type", "human", "--repo", str(self.repo))
        sp = self.run_script(*sign, env=env)
        self.assertEqual(sp.returncode, 1, sp.stdout)
        self.assertIn("FAIL  papers not dropped: ", sp.stdout)
        for d in self.check("spec")["drop"]:
            git(self.repo, "rm", "-rq", d)
        git(self.repo, "commit", "-qm", "spec drop")
        (bin_dir / "pr.json").write_text(json.dumps({"data": {"repository": {"pullRequest": {
            "headRefOid": git(self.repo, "rev-parse", "HEAD"), "isDraft": False, "author": {"login": "builder"},
            "commits": {"nodes": []}}}}}))
        sp = self.run_script(*sign, env=env)
        self.assertEqual(sp.returncode, 1, sp.stdout)
        self.assertIn("--upstream owner/name#ISSUE", sp.stdout)
        sp = self.run_script(*sign, "--upstream", "drivestream-lab/fx-api#31", env=env)
        self.assertEqual(sp.returncode, 0, sp.stdout)
        self.assertIn("    - repo: drivestream-lab/fx-api\n      issue: 31", sp.stdout)

    def test_toy_ticket_type_through_board_plan(self) -> None:
        (self.work / "facts.json").write_text(json.dumps({
            "reached": [], "repos": {"drivestream-lab/fx-api": ["toy-gate"]}, "tickets": {},
            "hold": False, "stopped": False, "stops": []}))
        out = self.run_script("board_plan.py", "--id", ID, "--kind", "toy", "--intake", "drivestream-lab/fx-meta",
                              "--facts", str(self.work / "facts.json"),
                              "--manifest", str(self.repo / "docs" / "spec" / ID / "manifest.yaml"),
                              "--repo", "drivestream-lab/fx-api")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        toy = {t["key"]: t for t in json.loads(out.stdout)["tickets"] if t["kind"] == "toy"}
        self.assertIn(f"{ID}/fx-api/toy-1", toy, list(toy))
        t = toy[f"{ID}/fx-api/toy-1"]
        self.assertEqual((t["parent"], t["state"], t["repo"]), (ID, "in-progress", "drivestream-lab/fx-api"))


if __name__ == "__main__":
    unittest.main()
