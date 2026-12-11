"""Forge gate findings FG-01/11/13 (pre-release forge gate)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import attest  # noqa: E402
import check  # noqa: E402
import prayog_manifest as pm  # noqa: E402

FX = ROOT / "tests" / "fixtures"


class AttestTest(unittest.TestCase):
    def test_folder_digest_matches_the_contract_example(self):
        import yaml
        ex = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text())["records"]["attestation"]["digest"]["example"]
        self.assertEqual(attest.digest(ROOT, ex["directory"]), ex["digest"])
        for path, want in ex["files"].items():
            self.assertEqual(attest.digest(ROOT, path), want)

    def test_prints_head_and_facts_head(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            repo = tmp / "hello-api"
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", repo)
            (repo / ".github" / "prayog").mkdir(parents=True)
            (repo / ".github" / "prayog" / "policy.json").write_text(  # attest.py reads the spec signers here
                '{"gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider", "builder", "merger"], '
                '"attesters": []}}}')
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()
            g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
            g("remote", "add", "origin", "https://github.com/acme/hello-api.git")
            g("add", "-A"); g("commit", "-qm", "facts")
            facts = g("rev-parse", "HEAD")
            for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # attest.py signs after the drop
                g("rm", "-rq", d)
            g("commit", "-q", "-m", "drop")
            head = g("rev-parse", "HEAD")
            pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"},
                  "commits": [{"authors": [{"login": "builder"}, {"login": ""}]}]}
            run = lambda *extra, pr=pr, rc=0, signer="decider": fake_gh_run(  # noqa: E731
                tmp, pr, rc, "spec", "INIT-FX-030", "--pr", "8", "--facts-ref", facts, "--signer", signer,
                "--actor-type", "human", "--repo", str(repo), *extra)
            self.assertIn("--upstream", run().stdout)  # a spec attestation names its PRD
            up = f"acme/hello-meta#4@{facts}"
            (repo / "README.md").write_text("edited\n")  # a tracked file changed (or added)
            g("add", "README.md")
            self.assertIn("uncommitted changes (README.md)", run("--upstream", up).stdout)
            g("rm", "-q", "--cached", "README.md"); (repo / "README.md").unlink()
            # #167: untracked build output (no .gitignore entry) does not count; inside a signed path it does
            (repo / "node_modules" / "x").mkdir(parents=True); (repo / "node_modules" / "x" / "i.js").write_text("x")
            (repo / ".next").mkdir(); (repo / ".next" / "build.json").write_text("{}")
            self.assertNotIn("uncommitted", run("--upstream", up).stdout)
            stray = repo / "docs" / "grounding" / "INIT-FX-030" / "report.md"  # a paper the spec gate drops, back untracked
            stray.parent.mkdir(parents=True, exist_ok=True)
            stray.write_text("x")
            self.assertIn("uncommitted changes (docs/grounding/INIT-FX-030/report.md)", run("--upstream", up).stdout)
            stray.unlink()
            # #144: the pull request cannot be read -> fail closed
            out = run("--upstream", up, rc=1)
            self.assertEqual(out.returncode, 1)
            self.assertIn("cannot read pull request #8's head", out.stdout)
            # #145: a draft, and a signer among the authors
            self.assertIn("draft", run("--upstream", up, pr=pr | {"isDraft": True}).stdout)
            out = run("--upstream", up, signer="Builder")
            self.assertEqual(out.returncode, 1)
            self.assertIn("among pull request #8's authors", out.stdout)
            # #167: a committer is an author; a Co-Authored-By co-author is not
            two = pr | {"author": {"login": "opener"},
                        "commits": [{"authors": [{"login": "builder"}, {"login": "decider"}], "committer": {"login": "merger"}}]}
            self.assertEqual(run("--upstream", up, pr=two).returncode, 0)
            self.assertIn("among pull request #8's authors", run("--upstream", up, pr=two, signer="merger").stdout)
            self.assertIn("not pull request #8's head", run("--upstream", up, pr=pr | {"headRefOid": facts}).stdout)
            out = run("--upstream", up)
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertIn(f"facts-head: {facts}", out.stdout)
            self.assertIn(f"head: {head}", out.stdout)
            self.assertIn("item: INIT-FX-030", out.stdout)
            self.assertIn("kind: initiative", out.stdout)
            self.assertIn("repo: acme/hello-api", out.stdout)
            self.assertIn("docs/spec/INIT-FX-030/spec.md:", out.stdout)
            self.assertIn("docs/specification/adr/adr-0001-typed-error-body.md", out.stdout)
            self.assertIn("role: design-decider", out.stdout)
            self.assertIn("skill-version: 3.0.0-rc", out.stdout)
            self.assertIn("lane: forge", out.stdout)
            self.assertIn("actor: decider", out.stdout)
            self.assertIn("model: n/a", out.stdout)
            # no prd gate on the bug path: the upstream is the triaged intake issue (spec upstream_else)
            self.assertIn("--upstream owner/name#ISSUE", run("--kind", "bug").stdout)
            out = run("--kind", "bug", "--upstream", "acme/hello-api#31")
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertIn("issue: 31", out.stdout)
        finally:
            shutil.rmtree(tmp)


def fake_gh_run(tmp: Path, pr: dict, rc: int, *args: str, script: str = "attest.py") -> subprocess.CompletedProcess:
    """Run a script with a fake `gh` on PATH that prints `pr` as JSON (or fails with rc)."""
    import json
    import os
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    # attest.py reads the pull request through GraphQL: the same facts in the API's shape
    user = lambda a: {"user": {"login": (a or {}).get("login", "")}}  # noqa: E731
    gql = {"headRefOid": pr.get("headRefOid"), "isDraft": pr.get("isDraft"), "author": pr.get("author"),
           "commits": {"nodes": [{"commit": {"oid": c.get("oid"), "parents": {"totalCount": c.get("parents", 1)},
                                              "authors": {"nodes": [user(a) for a in c.get("authors") or []]},
                                              "committer": user(c.get("committer")),
                                              "signature": {"isValid": bool(c.get("github_signed")),
                                                            "wasSignedByGitHub": bool(c.get("github_signed"))}}}
                                 for c in pr.get("commits") or []]}}
    (bin_dir / "pr.json").write_text(json.dumps({"data": {"repository": {"pullRequest": gql}}}))
    gh = bin_dir / "gh"
    gh.write_text(f"#!/bin/sh\n[ {rc} -eq 0 ] || exit {rc}\ncat '{bin_dir / 'pr.json'}'\n")
    gh.chmod(0o755)
    env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], capture_output=True, text=True,
                          env=env)


class CheckTest(unittest.TestCase):
    def test_gate_next_drops_then_signs_then_syncs_the_board(self):
        r = check.check("spec", "INIT-FX-030", FX / "spec-lane" / "base" / "fx-api")
        line = r["next"][0]
        self.assertLess(line.index("commit the drop"), line.index("sign on the new head"))
        self.assertIn("/sync-board INIT-FX-030", line)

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
            run = lambda: subprocess.run([sys.executable, str(ROOT / "scripts" / "check.py"), "spec", "INIT-FX-030",
                                          "--repo", str(repo), "--ref", facts], capture_output=True, text=True)
            self.assertIn("commit the drop", run().stdout)
            for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # attest.py signs after the drop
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
            repo = tmp / "hello-api"
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", repo)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                            "https://github.com/acme/hello-api.git"], check=True)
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
                            "https://github.com/acme/hello-api.git"], check=True)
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


if __name__ == "__main__":
    unittest.main()
