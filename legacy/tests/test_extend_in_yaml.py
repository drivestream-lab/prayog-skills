"""a step, a gate, a ticket type and a kind added in YAML alone work through prayog check (and its walk
record), prayog attest, prayog receipt and prayog board-plan.

The test copies the framework (prayog, bin, tools, skills, profiles, references, contract, workflow) to a temporary
root and changes only the YAML there:
  - artifacts `toy-record` (signed by the toy gate, dropped at spec) and `toy-notes` (dropped at the toy gate)
  - step `toy-step` (validator papers.toy) and gate `toy-gate` (script gates.toy, signs toy-record)
  - kind `toy`: toy-step → toy-gate → write-tests → write-spec → review-spec → the shared spec gate
  - ticket type `toy` (one per manifest wave, under the item)
It regenerates the lock there with tools/gen_contract_lock.py. The only new code is the toy paper rule and the
toy gate rule: no tool changes. A real extension writes those two files the same way.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from support import git, repin_contracts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FX = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
ID = "INIT-FX-030"

TOY_LINT = '''"""Toy step validator: the record is stamped by toy-step."""
import sys
from pathlib import Path

from prayog import manifest as pm


def lint(path: Path) -> list[str]:
    fm = pm.frontmatter(path.read_text(encoding="utf-8"))
    return [] if fm.get("skill") == "toy-step" else [f"bad-stamp-lane: {path.name} is not stamped by toy-step"]


def after_pass(path: Path) -> list[str]:
    return [f"Next: /toy-gate {path.parent.name}"]
'''

TOY_GATE = '''"""Toy gate: refuses a draft record (references/gate-script.md)."""
import sys
from pathlib import Path

from prayog import manifest as pm


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    rec = repo / "docs" / "toy" / item / "record.md"
    if pm.frontmatter(rec.read_text(encoding="utf-8")).get("status") == "draft":
        return [f"toy-draft: {rec.name} is a draft; finish it, then re-run"]
    return []


def main(argv: list[str]) -> int:
    return pm.gate_main(argv, __name__, __doc__)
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
                              "script": "gates.toy", "enforced_by": "policy-gate", "profiles": ["app"]}
    c["kinds"].append("toy")
    c["kind_flows"]["toy"] = {"flow": "none", "done_at": "spec"}
    c["board"]["tickets"]["toy"] = {"repo_role": "service", "source": "work-manifest", "key": "{id}/{repo}/toy-{toy}",
                                    "title": "{id} toy {toy}: {repo}", "parent": "item"}
    c["board"]["derive"]["toy"] = {"toy-gate": "in-progress", "spec": "done"}
    spec_steps = []   # the delivery graph's spec steps, wherever they nest (a fork or parallel body)

    def collect(blocks: list) -> None:
        for b in blocks or []:
            if b.get("skill") in ("write-spec", "write-tests", "review-spec"):
                spec_steps.append(dict(b))
            for key in ("body", "branches"):
                collect(b.get(key))
    collect(w["kinds"]["initiative"]["graph"])
    w["kinds"]["toy"] = {"graph": [
        {"block": "step", "skill": "toy-step", "role": "tech-lead", "produces": ["toy-record", "toy-notes"],
         "next": "toy-gate"},
        {"block": "gate", "id": "toy-gate", "next": "write-tests"},
        *spec_steps,
        {"block": "gate", "id": "spec", "next": "stop"},
        {"block": "stop", "id": "stop", "reason": "toy-complete"}]}
    c["steps"]["toy-step"] = {"type": "skill", "validator": "papers.toy", "handoff_from": "toy-record", "lane": "spec",
                              "profile": "app", "outcomes": {"pass": "toy-gate", "failed": "stop"}}
    c["steps"]["toy-gate"] = {"type": "gate", "forge": {"sync_board": "required"},
                              "outcomes": {"pass": "write-tests", "failed": "stop"}}
    cpath.write_text(yaml.safe_dump(c, sort_keys=False))
    wpath.write_text(yaml.safe_dump(w, sort_keys=False))
    (root / "prayog" / "rules" / "papers" / "toy.py").write_text(TOY_LINT)
    (root / "prayog" / "rules" / "gates" / "toy.py").write_text(TOY_GATE)
    gen = subprocess.run([sys.executable, str(root / "tools" / "gen_contract_lock.py")], capture_output=True, text=True)
    assert gen.returncode == 0, gen.stdout + gen.stderr


class YamlOnlyExtensionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "framework"
        for d in ("prayog", "bin", "tools", "skills", "profiles", "references"):
            shutil.copytree(ROOT / d, cls.root / d, ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("delivery-contract.yaml", "workflow.yaml", "VERSION"):
            shutil.copy(ROOT / f, cls.root / f)
        extend(cls.root)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp)

    def setUp(self) -> None:
        self.work = Path(tempfile.mkdtemp())
        for d in ("fx-api", "fx-meta", "fx-design"):
            shutil.copytree(FX / d, self.work / d)
        # the item is a toy: its spec grounds on the signed solution in the design clone beside it, as every kind's
        self.repo = self.work / "fx-api"
        for p in [*self.repo.rglob("*.md"), *(self.work / "fx-design").rglob("*.md")]:
            p.write_text(p.read_text(encoding="utf-8").replace("\nkind: initiative\n", "\nkind: toy\n"),
                         encoding="utf-8")
        repin_contracts(self.repo, ID)
        toy = self.repo / "docs" / "toy" / ID
        toy.mkdir(parents=True)
        (toy / "record.md").write_text(STAMP.format(status="final"))
        (toy / "notes.md").write_text("notes\n")
        pol = self.repo / ".github" / "prayog" / "policy.json"  # prayog receipt reads the toy gate's signers here
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps({"agents": ["lead"], "autonomy": {"sign": {"toy-gate": {"*": "agent"}}},
                                   "gates": {"toy-gate": {"deciders": ["lead"], "attesters": ["lead"]},
                                             "spec": {"deciders": ["tl"], "attesters": []}}}))
        git(self.repo, "init", "-q"); git(self.repo, "config", "user.email", "t@t"); git(self.repo, "config", "user.name", "t")
        git(self.repo, "remote", "add", "origin", "https://github.com/drivestream-lab/fx-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "papers")
        git(self.repo, "update-ref", "refs/remotes/origin/develop", "HEAD")   # as fetched: the papers merged there

    def tearDown(self) -> None:
        shutil.rmtree(self.work)

    def run_script(self, command: str, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.root / "bin" / "prayog"), command, *args], capture_output=True,
                              text=True, env=env)

    def check(self, node: str) -> dict:
        return json.loads(self.run_script("check", node, ID, "--repo", str(self.repo), "--json").stdout)

    def test_toy_step_and_gate_through_check(self) -> None:
        step = self.check("toy-step")
        self.assertEqual(step["verdict"], "PASS", step["findings"])
        self.assertEqual(step["handoff"], {"path": f"docs/toy/{ID}/record.md", "artifact": "toy-record"})
        g = self.check("toy-gate")
        self.assertEqual((g["verdict"], g["kind"], g["validator"]), ("PASS", "gate", "gates.toy"), g["findings"])
        self.assertEqual(g["drop"], [f"docs/toy/{ID}/notes.md"])  # the record is signed, kept until spec
        self.assertEqual(g["next"], [])  # a signed gate's check leaves its approval (and what follows) to its pull request
        (self.repo / "docs" / "toy" / ID / "record.md").write_text(STAMP.format(status="draft"))
        g = self.check("toy-gate")
        self.assertEqual((g["verdict"], g["drop"]), ("FAIL", []))
        self.assertIn("toy-draft", [f["code"] for f in g["findings"]])

    def test_toy_kind_through_the_shared_spec_gate(self) -> None:
        g = self.check("spec")
        self.assertEqual(g["verdict"], "PASS", g["findings"])
        self.assertIn(f"docs/toy/{ID}/", g["drop"])  # everything in the toy folder is dropped at or before spec
        w = json.loads(self.run_script("check", "spec", ID, "--repo", str(self.repo), "--record", "--json").stdout)
        self.assertEqual(w["record"]["walked"], ["papers.spec", "papers.tests", "papers.spec_review"])  # the bug order, from the toy graph
        self.assertEqual(w["record"]["phase"], "at the spec gate")
        self.assertEqual(self.check("prd")["findings"][0]["code"], "gate-not-on-path")

    def test_receipt_of_the_toy_gate(self) -> None:
        """The toy gate's receipt is its merged pull request, found by the head branch its route names."""
        git(self.repo, "rm", "-q", f"docs/toy/{ID}/notes.md"); git(self.repo, "commit", "-qm", "drop")
        head = git(self.repo, "rev-parse", "HEAD")
        merged = self.work / "merged.json"
        merged.write_text(json.dumps([{"number": 5, "headRefName": f"toy/{ID}", "baseRefName": "develop",
                                       "headRefOid": head, "mergedAt": "2026-12-01T10:00:00Z"}]))
        r = self.run_script("receipt", "toy-gate", ID, "--repo", str(self.repo), "--merged-json", str(merged))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(f"#5@{head}", r.stdout)
        merged.write_text("[]")
        r = self.run_script("receipt", "toy-gate", ID, "--repo", str(self.repo), "--merged-json", str(merged))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing-receipt", r.stdout)

    def test_toy_ticket_type_through_board_plan(self) -> None:
        (self.work / "facts.json").write_text(json.dumps({
            "reached": [], "repos": {"drivestream-lab/fx-api": ["toy-gate"]}, "tickets": {},
            "hold": False, "stopped": False, "stops": []}))
        out = self.run_script("board-plan", "--id", ID, "--kind", "toy", "--intake", "drivestream-lab/fx-meta",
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
