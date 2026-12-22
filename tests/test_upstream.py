"""Every handover starts from the integration branch (references/sources.md § Upstream): a step's upstream gates are
derived from its consumes; `prayog upstream` (run by `prayog claim` and every gate) reads each upstream paper on its
repo's integration branch as programme.json names it, and refuses one not there (unsigned-upstream) or changed there
since the step read it (stale-upstream). Real git repos with develop and lane branches."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm  # noqa: E402

from support import git  # noqa: E402

ID = "INIT-TST-001"
KIND = "initiative"


def paper(m: dict, kind: str = KIND) -> str:
    return f"---\nkind: {kind}\n---\n# p\n\n## manifest\n\n```json\n{json.dumps(m)}\n```\n"


class Derived(unittest.TestCase):
    """The upstream gates come from consumes: each consumed artifact's signing gate, never the step's own."""

    def ups(self, step: str) -> set[str]:
        return {x["gate"] for x in pm.step_upstream(step)}

    def test_each_steps_upstream_is_the_signing_gate_of_what_it_consumes(self):
        self.assertEqual(self.ups("map-impact"), {"prd"})
        self.assertEqual(self.ups("write-contract"), {"solution", "prd"})
        self.assertEqual(self.ups("ground-solution"), {"solution", "contract"})
        self.assertEqual(self.ups("write-spec"), {"solution", "contract"})
        self.assertEqual(self.ups("plan-build"), {"solution", "spec", "contract"})
        self.assertEqual(self.ups("build-task"), {"spec", "plan", "contract"})

    def test_an_input_of_the_steps_own_gate_is_never_upstream(self):
        self.assertNotIn("grounding-report", {x["artifact"] for x in pm.step_upstream("write-spec")})
        self.assertEqual(pm.step_upstream("review-spec"), [])
        self.assertEqual(pm.step_upstream("write-prd-red"), [])

    def test_a_gates_upstream_is_derived_and_hands_over_past_a_gate_that_does_not_hold(self):
        self.assertEqual(pm.gate_upstream("task", KIND, lambda _: True), ["contract", "spec", "plan"])
        self.assertEqual(pm.gate_upstream("task", KIND, lambda _: False), ["solution", "contract", "spec"])
        self.assertEqual(pm.gate_upstream("spec", KIND, lambda _: True), ["solution", "contract"])
        self.assertEqual(pm.gate_upstream("integrate", KIND, lambda _: True), ["spec"])
        self.assertNotIn("upstream", pm.gates()["spec"])


class Programme(unittest.TestCase):
    """meta, solution-design and a service repo side by side, each on develop; papers reach develop by a merge."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.meta = self.repo("tst-meta", {".prayog/programme.json": json.dumps({
            "branches": {"integration": "develop", "feature": "feature/{id}", "release": "main"},
            "repos": {"tst-meta": {"role": "meta"}, "tst-design": {"role": "solution-design"},
                      "tst-api": {"role": "service"}}}),
            f"docs/prd/{ID}.md": paper({"item": ID})})
        self.design = self.repo("tst-design", {"README.md": "design\n"})
        self.api = self.repo("tst-api", {"README.md": "api\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def repo(self, name: str, files: dict[str, str]) -> Path:
        r = self.root / name
        r.mkdir()
        git(r, "init", "-q", "-b", "develop")
        self.commit(r, files, "seed")
        return r

    def commit(self, r: Path, files: dict[str, str], msg: str) -> str:
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text, encoding="utf-8")
        git(r, "add", "-A")
        git(r, "commit", "-qm", msg)
        return git(r, "rev-parse", "HEAD")

    def on_lane(self, r: Path, branch: str, files: dict[str, str]) -> str:
        """Commit on a lane branch, then come back to develop: the papers are not signed."""
        git(r, "switch", "-q", "-c", branch)
        sha = self.commit(r, files, f"lane {branch}")
        git(r, "switch", "-q", "develop")
        return sha

    def sign_solution(self, text: str = "") -> str:
        return self.commit(self.design, {f"docs/solution/{ID}.md": paper({"item": ID, "contracts": [], "v": text}),
                                         f"docs/impact/{ID}.md": paper({"item": ID, "repos": []})}, "solution gate")

    def check(self, step: str, here: Path, contract: str | None = None) -> tuple[list[str], list[str]]:
        from prayog.commands.frontier import Frontier
        return pm.upstream_refusals(step, ID, here, KIND, Frontier(here, ID, KIND).cond, contract)

    def codes(self, refuse: list[str]) -> list[str]:
        return sorted({r.split(":")[0] for r in refuse})

    # ------------------------------------------------------------------ unsigned
    def test_an_upstream_only_on_its_lane_branch_is_unsigned(self):
        self.on_lane(self.design, f"{KIND}/{ID}-solution", {f"docs/solution/{ID}.md": paper({"item": ID}),
                                                            f"docs/impact/{ID}.md": paper({"item": ID})})
        refuse, _ = self.check("ground-solution", self.api)
        self.assertEqual(self.codes(refuse), ["unsigned-upstream"])
        self.assertIn(f"docs/solution/{ID}.md (solution, the solution gate's) is not on tst-design's develop",
                      " ".join(refuse))
        git(self.design, "merge", "-q", f"{KIND}/{ID}-solution")
        refuse, reads = self.check("ground-solution", self.api)
        self.assertEqual(refuse, [])
        tip = git(self.design, "rev-parse", "develop")
        self.assertIn(f"source: solution tst-design docs/solution/{ID}.md {tip}", reads)

    def test_a_signed_contract_the_repo_consumes_is_read_on_its_provider(self):
        sol = {"item": ID, "contracts": [{"id": "CTR-01", "version": 1, "provider": "tst-api", "consumers": ["tst-web"]}]}
        self.commit(self.design, {f"docs/solution/{ID}.md": paper(sol), f"docs/impact/{ID}.md": paper({"item": ID})},
                    "solution gate")
        rel = f"contracts/{ID}-CTR-01/v1/contract.md"
        self.on_lane(self.api, f"{KIND}/{ID}-contract-CTR-01", {rel: "# CTR-01\n"})
        refuse, _ = self.check("ground-solution", self.api)
        self.assertEqual(self.codes(refuse), ["unsigned-upstream"])
        self.assertIn(f"{rel} (contract, the contract gate's) is not on tst-api's develop", refuse[0])
        git(self.api, "merge", "-q", f"{KIND}/{ID}-contract-CTR-01")
        self.assertEqual(self.check("ground-solution", self.api)[0], [])

    # ------------------------------------------------------------------ stale
    def test_an_upstream_changed_on_develop_since_it_was_read_is_stale(self):
        v1 = self.sign_solution("v1")
        report = {"item": ID, "sources": [{"artifact": "solution", "repo": "tst-design",
                                           "path": f"docs/solution/{ID}.md", "commit": v1, "status": "signed"}]}
        git(self.api, "switch", "-q", "-c", f"{KIND}/{ID}")
        self.commit(self.api, {f"docs/grounding/{ID}/report.md": paper(report)}, "grounding")
        self.assertEqual(self.check("ground-solution", self.api)[0], [])
        self.sign_solution("v2")   # the solution gate signs a revision
        refuse, _ = self.check("ground-solution", self.api)
        self.assertEqual(self.codes(refuse), ["stale-upstream"])
        self.assertIn(f"docs/grounding/{ID}/report.md read docs/solution/{ID}.md at {v1[:12]}", refuse[0])

    def test_the_gate_refuses_a_stale_upstream_too(self):
        v1 = self.sign_solution("v1")
        manifest = {"sources": [{"artifact": "solution", "repo": "tst-design", "path": f"docs/solution/{ID}.md",
                                 "commit": v1, "status": "signed"}]}
        git(self.api, "switch", "-q", "-c", f"{KIND}/{ID}")
        self.commit(self.api, {f"docs/spec/{ID}/spec.md": paper(manifest)}, "spec")
        from prayog.commands.frontier import Frontier
        gate = lambda: pm.gate_upstream_refusals("spec", ID, self.api, KIND, Frontier(self.api, ID, KIND).cond)  # noqa: E731
        self.assertEqual(gate(), [])
        self.sign_solution("v2")
        self.assertEqual(self.codes(gate()), ["stale-upstream"])

    # ------------------------------------------------------------------ the branch read
    def test_only_the_integration_branch_programme_json_names_is_read_never_main_or_head(self):
        git(self.design, "switch", "-q", "-c", "main")
        self.sign_solution("on main")              # main has it, and it is checked out (HEAD)
        git(self.design, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/heads/main")
        self.assertTrue((self.design / "docs" / "solution" / f"{ID}.md").is_file())
        refuse, _ = self.check("ground-solution", self.api)
        self.assertEqual(self.codes(refuse), ["unsigned-upstream"])
        self.assertIn("is not on tst-design's develop", refuse[0])
        self.assertEqual(pm.integration_ref(self.design), "develop")

    def test_a_working_tree_change_is_never_read(self):
        v1 = self.sign_solution("v1")
        (self.design / "docs" / "solution" / f"{ID}.md").write_text(paper({"item": ID, "v": "edited, uncommitted"}))
        report = {"item": ID, "sources": [{"artifact": "solution", "repo": "tst-design",
                                           "path": f"docs/solution/{ID}.md", "commit": v1, "status": "signed"}]}
        git(self.api, "switch", "-q", "-c", f"{KIND}/{ID}")
        self.commit(self.api, {f"docs/grounding/{ID}/report.md": paper(report)}, "grounding")
        refuse, reads = self.check("ground-solution", self.api)
        self.assertEqual(refuse, [])
        self.assertIn(f"source: solution tst-design docs/solution/{ID}.md {v1}", reads)
        self.assertIn('"v": "v1"', pm.signed_text(self.design, f"docs/solution/{ID}.md"))

    def test_a_missing_integration_branch_is_a_clear_refusal(self):
        self.sign_solution()
        git(self.design, "branch", "-q", "-m", "develop", "trunk")
        refuse, _ = self.check("ground-solution", self.api)
        self.assertEqual(self.codes(refuse), ["missing-integration-branch"])
        facts = json.loads((self.meta / ".prayog" / "programme.json").read_text())
        del facts["branches"]
        (self.meta / ".prayog" / "programme.json").write_text(json.dumps(facts))
        with self.assertRaisesRegex(pm.IntegrationError, "^no-integration-branch: "):
            pm.integration_ref(self.design)

    def test_a_remote_is_fetched_first_and_read_as_origin(self):
        bare = self.root / "remote" / "tst-design.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.design), str(bare)], check=True)
        git(self.design, "remote", "add", "origin", str(bare))
        git(self.design, "fetch", "-q", "origin")
        other = self.root / "other-clone"
        subprocess.run(["git", "clone", "-q", "-b", "develop", str(bare), str(other)], check=True)
        self.sign_solution_in(other)
        git(other, "push", "-q", "origin", "develop")   # signed on the forge, not fetched here yet
        self.assertEqual(self.check("ground-solution", self.api)[0], [])
        self.assertEqual(pm.integration_ref(self.design), "origin/develop")
        git(self.design, "remote", "set-url", "origin", str(self.root / "gone.git"))
        self.assertEqual(self.codes(self.check("ground-solution", self.api)[0]), ["unfetched-upstream"])

    def sign_solution_in(self, r: Path) -> None:
        self.commit(r, {f"docs/solution/{ID}.md": paper({"item": ID, "contracts": []}),
                        f"docs/impact/{ID}.md": paper({"item": ID})}, "solution gate")

    # ------------------------------------------------------------------ same lane (gap 7)
    def test_an_input_of_the_same_lane_is_never_checked_as_upstream(self):
        self.sign_solution()
        git(self.api, "switch", "-q", "-c", f"{KIND}/{ID}")
        self.commit(self.api, {f"docs/grounding/{ID}/report.md": paper({"item": ID})}, "grounding, lane only")
        self.assertFalse(pm._git_out(self.api, "rev-parse", "-q", "--verify", f"develop:docs/grounding/{ID}/report.md"))
        self.assertEqual(self.check("write-spec", self.api)[0], [])
        from prayog.commands.frontier import Frontier
        self.assertEqual(pm.gate_upstream_refusals("spec", ID, self.api, KIND, Frontier(self.api, ID, KIND).cond), [])

    # ------------------------------------------------------------------ claim
    def test_claim_refuses_a_step_whose_upstream_is_not_signed(self):
        git(self.api, "switch", "-q", "-c", f"{KIND}/{ID}")
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_COMMITTER_NAME": "t"}
        git(self.api, "config", "user.name", "t")
        git(self.api, "config", "user.email", "t@example.com")
        run = lambda: subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "claim", "ground-solution", ID,  # noqa: E731
                                      "--repo", str(self.api)], capture_output=True, text=True, env=env)
        out = run()
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("REFUSED  unsigned-upstream:", out.stdout)
        self.assertIn("nothing claimed", out.stdout)
        self.sign_solution()
        out = run()
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        cli = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "upstream", "ground-solution", ID,
                              "--repo", str(self.api)], capture_output=True, text=True)
        self.assertIn(f"PASS  upstream of /ground-solution for {ID}", cli.stdout)
        self.assertIn(f"source: impact tst-design docs/impact/{ID}.md", cli.stdout)


if __name__ == "__main__":
    unittest.main()
