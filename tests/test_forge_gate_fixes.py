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
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()
            g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
            g("remote", "add", "origin", "https://github.com/acme/hello-api.git")
            g("add", "-A"); g("commit", "-qm", "facts")
            facts = g("rev-parse", "HEAD")
            g("commit", "-q", "--allow-empty", "-m", "drop")
            run = lambda *extra: subprocess.run([sys.executable, str(ROOT / "scripts" / "attest.py"), "spec",
                                                 "INIT-FX-030", "--pr", "8", "--facts-ref", facts,
                                                 "--repo", str(repo), *extra], capture_output=True, text=True)
            self.assertIn("--upstream", run().stdout)  # a spec attestation names its PRD
            (repo / "stray.txt").write_text("x")
            self.assertIn("uncommitted", run("--upstream", f"acme/hello-meta#4@{facts}").stdout)
            (repo / "stray.txt").unlink()
            out = run("--upstream", f"acme/hello-meta#4@{facts}")
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertIn(f"facts-head: {facts}", out.stdout)
            self.assertIn(f"head: {g('rev-parse', 'HEAD')}", out.stdout)
            self.assertIn("repo: acme/hello-api", out.stdout)
            self.assertIn("docs/spec/INIT-FX-030/spec.md:", out.stdout)
            self.assertIn("role: design-decider", out.stdout)
            self.assertIn("skill-version: 3.0.0-rc", out.stdout)
            self.assertIn("lane: ops", out.stdout)
        finally:
            shutil.rmtree(tmp)


class CheckTest(unittest.TestCase):
    def test_gate_next_drops_then_signs_then_syncs_the_board(self):
        r = check.check("spec", "INIT-FX-030", FX / "spec-lane" / "base" / "fx-api")
        line = r["next"][0]
        self.assertLess(line.index("commit the drop"), line.index("sign on the new head"))
        self.assertIn("/sync-board INIT-FX-030", line)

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
