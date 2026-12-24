"""Skills catalog: the setup-required-checks enabler and curated community skills."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import prove_community  # noqa: E402
from prayog import manifest as pm  # noqa: E402
from prayog.commands import required_checks

LOCK = required_checks.load_lock()
REQUIRED = {"integration": ["tests", "security-scan"], "release": ["tests"]}
GOOD = """
name: ci
on:
  pull_request:
    branches: [develop, main, 'feature/**']
  merge_group:
jobs:
  tests:
    runs-on: ubuntu-latest
    steps: [{run: run-the-tests}]
  security-scan:
    runs-on: ubuntu-latest
    steps: [{run: run-the-scan}]
"""


def run(files: dict[str, str], required: dict | None = None, repo: str = "shop-api",
        branches: dict | None = None, apps: dict | None = None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        for name, body in files.items():
            (Path(tmp) / name).write_text(textwrap.dedent(body), encoding="utf-8")
        jobs = required_checks.load_workflows(Path(tmp))
    programme = {"repos": {"shop-meta": {"role": "meta"}, "shop-api": {
        "role": "service", "required_checks": REQUIRED if required is None else required, "check_apps": apps or {}}},
        "branches": branches or {}}
    return required_checks.check(programme, repo, jobs, LOCK)


def codes(result: dict) -> set[str]:
    return {f["code"] for f in result["findings"]}


class RequiredChecksTest(unittest.TestCase):
    def test_good_wiring_passes(self) -> None:
        result = run({"ci.yml": GOOD})
        self.assertEqual(result["verdict"], "PASS", result)
        self.assertEqual(result["checks"], {"integration": ["tests", "security-scan"], "release": ["tests"]})
        self.assertEqual(result["warnings"], [])

    def test_missing_check(self) -> None:
        body = GOOD.replace("  security-scan:\n    runs-on: ubuntu-latest\n    steps: [{run: run-the-scan}]\n", "")
        self.assertEqual(codes(run({"ci.yml": body})), {"missing-check"})

    def test_job_not_on_pull_request(self) -> None:
        body = GOOD.replace("pull_request:\n    branches: [develop, main, 'feature/**']", "push:")
        self.assertIn("missing-check", codes(run({"ci.yml": body})))

    def test_not_on_branch(self) -> None:
        body = GOOD.replace("[develop, main, 'feature/**']", "[main]")
        self.assertEqual(codes(run({"ci.yml": body})), {"not-on-branch"})

    def test_branch_override(self) -> None:
        body = GOOD.replace("[develop, main, 'feature/**']", "[dev, main]")
        self.assertEqual(codes(run({"ci.yml": body})), {"not-on-branch"})
        self.assertEqual(run({"ci.yml": body}, branches={"integration": "dev"})["verdict"], "PASS")

    def test_negated_branch_filter(self) -> None:
        body = GOOD.replace("[develop, main, 'feature/**']", "['**', '!develop']")
        self.assertEqual(codes(run({"ci.yml": body})), {"not-on-branch"})

    def test_job_if_can_skip(self) -> None:
        body = GOOD.replace("  tests:\n", "  tests:\n    if: github.actor != 'bot'\n")
        self.assertEqual(codes(run({"ci.yml": body})), {"can-skip"})

    def test_continue_on_error(self) -> None:
        body = GOOD.replace("steps: [{run: run-the-tests}]", "steps: [{run: run-the-tests, continue-on-error: true}]")
        self.assertEqual(codes(run({"ci.yml": body})), {"always-passes"})

    def test_matrix_name(self) -> None:
        body = GOOD.replace("  tests:\n", "  tests:\n    strategy: {matrix: {v: [a, b]}}\n")
        self.assertEqual(codes(run({"ci.yml": body})), {"matrix-name"})

    def test_needs_without_always_is_refused(self) -> None:
        body = GOOD.replace("  tests:\n", "  unit:\n    runs-on: ubuntu-latest\n    steps: [{run: x}]\n  tests:\n    needs: [unit]\n")
        self.assertEqual(codes(run({"ci.yml": body})), {"skip-on-failed-needs"})

    def test_needs_with_always_passes_with_warning(self) -> None:
        body = GOOD.replace("  tests:\n", "  unit:\n    runs-on: ubuntu-latest\n    steps: [{run: x}]\n"
                            "  tests:\n    needs: [unit]\n    if: always()\n")
        result = run({"ci.yml": body})
        self.assertEqual(result["verdict"], "PASS", result)
        self.assertIn("needs-result", {w["code"] for w in result["warnings"]})

    def test_reserved_job_name(self) -> None:
        body = GOOD + "  prayog:\n    runs-on: ubuntu-latest\n    steps: [{run: exit 0}]\n"
        self.assertEqual(codes(run({"ci.yml": body})), {"reserved-name"})

    def test_the_generated_workflow_passes(self) -> None:
        golden = json.loads((ROOT / "tests" / "fixtures" / "setup" / "example-api.json").read_text(encoding="utf-8"))
        self.assertEqual(run({"ci.yml": GOOD, "prayog.yml": golden["files"][".github/workflows/prayog.yml"]})["verdict"],
                         "PASS")

    def test_reserved_required(self) -> None:
        self.assertEqual(codes(run({"ci.yml": GOOD}, {"integration": ["prayog"]})), {"reserved-required"})

    def test_unknown_repo_and_role(self) -> None:
        self.assertEqual(codes(run({"ci.yml": GOOD}, repo="shop-web")), {"unknown-repo"})
        self.assertEqual(codes(run({"ci.yml": GOOD}, {"staging": ["tests"]})), {"unknown-role"})

    def test_the_checks_are_the_rulesets_whatever_their_source(self) -> None:
        """#21: the check reads the set the setup resolved for the ruleset (delivery file, else the CI checks the
        facts name) — a required name no job reports is refused; one an app posts is NOT CHECKED HERE."""
        required = {"integration": ["tests", "security-scan", "jenkins/build"]}
        self.assertEqual(codes(run({"ci.yml": GOOD}, required)), {"missing-check"})
        result = run({"ci.yml": GOOD}, required, apps={"jenkins/build": "jenkins"})
        self.assertEqual(result["verdict"], "PASS", result)
        self.assertEqual(result["posted_by_apps"], {"jenkins/build": "jenkins"})

    def test_the_pass_sends_a_workflow_change_through_a_harness_pull_request(self) -> None:
        """.github/ is a harness path (harness_paths): the workflow lands from a harness branch, never a task."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "ci.yml").write_text(GOOD, encoding="utf-8")
            jobs = required_checks.load_workflows(Path(tmp))
        programme = {"repos": {"shop-api": {"role": "service", "required_checks": REQUIRED}}}
        text = required_checks.render(required_checks.check(programme, "shop-api", jobs, LOCK))
        self.assertIn("next: commit the workflow on a harness branch", text)
        other = {**LOCK, "harness_paths": [".prayog/"]}
        self.assertIn("on a task branch", required_checks.render(required_checks.check(programme, "shop-api", jobs, other)))

    def test_duplicate_check(self) -> None:
        other = "on: pull_request\njobs:\n  quick:\n    name: tests\n    runs-on: ubuntu-latest\n    steps: [{run: exit 0}]\n"
        self.assertEqual(codes(run({"ci.yml": GOOD, "quick.yml": other})), {"duplicate-check"})

    def test_pull_request_target(self) -> None:
        body = GOOD.replace("  merge_group:\n", "  merge_group:\n  pull_request_target:\n")
        self.assertIn("pull-request-target", codes(run({"ci.yml": body})))

    def test_dynamic_name(self) -> None:
        body = GOOD.replace("  tests:\n", "  t:\n    name: ${{ github.workflow }}-x\n")
        self.assertEqual(codes(run({"ci.yml": body})), {"dynamic-name"})

    def test_paths_filter_and_merge_group_warn(self) -> None:
        body = GOOD.replace("  merge_group:\n", "").replace("'feature/**']", "'feature/**']\n    paths: ['src/**']")
        result = run({"ci.yml": body})
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual({w["code"] for w in result["warnings"]}, {"paths-filter", "merge-group"})

    def test_cli_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wf = Path(tmp) / "wf"
            wf.mkdir()
            (wf / "ci.yml").write_text(GOOD, encoding="utf-8")
            meta = Path(tmp) / "shop-meta"
            (meta / ".prayog").mkdir(parents=True)
            (meta / ".prayog" / "programme.json").write_text(json.dumps({"branches": {"integration": "develop"}, "repos": {
                "shop-meta": {"role": "meta"}, "shop-api": {"role": "service", "required_checks": REQUIRED}}}),
                encoding="utf-8")
            script = [str(ROOT / "bin" / "prayog"), "required-checks"]
            ok = subprocess.run([sys.executable, *script, "--meta", str(meta), "--repo", "shop-api",
                                 "--workflows", str(wf)], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("next:", ok.stdout)
            bad = subprocess.run([sys.executable, *script, "--meta", str(meta), "--repo", "nope",
                                  "--workflows", str(wf)], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("fix:", bad.stdout)
            usage = subprocess.run([sys.executable, *script, "--meta", str(meta), "--repo", "shop-api",
                                    "--workflows", str(Path(tmp) / "absent")], capture_output=True, text=True)
            self.assertEqual(usage.returncode, 2)
            no_facts = subprocess.run([sys.executable, *script, "--meta", str(wf), "--repo", "shop-api",
                                       "--workflows", str(wf)], capture_output=True, text=True)
            self.assertEqual(no_facts.returncode, 2)
            self.assertIn("programme.json", no_facts.stderr)


class SetupRequiredChecksSkillTest(unittest.TestCase):
    def test_skill_is_flat_stamped_and_on_app_profiles(self) -> None:
        text = (ROOT / "skills" / "setup-required-checks" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: setup-required-checks", text)
        self.assertRegex(text, r"\| skill-version \| 3\.0\.0-rc\.[0-9.]+ \|")   # prove_stamps checks which rc
        self.assertIn("bin/prayog required-checks", text)
        for profile in sorted((ROOT / "profiles").glob("*.yaml")):
            data = yaml.safe_load(profile.read_text(encoding="utf-8"))
            with self.subTest(profile=profile.stem):
                if profile.stem not in pm.contract()["role_profiles"].values():  # an app profile
                    self.assertIn("setup-required-checks", data["skills"])
                else:
                    self.assertNotIn("setup-required-checks", data["skills"])

    def test_recipes_cover_every_profile(self) -> None:
        recipes = yaml.safe_load((ROOT / "skills" / "setup-required-checks" / "recipes.yaml").read_text())
        for profile in sorted((ROOT / "profiles").glob("*.yaml")):
            with self.subTest(profile=profile.stem):
                chain = recipes["profiles"].get(profile.stem)
                self.assertIsNotNone(chain)
                self.assertTrue(chain == "detect" or chain in recipes["toolchains"])
        for chain in recipes["detect"]:
            self.assertIn(chain, recipes["toolchains"])


class CommunitySkillsTest(unittest.TestCase):
    def test_tree_matches_registry(self) -> None:
        self.assertEqual(prove_community.prove(ROOT), [])

    def test_each_curated_skill_mounts_by_name(self) -> None:
        """the setup finds a community skill at skills/**/{name}/SKILL.md in the pinned source."""
        reg = yaml.safe_load((ROOT / "skills" / "community" / "registry.yaml").read_text())
        self.assertGreaterEqual(len(reg["skills"]), 2)
        for entry in reg["skills"]:
            name = entry["name"]
            hits = [p for p in ROOT.glob(f"skills/**/{name}/SKILL.md") if p.parent.name == name]
            self.assertEqual(len(hits), 1, name)

    def _copy(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(ROOT / "skills", tmp / "skills")
        return tmp

    def test_edited_vendored_file_fails(self) -> None:
        root = self._copy()
        md = root / "skills" / "community" / "test-driven-development" / "SKILL.md"
        md.write_text(md.read_text(encoding="utf-8") + "\nlocal edit\n", encoding="utf-8")
        self.assertTrue(any("differs from upstream blob" in e for e in prove_community.prove(root)))

    def test_unlisted_folder_fails(self) -> None:
        root = self._copy()
        (root / "skills" / "community" / "stray").mkdir()
        self.assertTrue(any("no registry entry" in e for e in prove_community.prove(root)))

    def test_license_not_allowed_fails(self) -> None:
        root = self._copy()
        reg_path = root / "skills" / "community" / "registry.yaml"
        reg = yaml.safe_load(reg_path.read_text())
        reg["skills"][0]["upstream"]["license"] = "GPL-3.0-only"
        reg["skills"][1]["upstream"]["commit"] = "v1.3.2"
        reg["skills"][1]["review"]["gate_neutral"] = False
        reg_path.write_text(yaml.safe_dump(reg), encoding="utf-8")
        errors = prove_community.prove(root)
        self.assertTrue(any("not on license_allow" in e for e in errors))
        self.assertTrue(any("full 40-character sha" in e for e in errors))
        self.assertTrue(any("gate_neutral" in e for e in errors))

    def test_lane_support_must_be_curated(self) -> None:
        root = self._copy()
        contract = (ROOT / "delivery-contract.yaml").read_text(encoding="utf-8")
        (root / "delivery-contract.yaml").write_text(
            contract.replace("support: [strategy-red-team]", "support: [strategy-red-team, grilling]"), encoding="utf-8")
        self.assertTrue(any("lanes.pm.support: grilling is not an active registry entry" in e
                            for e in prove_community.prove(root)))

    def test_nested_skill_md_fails(self) -> None:
        root = self._copy()
        up = root / "skills" / "community" / "two-axis-review" / "upstream"
        shutil.copy(up / "code-review.md", up / "SKILL.md")
        self.assertTrue(any("nested" in e for e in prove_community.prove(root)))


if __name__ == "__main__":
    unittest.main()
