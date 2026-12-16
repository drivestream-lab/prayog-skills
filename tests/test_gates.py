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
FX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "tests"))
from prayog.commands import receipt
from support import fake_gh_run  # noqa: E402
from test_receipts import review  # noqa: E402
ID = "INIT-SHOP-012"
def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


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
        passes = pm.contract()["policy_checks"]["policy-gate"]["passes"]
        self.assertIn("no path the gate drops (policy.json gates.<gate>.drops", passes)
        self.assertIn("undropped-papers", passes)
        self.assertIn("policy-gate refuses while any `drop:` path",
                      (ROOT / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8"))


class CheckTest(unittest.TestCase):
    def test_a_gate_check_leaves_signing_to_sign_gate(self):
        """the check states the facts (PASS, the drop); drop-then-sign and the board are /sign-gate's procedure"""
        r = check.check("spec", "INIT-FX-030", FX / "spec-lane" / "base" / "fx-api")
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["next"], [])
        self.assertTrue(r["drop"])
        skill = (ROOT / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8")
        for step in ("**never the signer** — commits", "prayog check <gate> {id} --ref H", "prayog attest <gate> {id} --pr",
                     "/sync-board {id}"):
            self.assertIn(step, skill)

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
            self.assertNotIn("commit the drop", run().stdout)  # before the drop: /sign-gate says what comes next
            for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # prayog attest signs after the drop
                subprocess.run([*g, "rm", "-rqf", d.rstrip("/")], check=True)
            subprocess.run([*g, "commit", "-qm", "drop"], check=True)
            out = run().stdout
            self.assertNotIn("commit the drop", out)
            self.assertIn("sign on HEAD", out)
            self.assertIn(f"--facts-ref {facts}", out)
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
            r = check.check("spec", "INIT-FX-030", tmp / "fx-api")
            self.assertEqual(r["verdict"], "FAIL")
            self.assertIn("wrong-repo", [f["code"] for f in r["findings"]])
        finally:
            shutil.rmtree(tmp)

    def test_a_missing_prd_source_is_a_finding_not_a_skip(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", tmp / "fx-api")
            r = check.check("spec", "INIT-FX-030", tmp / "fx-api")
            self.assertIn("prd-source-unchecked", [f["code"] for f in r["findings"]])
        finally:
            shutil.rmtree(tmp)


class MetaCloneTest(unittest.TestCase):
    def test_meta_clone_comes_from_prd_source_not_a_glob(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", tmp / "fx-api")
            shutil.copytree(FX / "spec-lane" / "base" / "fx-meta", tmp / "fx-meta")
            shutil.copytree(FX / "spec-lane" / "base" / "fx-meta", tmp / "other-meta")
            shutil.rmtree(tmp / "fx-meta" / "docs" / "prd")
            self.assertIsNone(pm.meta_clone_prd(tmp / "fx-api", "INIT-FX-030"))
        finally:
            shutil.rmtree(tmp)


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
        sign = next(ln for ln in out.stdout.splitlines() if ln.startswith("Next: sign on HEAD"))
        self.assertIn(f"--facts-ref {self.facts}", sign)
        self.assertNotIn("--kind", sign)  # prayog attest finds it on its own
        self.assertIn("--upstream <owner/name>#<PR>@<head> (the merged spec pull request", sign)
        self.assertIn(f"prayog receipt spec {ID}", sign)
        self.assertEqual(check._attest_flags("integrate", ID, "bug", self.repo, self.facts).split()[:2],
                         ["--kind", "bug"])  # a kind prayog attest would not find names --kind

    def test_attest_after_the_drop_needs_no_kind(self) -> None:
        pr = {"headRefOid": self.head, "isDraft": False, "author": {"login": "agent-bot"}, "commits": []}
        out = fake_gh_run(self.tmp, pr, 0, "integrate", ID, "--pr", "28", "--facts-ref", self.facts,
                          "--signer", "release-lead", "--actor-type", "human", "--repo", str(self.repo))
        self.assertNotIn("unknown-kind", out.stdout)
        self.assertIn("add --upstream", out.stdout)  # the one flag it still needs, named
        out = fake_gh_run(self.tmp, pr, 0, "integrate", ID, "--pr", "28", "--facts-ref", self.facts,
                          "--signer", "release-lead", "--actor-type", "human", "--repo", str(self.repo),
                          "--upstream", f"acme/shop-api#7@{self.facts}")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("  kind: initiative", out.stdout)

    def test_receipt_reads_the_kind_from_the_merged_pull_request(self) -> None:
        pr = {"number": 28, "headRefName": f"initiative/{ID}-integrate", "reviews": [], "comments": []}
        self.assertEqual(set(receipt.pr_kinds("integrate", ID, pr).values()), {"initiative"})
        att = "```yaml\nattestation:\n  item: " + ID + "\n  kind: bug\n  gate: integrate\n```\n"  # records.attestation.format
        pr["reviews"] = [review("decider", att, "2026-12-08T10:00:00Z", "a" * 40)]
        empty = self.tmp / "empty"
        empty.mkdir()
        kind, bad = pm.resolve_kind(empty, ID, None, receipt.pr_kinds("integrate", ID, pr))
        self.assertIsNone(kind)
        self.assertIn("ambiguous-kind", bad[0])


if __name__ == "__main__":
    unittest.main()


class RedTeamSettledByTheOwnerTest(unittest.TestCase):
    """One candidate passes the prd gate only on the owner's decision: a red-team skip, or accepting at the
    readiness loop's cap (the escalation the owner answered)."""

    def gate(self, change) -> str:
        import json
        import re
        src = ROOT / "tests" / "fixtures" / "gate" / "bad-unred-teamed"
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(src, repo)
            report = repo / "docs" / "readiness" / "INIT-FX-010" / "report.md"
            text = report.read_text(encoding="utf-8")
            m = re.search(r"```json\n(.*?)\n```", text, re.S)
            doc = json.loads(m.group(1))
            change(doc)
            report.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")
            r = run("gate", "prd", str(repo), "INIT-FX-010")
            return r.stdout

    def test_one_candidate_without_the_owners_decision_is_refused(self):
        self.assertIn("unred-teamed-prd", self.gate(lambda doc: None))

    def test_accepting_at_the_cap_settles_it(self):
        def accept(doc):
            doc["escalation"] = {"q": "Q8", "choice": "accept", "why": "ship it", "accepted": []}
        self.assertNotIn("unred-teamed-prd", self.gate(accept))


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
            doc["assumptions"][0].update(status="open", confirm_by={"who": "orders-team", "stage": "spike"})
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
