"""Gates: re-runs at the attested head, the drops the contract derives, the kind after a drop, the spec
gate's stamp and meta clone, and what prayog check says to do next at a gate."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm
FIX = ROOT / "tests" / "fixtures"
def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), *args], capture_output=True, text=True,
                          cwd=cwd)
from prayog.commands import check
from prayog.rules.gates import spec as spec_gate
FX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "tests"))
from support import git  # noqa: E402
ID = "INIT-SHOP-012"


class GateAtRefTest(unittest.TestCase):
    def test_prd_gate_rereads_the_attested_head_after_the_drop(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "x-meta"
            shutil.copytree(FIX / "gate" / "good", repo)
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True)  # noqa: E731
            g("init", "-q"); g("add", "-A")
            g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "papers")
            signed = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            shutil.rmtree(repo / "docs" / "readiness")
            g("add", "-A"); g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "drop")
            self.assertIn("FAIL  prd gate", run("gate", "prd", str(repo), "INIT-FX-010").stdout)
            self.assertIn("PASS  prd gate", run("gate", "prd", str(repo), "INIT-FX-010", "--ref", signed).stdout)


class DropsContractTest(unittest.TestCase):
    def test_policy_gate_refuses_while_a_drop_path_is_at_the_head(self) -> None:
        self.assertIn("papers", pm.binding()["check"]["rules"])


class CheckTest(unittest.TestCase):
    def test_a_gate_check_leaves_the_drop_and_the_approval_to_the_pull_request(self):
        """the check states the facts (PASS, the drop); /open-pr commits the drop and the decider approves"""
        r = check.check("spec", "INIT-FX-030", FX / "spec-lane" / "base" / "fx-api")
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["next"], [])
        self.assertTrue(r["drop"])
        skill = " ".join((ROOT / "skills" / "forge" / "open-pr" / "SKILL.md").read_text(encoding="utf-8").split())
        for step in ("prayog check <gate> {id}", "commit the deletion", "an author of the pull request never approves it"):
            self.assertIn(step, skill)

    def test_a_gate_check_summarises_what_the_decider_approves(self):
        """--json summary: the papers the gate signs, callouts, accepted risks and the open items — what /open-pr
        writes into the pull request's description; a step has none."""
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", tmp / "fx-api")
            r = check.check("spec", "INIT-FX-030", tmp / "fx-api")
            s = r["summary"]
            self.assertEqual(set(s), {"signs", "callouts", "accepted_risks", "open", "comparison", "context"})
            self.assertEqual(len(s["context"]), 1)   # an initiative: the intake's context check and its gaps
            self.assertTrue(s["context"][0].startswith("context "), s["context"])
            self.assertIn("docs/spec/INIT-FX-030/spec.md", s["signs"])
            self.assertEqual(len(s["comparison"]), 1)   # appetite · estimates · actual, one line, never a finding
            self.assertTrue(s["comparison"][0].startswith("appetite "), s["comparison"])
            self.assertIn("actual NOT CHECKED HERE", s["comparison"][0])   # a copy with no forge remote
            self.assertEqual(s["open"], [])
            q = tmp / "fx-api" / "docs" / "spec" / "INIT-FX-030" / "questions.md"
            q.write_text(q.read_text(encoding="utf-8") + "\n## Q9 — later\n\n- question: Which log level?\n"
                         "- blocks: false\n", encoding="utf-8")
            s = check.check("spec", "INIT-FX-030", tmp / "fx-api")["summary"]
            self.assertEqual(s["open"], ["docs/spec/INIT-FX-030/questions.md Q9: Which log level?"])
            self.assertIsNone(check.check("write-spec", "INIT-FX-030", tmp / "fx-api")["summary"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_after_the_drop_commit_next_is_sign_on_head(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FX / "spec-lane" / "base", tmp / "base")
            repo = tmp / "base" / "fx-api"
            g = ["git", "-C", str(repo), "-c", "user.name=a", "-c", "user.email=a@example.com"]
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run([*g, "add", "-A"], check=True)
            subprocess.run([*g, "commit", "-qm", "facts"], check=True)
            facts = subprocess.run([*g, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            run = lambda: subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "check", "spec", "INIT-FX-030",
                                          "--repo", str(repo), "--ref", facts], capture_output=True, text=True)
            self.assertNotIn("commit the drop", run().stdout)  # before the drop: /open-pr says what comes next
            for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # the decider approves after the drop
                subprocess.run([*g, "rm", "-rqf", d.rstrip("/")], check=True)
            subprocess.run([*g, "commit", "-qm", "drop"], check=True)
            out = run().stdout
            self.assertNotIn("commit the drop", out)
            head = subprocess.run([*g, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            self.assertIn(f"approve HEAD {head[:12]} on the forge", out)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_a_package_stamped_for_another_repo_fails(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            repo = tmp / "fx-api"
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", repo)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                            "https://github.com/acme/fx-api.git"], check=True)
            r = check.check("write-spec", "INIT-FX-030", repo)
            self.assertIn("wrong-repo", [f["code"] for f in r["findings"]])
        finally:
            shutil.rmtree(tmp)


class SpecGateStampTest(unittest.TestCase):
    def test_the_spec_gate_refuses_a_package_stamped_for_another_repo(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for d in ("fx-api", "fx-meta"):
                shutil.copytree(FX / "spec-lane" / "base" / d, tmp / d)
            subprocess.run(["git", "init", "-q", str(tmp / "fx-api")], check=True)
            subprocess.run(["git", "-C", str(tmp / "fx-api"), "remote", "add", "origin",
                            "https://github.com/acme/fx-api.git"], check=True)
            for a in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"],
                      ["update-ref", "refs/remotes/origin/develop", "HEAD"]):   # as fetched
                subprocess.run(["git", "-C", str(tmp / "fx-api"), *a], check=True, capture_output=True)
            r = check.check("spec", "INIT-FX-030", tmp / "fx-api")
            self.assertEqual(r["verdict"], "FAIL")
            self.assertIn("wrong-repo", [f["code"] for f in r["findings"]])
        finally:
            shutil.rmtree(tmp)

    def test_a_missing_solution_source_is_a_finding_not_a_skip(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", tmp / "fx-api")
            r = check.check("spec", "INIT-FX-030", tmp / "fx-api")
            self.assertIn("ungrounded-solution", [f["code"] for f in r["findings"]])
        finally:
            shutil.rmtree(tmp)


class SignedSolutionTest(unittest.TestCase):
    """The spec lane grounds on the solution and contracts as merged on their repos' integration branches, never
    a clone's working tree."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        for d in ("fx-api", "fx-meta", "fx-design"):
            shutil.copytree(FX / "spec-lane" / "base" / d, self.tmp / d)
        for d in ("fx-design", "fx-api"):
            git(self.tmp / d, "init", "-q", "-b", "develop")
            git(self.tmp / d, "add", "-A")
            git(self.tmp / d, "commit", "-qm", "signed")
        self.sol = self.tmp / "fx-design" / "docs" / "solution" / "INIT-FX-030.md"
        self.ctr = self.tmp / "fx-api" / "contracts" / "INIT-FX-030-CTR-01" / "v1" / "contract.md"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def codes(self) -> list[str]:
        return [f.split(":")[0] for f in spec_gate.gate("INIT-FX-030", "initiative", self.tmp / "fx-api", "spec")]

    def test_the_working_tree_is_not_what_was_signed(self):
        self.assertEqual(self.codes(), [])
        self.sol.write_text(self.sol.read_text().replace("## summary\n", "## summary\nDraft.\n"))
        self.ctr.write_text(self.ctr.read_text().replace("## summary\n", "## summary\nDraft.\n"))
        self.assertEqual(self.codes(), [])   # unmerged edits on a branch: nothing signed changed

    def test_a_solution_merged_after_grounding_is_stale(self):
        self.sol.write_text(self.sol.read_text().replace("## summary\n", "## summary\nRevised.\n"))
        git(self.tmp / "fx-design", "commit", "-qam", "v2")
        self.assertIn("stale-solution", self.codes())

    def test_a_contract_merged_after_grounding_is_stale(self):
        self.ctr.write_text(self.ctr.read_text().replace("## summary\n", "## summary\nRevised.\n"))
        git(self.tmp / "fx-api", "commit", "-qam", "v1 again")
        self.assertIn("stale-contract", self.codes())


class KindAfterTheDropTest(unittest.TestCase):
    """after the integrate drop the papers that carried `kind:` are gone; the branch and the drop
    still name it, so --kind is needed only when they disagree."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(FX / "close-side" / "feature", self.tmp / "feature")
        self.repo = self.tmp / "feature" / "shop-api"
        git(self.repo, "init", "-q", "-b", "develop")
        git(self.repo, "remote", "add", "origin", "https://github.com/acme/shop-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "papers")
        git(self.repo, "checkout", "-qb", f"initiative/{ID}-integrate")
        self.facts = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "rm", "-rq", f"docs/spec/{ID}", f"tests/acceptance/{ID}")
        git(self.repo, "commit", "-qm", "drop")
        self.head = git(self.repo, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_kind_comes_from_the_branch_or_the_drop(self) -> None:
        self.assertEqual(pm.item_kind(self.repo, ID), (None, []))
        self.assertEqual(pm.resolve_kind(self.repo, ID), ("initiative", []))
        self.assertEqual(pm.kind_at(self.repo, self.facts, ID), "initiative")
        git(self.repo, "checkout", "-qb", "scratch")  # a branch that names no kind: the drop still does
        self.assertEqual(pm.resolve_kind(self.repo, ID), ("initiative", []))
        git(self.repo, "checkout", "-qb", f"bug/{ID}-integrate")
        kind, bad = pm.resolve_kind(self.repo, ID)
        self.assertIsNone(kind)
        self.assertIn("ambiguous-kind", bad[0])
        self.assertIn(f"branch bug/{ID}-integrate: bug", bad[0])
        self.assertEqual(pm.resolve_kind(self.repo, ID, "initiative"), ("initiative", []))

    def test_check_after_the_drop_names_the_flags_it_needs(self) -> None:
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "check", "integrate", ID,  # noqa: E731
                                         "--repo", str(self.repo), *a], capture_output=True, text=True)
        out = run()
        self.assertNotIn("unknown-kind", out.stdout)
        self.assertIn(f"prayog check integrate {ID} --ref {self.head[:12]}^", out.stdout)
        out = run("--ref", self.facts)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn(f"Next: approve HEAD {self.head[:12]} on the forge", out.stdout)


if __name__ == "__main__":
    unittest.main()


class SpikeIsBeforeThePrdGateTest(unittest.TestCase):
    """An assumption due at a spike is settled before the PRD is signed: open, it fails the prd gate."""

    def test_an_open_spike_assumption_fails_the_gate(self):
        import json
        import re
        from prayog.rules.papers import prd as prd_lint
        src = ROOT / "tests" / "fixtures" / "gate" / "good"
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(src, repo)
            prd = repo / "docs" / "prd" / "INIT-FX-010.md"
            text = prd.read_text(encoding="utf-8")
            m = re.search(r"```json\n(.*?)\n```", text, re.S)
            doc = json.loads(m.group(1))
            doc["assumptions"][0].update(status="open", confirm_by={"who": "orders-team", "stage": "readiness"})
            doc["assumptions"][0].pop("status_note", None)
            prd.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")
            errs = prd_lint.lint(prd, gate="prd")
            self.assertTrue(any(e.startswith("assumption-open-at-gate") for e in errs), errs)


class OpenQuestionAtThePrdGateTest(unittest.TestCase):
    """A signed PRD carries no open product question: every lane after the gate reads one answer, never asks again."""

    def test_an_open_question_fails_the_gate(self):
        import json
        import re
        from prayog.rules.papers import prd as prd_lint
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(ROOT / "tests" / "fixtures" / "gate" / "good", repo)
            prd = repo / "docs" / "prd" / "INIT-FX-010.md"
            text = prd.read_text(encoding="utf-8")
            m = re.search(r"```json\n(.*?)\n```", text, re.S)
            doc = json.loads(m.group(1))
            doc["ids"]["open_questions"] = [{"id": "OPQ-01", "owner": "PM", "blocking": False, "required_by": "spec",
                                             "default": "90 days"}]
            prd.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")
            self.assertTrue(any(e.startswith("open-question-at-gate: OPQ-01") for e in prd_lint.lint(prd, gate="prd")))
