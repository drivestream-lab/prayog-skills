"""#179: the rc.8 forge gate findings. PK-1: a merge GitHub committed and signed (its "Merge pull request" or
"Update branch" button) makes no author, in the shape GraphQL really returns it (no committer user; the git
identity `GitHub <noreply@github.com>`; GitHub's signature); the same identity without GitHub's signature counts. PK-2: attest.py refuses a signer policy-gate would not accept (autonomy.sign,
the governance agents list, the gate's deciders) and names who may sign. LP-2: the contract says policy-gate
refuses while a path the gate drops is still at the head."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import attest  # noqa: E402
import prayog_manifest as pm  # noqa: E402

FX = ROOT / "tests" / "fixtures"
GQL = FX / "forge" / "integrate-pr-github-merges.json"
ID = "INIT-SHOP-012"
POLICY = {"agents": ["agent-bot"], "independent": True,
          "autonomy": {"sign": {"integrate": {"*": "human"}}},
          "gates": {"integrate": {"decider_team": "shop-release", "deciders": ["release-lead"],
                                  "attesters": ["agent-bot"]}}}


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


def nodes() -> list[dict]:
    return [n["commit"] for n in json.loads(GQL.read_text())["data"]["repository"]["pullRequest"]["commits"]["nodes"]]


class GitHubMergeTest(unittest.TestCase):
    def test_the_contract_declares_the_github_committer_identities(self) -> None:
        ind = pm.contract()["independence"]
        self.assertEqual(ind["merge_exempt_committers"], ["web-flow", "noreply@github.com"])
        self.assertEqual(ind["merge_exempt_requires"], "github-signature")

    def test_a_merge_github_committed_reads_with_no_committer_user(self) -> None:
        merge = attest.commit_of(nodes()[1])
        self.assertEqual(merge["committer"], {"login": "", "name": "GitHub", "email": "noreply@github.com"})
        self.assertTrue(merge["github_signed"])
        self.assertTrue(attest.exempt_merge(merge))
        # the person who pressed the merge button is the merge's git author; it does not make them an author
        pr = {"author": {"login": "agent-bot"}, "commits": [attest.commit_of(c) for c in nodes()]}
        self.assertEqual(attest.authors(pr), {"agent-bot"})

    def test_only_a_merge_github_committed_is_exempt(self) -> None:
        github = {"login": "", "name": "GitHub", "email": "NoReply@GitHub.com"}
        self.assertTrue(attest.exempt_merge({"parents": 2, "committer": github, "github_signed": True}))
        self.assertTrue(attest.exempt_merge({"parents": 2, "committer": {"login": "web-flow"}, "github_signed": True}))
        # a web edit (one parent), a commit read without parents, and a merge a person committed all count
        self.assertFalse(attest.exempt_merge({"parents": 1, "committer": github, "github_signed": True}))
        self.assertFalse(attest.exempt_merge({"committer": github, "github_signed": True}))
        person = {"login": "release-lead", "name": "Release Lead", "email": "lead@example.com"}
        self.assertFalse(attest.exempt_merge({"parents": 2, "committer": person, "github_signed": True}))
        self.assertIn("release-lead", attest.authors({"commits": [{"parents": 2, "authors": [{"login": "x"}],
                                                                  "committer": person}]}))


    def test_a_local_merge_with_githubs_identity_but_no_github_signature_counts(self) -> None:
        # `git -c user.name=GitHub -c user.email=noreply@github.com merge …` pushed by hand: same committer, but
        # unsigned, or signed by someone else, so its author is an author (fail closed)
        node = dict(nodes()[1])
        for sig in (None, {"isValid": False, "wasSignedByGitHub": False}, {"isValid": True, "wasSignedByGitHub": False},
                    {"isValid": False, "wasSignedByGitHub": True}):
            c = attest.commit_of(node | {"signature": sig})
            self.assertFalse(attest.exempt_merge(c), sig)
            self.assertIn("release-lead", attest.authors({"author": {"login": "agent-bot"}, "commits": [c]}))


class IntegrateSignTest(unittest.TestCase):
    """The integrate pull request carries the task pull requests the release lead merged on GitHub."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        shutil.copytree(FX / "close-side" / "feature", self.tmp / "feature")
        self.repo = self.tmp / "feature" / "shop-api"
        (self.repo / pm.contract()["policy_json"]["path"]).write_text(json.dumps(POLICY))
        git(self.repo, "init", "-q", "-b", "develop")
        git(self.repo, "remote", "add", "origin", "https://github.com/acme/shop-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "papers")
        git(self.repo, "checkout", "-qb", f"initiative/{ID}-integrate")
        self.facts = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "rm", "-rq", f"docs/spec/{ID}", f"tests/acceptance/{ID}")
        git(self.repo, "commit", "-qm", "drop")
        head = git(self.repo, "rev-parse", "HEAD")
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "pr.json").write_text(GQL.read_text().replace('"HEAD"', f'"{head}"'))
        (bin_dir / "gh").write_text(f"#!/bin/sh\ncat '{bin_dir / 'pr.json'}'\n")
        (bin_dir / "gh").chmod(0o755)
        self.env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}

    def sign(self, signer: str, actor_type: str, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "attest.py"), "integrate", ID, "--pr", "28",
                               "--facts-ref", self.facts, "--signer", signer, "--actor-type", actor_type,
                               "--repo", str(self.repo), "--upstream", f"acme/shop-api#7@{self.facts}", *extra],
                              capture_output=True, text=True, env=self.env)

    def test_the_human_who_merged_the_task_prs_on_github_signs_integrate(self) -> None:
        out = self.sign("release-lead", "human")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("actor: release-lead", out.stdout)

    def test_a_hand_made_merge_with_githubs_identity_makes_the_signer_an_author(self) -> None:
        pr = Path(self.env["PATH"].split(os.pathsep)[0]) / "pr.json"
        d = json.loads(pr.read_text())
        d["data"]["repository"]["pullRequest"]["commits"]["nodes"][3]["commit"]["signature"] = None
        pr.write_text(json.dumps(d))
        out = self.sign("release-lead", "human")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("release-lead is among pull request #28's authors", out.stdout)

    def test_an_agent_where_autonomy_says_human_is_refused_naming_who_may_sign(self) -> None:
        out = self.sign("agent-bot", "agent", "--model", "m-1", "--on-behalf-of", "nikd10x")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("the integrate gate needs a human signer for kind initiative (autonomy.sign.integrate.initiative: "
                      "human) — a person of the shop-release team signs: release-lead", out.stdout)
        self.assertNotIn("attestation:", out.stdout)

    def test_the_actor_type_must_match_the_agents_list_and_the_signer_the_gate(self) -> None:
        out = self.sign("agent-bot", "human")
        self.assertIn("agent-bot is a governance agent", out.stdout)
        out = self.sign("someone", "human")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("someone is not a signer of the integrate gate", out.stdout)
        self.assertIn("who may sign: release-lead", out.stdout)


class SignerRuleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)

    def refusal(self, signer: str, actor_type: str, policy: dict | None) -> str | None:
        if policy is not None:
            pol = self.repo / pm.contract()["policy_json"]["path"]
            pol.parent.mkdir(parents=True, exist_ok=True)
            pol.write_text(json.dumps(policy))
        return attest.signer_refusal("integrate", "initiative", {"--signer": signer, "--actor-type": actor_type},
                                     self.repo)

    def test_no_policy_file_fails_closed(self) -> None:
        self.assertIn("no .github/prayog/policy.json", self.refusal("release-lead", "human", None))

    def test_an_agent_signs_where_autonomy_allows_and_is_named(self) -> None:
        pol = json.loads(json.dumps(POLICY))
        pol["autonomy"]["sign"]["integrate"] = {"initiative": "agent", "*": "human"}
        self.assertIsNone(self.refusal("agent-bot", "agent", pol))
        self.assertIsNone(self.refusal("release-lead", "human", pol))
        self.assertIn("who may sign: release-lead; agents: agent-bot", self.refusal("nobody", "human", pol))
        self.assertIn("release-lead is not a governance agent", self.refusal("release-lead", "agent", pol))


class DropsContractTest(unittest.TestCase):
    def test_policy_gate_refuses_while_a_drop_path_is_at_the_head(self) -> None:
        passes = pm.contract()["policy_checks"]["policy-gate"]["passes"]
        self.assertIn("no path the gate drops (policy.json gates.<gate>.drops", passes)
        self.assertIn("undropped-papers", passes)
        self.assertIn("policy-gate refuses while any `drop:` path",
                      (ROOT / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
