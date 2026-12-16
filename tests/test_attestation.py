"""Attestations: who may sign (autonomy, deciders, independence from every author, merge commits GitHub
made), the digests, and the papers dropped before signing."""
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
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm
from prayog.facts import pr as pr_facts
from prayog.facts import repo as git_repo
FX = ROOT / "tests" / "fixtures"
GQL = FX / "forge" / "integrate-pr-github-merges.json"
ID = "INIT-SHOP-012"
sys.path.insert(0, str(ROOT / "tests"))
from support import independence  # noqa: E402
POLICY = {**independence(), "org": "shop-org", "agents": ["agent-bot"], "independent": True,
          "autonomy": {"sign": {"integrate": {"*": "human"}}},
          "gates": {"integrate": {"decider_team": "shop-release", "deciders": ["release-lead"],
                                  "attesters": ["agent-bot"]}}}
def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *a],
                          check=True, capture_output=True, text=True).stdout.strip()
def nodes() -> list[dict]:
    return [n["commit"] for n in json.loads(GQL.read_text())["data"]["repository"]["pullRequest"]["commits"]["nodes"]]
sys.path.insert(0, str(ROOT / "tests"))
from prayog.commands import check
from prayog.rules.gates import task as task_gate
from support import GH_TEAMS_PY, GH_TEAMS_SH, authors, codes, github_merge  # noqa: E402
LANE = ROOT / "tests" / "fixtures" / "build-lane"
SHOP = "INIT-SHOP-012"
MERGE = "4444444444444444444444444444444444444444"
def merge_commit(committer: str, author: str = "qa-b") -> dict:
    """A merge commit on the task pull request (two parents) between its two commits."""
    return {"oid": MERGE, "committedDate": "2026-12-07T09:15:00Z", "parents": 2,
            "authors": [{"login": author}], "committer": {"login": committer}, "github_signed": committer == "web-flow"}
def fake_gh(tmp: Path, script: str) -> dict:
    """An environment whose `gh` is a Python script (argv in sys.argv[1:])."""
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    gh = bin_dir / "gh"
    gh.write_text(f"#!{sys.executable}\n{GH_TEAMS_PY}import json, sys\nargs = sys.argv[1:]\n{script}\n", encoding="utf-8")
    gh.chmod(0o755)
    return {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}
def fake_gh_run(tmp: Path, pr: dict, rc: int, *args: str, command: str = "attest") -> subprocess.CompletedProcess:
    """Run a script with a fake `gh` on PATH that prints `pr` as JSON (or fails with rc)."""
    import json
    import os
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    # prayog attest reads the pull request through GraphQL: the same facts in the API's shape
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
    gh.write_text(f"#!/bin/sh\n{GH_TEAMS_SH}[ {rc} -eq 0 ] || exit {rc}\ncat '{bin_dir / 'pr.json'}'\n")
    gh.chmod(0o755)
    env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), command, *args], capture_output=True, text=True,
                          env=env)


class GitHubMergeTest(unittest.TestCase):
    def test_the_contract_declares_the_github_committer_identities(self) -> None:
        ind = pm.contract()["independence"]
        self.assertEqual(ind["merge_exempt_committers"], ["web-flow", "noreply@github.com"])
        self.assertEqual(ind["merge_exempt_requires"], "github-signature")

    def test_a_merge_github_committed_reads_with_no_committer_user(self) -> None:
        merge = pr_facts.commit_of(nodes()[1])
        self.assertEqual(merge["committer"], {"login": "", "name": "GitHub", "email": "noreply@github.com"})
        self.assertTrue(merge["github_signed"])
        self.assertTrue(github_merge(merge))
        # the person who pressed the merge button is the merge's git author; it does not make them an author
        pr = {"author": {"login": "agent-bot"}, "commits": [pr_facts.commit_of(c) for c in nodes()]}
        self.assertEqual(authors(pr), {"agent-bot"})

    def test_only_a_merge_github_committed_is_exempt(self) -> None:
        github = {"login": "", "name": "GitHub", "email": "NoReply@GitHub.com"}
        self.assertTrue(github_merge({"parents": 2, "committer": github, "github_signed": True}))
        self.assertTrue(github_merge({"parents": 2, "committer": {"login": "web-flow"}, "github_signed": True}))
        # a web edit (one parent), a commit read without parents, and a merge a person committed all count
        self.assertFalse(github_merge({"parents": 1, "committer": github, "github_signed": True}))
        self.assertFalse(github_merge({"committer": github, "github_signed": True}))
        person = {"login": "release-lead", "name": "Release Lead", "email": "lead@example.com"}
        self.assertFalse(github_merge({"parents": 2, "committer": person, "github_signed": True}))
        self.assertIn("release-lead", authors({"commits": [{"parents": 2, "authors": [{"login": "x"}],
                                                                  "committer": person}]}))


    def test_a_local_merge_with_githubs_identity_but_no_github_signature_counts(self) -> None:
        # `git -c user.name=GitHub -c user.email=noreply@github.com merge …` pushed by hand: same committer, but
        # unsigned, or signed by someone else, so its author is an author (fail closed)
        node = dict(nodes()[1])
        for sig in (None, {"isValid": False, "wasSignedByGitHub": False}, {"isValid": True, "wasSignedByGitHub": False},
                    {"isValid": False, "wasSignedByGitHub": True}):
            c = pr_facts.commit_of(node | {"signature": sig})
            self.assertFalse(github_merge(c), sig)
            self.assertIn("release-lead", authors({"author": {"login": "agent-bot"}, "commits": [c]}))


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
        (bin_dir / "gh").write_text(f"#!/bin/sh\n{GH_TEAMS_SH}cat '{bin_dir / 'pr.json'}'\n")
        (bin_dir / "gh").chmod(0o755)
        self.env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}

    def sign(self, signer: str, actor_type: str, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "attest", "integrate", ID, "--pr", "28",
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
        from prayog.commands import attest
        from prayog.rules import policy
        pol, why, _ = attest.signer_policy("integrate", "initiative", signer, self.repo)
        return why or policy.signer_problem(pol, "integrate", "initiative", signer, actor_type) or None

    def test_no_policy_file_fails_closed(self) -> None:
        self.assertIn("no .github/prayog/policy.json", self.refusal("release-lead", "human", None))

    def test_an_agent_signs_where_autonomy_allows_and_is_named(self) -> None:
        pol = json.loads(json.dumps(POLICY))
        pol["autonomy"]["sign"]["integrate"] = {"initiative": "agent", "*": "human"}
        self.assertIsNone(self.refusal("agent-bot", "agent", pol))
        self.assertIsNone(self.refusal("release-lead", "human", pol))
        self.assertIn("who may sign: release-lead; agents: agent-bot", self.refusal("nobody", "human", pol))
        self.assertIn("release-lead is not a governance agent", self.refusal("release-lead", "agent", pol))


class AttestPapersNotDroppedTest(unittest.TestCase):
    """the spec package; the spec gate drops the grounding and the spec lane's working papers."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for d in ("fx-api", "fx-meta"):  # the spec gate reads the PRD in the meta clone beside the repo
            shutil.copytree(FX / "spec-lane" / "base" / d, self.tmp / d)
        self.repo = self.tmp / "fx-api"
        (self.repo / ".github" / "prayog").mkdir(parents=True)
        (self.repo / ".github" / "prayog" / "policy.json").write_text(
            json.dumps({**independence(), "org": "fx-org",
                        "gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider"], "attesters": []}}}))
        git(self.repo, "init", "-q")
        git(self.repo, "remote", "add", "origin", "https://github.com/drivestream-lab/fx-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "facts")
        self.facts = git(self.repo, "rev-parse", "HEAD")

    def attest(self) -> subprocess.CompletedProcess:
        head = git(self.repo, "rev-parse", "HEAD")
        pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"},
              "commits": [{"authors": [{"login": "builder"}], "committer": {"login": "builder"}}]}
        return fake_gh_run(self.tmp, pr, 0, "spec", "INIT-FX-030", "--pr", "8", "--facts-ref", self.facts,
                           "--signer", "decider", "--actor-type", "human", "--repo", str(self.repo),
                           "--upstream", f"acme/fx-meta#4@{self.facts}")

    def test_refuses_until_the_drop_is_committed(self) -> None:
        drops = check.check("spec", "INIT-FX-030", self.repo)["drop"]
        self.assertTrue(drops)
        out = self.attest()
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertEqual(out.stdout.strip(), f"FAIL  papers not dropped: {', '.join(drops)} — commit the drop "
                                             f"(the PR's opener or agent), then sign")
        self.assertNotIn("attestation:", out.stdout)
        for d in drops[1:]:  # half a drop is still not the drop
            git(self.repo, "rm", "-rq", d)
        git(self.repo, "commit", "-qm", "part of the drop")
        out = self.attest()
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn(f"FAIL  papers not dropped: {drops[0]} —", out.stdout)
        git(self.repo, "rm", "-rq", drops[0]); git(self.repo, "commit", "-qm", "the rest of the drop")
        out = self.attest()
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn(f"facts-head: {self.facts}", out.stdout)


class AttestationDigestAlgorithmTest(unittest.TestCase):
    def att(self, version: str, **extra) -> dict:
        return {"item": "INIT-SHOP-012", "kind": "initiative", "gate": "release", "repo": "acme/shop-api",
                "pull-request": "9", "head": "a" * 40, "facts-head": "a" * 40, "digests": {}, "artifact-paths": [],
                "upstream-heads": [], "stamp": {"skill": "sign-gate", "skill-version": version}, **extra}

    def test_an_attestation_names_its_digest_algorithm(self) -> None:
        """every attestation names sha256, whatever skill-version wrote it (policy.digest_problem)."""
        from prayog.rules import policy
        f = policy.Facts(number=9, head_sha="a" * 40, head_ref="", base_ref="", opener="",
                         ancestors={"a" * 40}, contents={"a" * 40: {"x.md": "d"}})
        problem = lambda att: policy.digest_problem({}, f, att, "release", "INIT-SHOP-012")  # noqa: E731
        self.assertIn("lacks digest-algorithm", problem(self.att("3.0.0-rc.8")))
        self.assertIn("lacks digest-algorithm", problem(self.att("3.0.0-rc.9")))
        self.assertIn("is not sha256", problem(self.att("3.0.0-rc.8", **{"digest-algorithm": "md5"})))
        signed = self.att("3.0.0-rc.9", **{"digest-algorithm": "sha256", "artifact-paths": ["x.md"],
                                           "digests": {"x.md": "d"}})
        self.assertEqual(problem(signed), "")


class MergeAuthorsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.addCleanup(os.environ.pop, "PRAYOG_PR_JSON", None)
        self.repo = self.tmp / "shop-api"
        shutil.copytree(LANE / "base" / "shop-api", self.repo)
        self.happy = json.loads((LANE / "pr" / "happy.json").read_text(encoding="utf-8"))

    def gate(self, facts: dict) -> list[str]:
        f = self.tmp / "pr.json"
        f.write_text(json.dumps(facts), encoding="utf-8")
        os.environ["PRAYOG_PR_JSON"] = str(f)
        return task_gate.gate(SHOP, "initiative", self.repo, "task")

    def test_the_contract_counts_merge_commits_but_web_flow(self) -> None:
        ind = pm.contract()["independence"]
        self.assertEqual((ind["merge_commits"], ind["merge_exempt_committers"]), ("count", ["web-flow", "noreply@github.com"]))
        self.assertEqual(ind["merge_exempt_requires"], "github-signature")
        pr = {"author": {"login": "dev-c"}, "commits": [merge_commit("qa-b")]}
        self.assertEqual(authors(pr), {"dev-c", "qa-b"})
        pr["commits"] = [merge_commit("web-flow", author="qa-b")]
        self.assertEqual(authors(pr), {"dev-c"})
        # web-flow on an ordinary commit (a web edit) exempts nothing; a commit read without parents never is
        pr["commits"] = [{"parents": 1, "authors": [{"login": "qa-b"}], "committer": {"login": "web-flow"}},
                         {"authors": [{"login": "rev-d"}], "committer": {"login": "web-flow"}}]
        self.assertEqual(authors(pr), {"dev-c", "qa-b", "rev-d"})  # GitHub's identity is never an author
        # a Co-Authored-By co-author still never counts, merge or not
        pr["commits"] = [merge_commit("qa-b") | {"authors": [{"login": "qa-b"}, {"login": "rev-d"}]}]
        self.assertNotIn("rev-d", authors(pr))

    def test_a_conflict_resolution_in_a_merge_makes_the_verifier_an_author(self) -> None:
        self.assertEqual(self.gate(self.happy), [])
        facts = json.loads(json.dumps(self.happy))
        facts["commits"].insert(1, merge_commit("qa-b"))  # qa-b, the verifier, resolved a conflict by hand
        found = self.gate(facts)
        self.assertIn("not-independent", codes(found), found)
        self.assertTrue(any("task/verified was set by an author (qa-b)" in f for f in found), found)
        # the same merge made with GitHub's "Update branch" button (committer web-flow) makes no author
        facts["commits"][1] = merge_commit("web-flow")
        self.assertEqual(self.gate(facts), [])

    def test_attest_refuses_a_signer_who_made_a_merge_commit(self) -> None:
        repo = self.tmp / "fx-api"
        shutil.copytree(ROOT / "tests" / "fixtures" / "spec-lane" / "base" / "fx-api", repo)
        (repo / ".github" / "prayog").mkdir(parents=True)
        (repo / ".github" / "prayog" / "policy.json").write_text(  # prayog attest reads the spec signers here
            json.dumps({**independence(), "org": "fx-org",
                        "gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider"], "attesters": []}}}))
        git(repo, "init", "-q")
        git(repo, "remote", "add", "origin", "https://github.com/acme/fx-api.git")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "facts")
        facts = git(repo, "rev-parse", "HEAD")
        for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # prayog attest signs after the drop
            git(repo, "rm", "-rq", d)
        git(repo, "commit", "-qm", "drop")
        head = git(repo, "rev-parse", "HEAD")
        merge = {"oid": head, "parents": 2, "authors": [{"login": "decider"}], "committer": {"login": "decider"}}
        pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"},
              "commits": [{"authors": [{"login": "builder"}], "committer": {"login": "builder"}}, merge]}
        run = lambda pr: fake_gh_run(self.tmp, pr, 0, "spec", "INIT-FX-030", "--pr", "8", "--facts-ref", facts,  # noqa: E731
                                     "--signer", "decider", "--actor-type", "human", "--repo", str(repo),
                                     "--upstream", f"acme/fx-meta#4@{facts}")
        out = run(pr)
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("decider is among pull request #8's authors", out.stdout)
        pr["commits"][1] = merge | {"committer": {"login": "web-flow"}, "github_signed": True}
        out = run(pr)
        self.assertEqual(out.returncode, 0, out.stdout)

    def test_the_forge_read_adds_parents_and_committer(self) -> None:
        git(self.repo, "init", "-q")
        git(self.repo, "remote", "add", "origin", "https://github.com/example-org/shop-api.git")
        view = json.loads(json.dumps(self.happy))
        view.pop("labelEvents")
        view["commits"].insert(1, {"oid": MERGE, "committedDate": "2026-12-07T09:15:00Z", "authors": [{"login": "qa-b"}]})
        gql = {"data": {"repository": {"pullRequest": {
            "headRefOid": view["headRefOid"], "isDraft": False, "author": {"login": "dev-c"},
            "commits": {"nodes": [{"commit": {"oid": c["oid"], "parents": {"totalCount": 2 if c["oid"] == MERGE else 1},
                                              "authors": {"nodes": [{"user": {"login": c["authors"][0]["login"]}}]},
                                              "signature": {"isValid": True, "wasSignedByGitHub": c["oid"] == MERGE},
                                              "committer": {"user": {"login": "web-flow" if c["oid"] == MERGE
                                                                     else c["authors"][0]["login"]}}}}
                                  for c in view["commits"]]}}}}}
        (self.tmp / "view.json").write_text(json.dumps(view))
        (self.tmp / "gql.json").write_text(json.dumps(gql))
        env = fake_gh(self.tmp, f"""
if args[:2] == ["pr", "view"]: print(open({str(self.tmp / 'view.json')!r}).read())
elif args[:2] == ["repo", "view"]: print("example-org/shop-api")
elif args[:2] == ["api", "graphql"]: print(open({str(self.tmp / 'gql.json')!r}).read())
elif args[0] == "api": print(json.dumps({{"event": "labeled", "label": {{"name": "task/verified"}},
                                         "actor": {{"login": "qa-b"}}, "created_at": "2026-12-07T10:00:00Z"}}))
else: sys.exit(1)""")
        from unittest import mock
        with mock.patch.dict(os.environ, env):
            facts, why = task_gate.fetch(self.repo, "31")
        self.assertEqual(why, "")
        m = next(c for c in facts["commits"] if c["oid"] == MERGE)
        self.assertEqual((m["parents"], m["committer"]["login"]), (2, "web-flow"))
        self.assertNotIn("qa-b", authors(facts))  # the "Update branch" merge: qa-b may verify


class AttestTest(unittest.TestCase):
    def test_folder_digest_matches_the_contract_example(self):
        import yaml
        ex = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text())["records"]["attestation"]["digest"]["example"]
        self.assertEqual(git_repo.path_digest(ROOT, None, ex["directory"], "sha256"), ex["digest"])
        for path, want in ex["files"].items():
            self.assertEqual(git_repo.path_digest(ROOT, None, path, "sha256"), want)

    def test_prints_head_and_facts_head(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            repo = tmp / "fx-api"
            shutil.copytree(FX / "spec-lane" / "base" / "fx-api", repo)
            (repo / ".github" / "prayog").mkdir(parents=True)
            (repo / ".github" / "prayog" / "policy.json").write_text(  # prayog attest reads the spec signers here
                '{"org": "fx-org", "gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider", "builder", "merger"], '
                '"attesters": []}}}')
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()
            g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
            g("remote", "add", "origin", "https://github.com/acme/fx-api.git")
            g("add", "-A"); g("commit", "-qm", "facts")
            facts = g("rev-parse", "HEAD")
            for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # prayog attest signs after the drop
                g("rm", "-rq", d)
            g("commit", "-q", "-m", "drop")
            head = g("rev-parse", "HEAD")
            pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"},
                  "commits": [{"authors": [{"login": "builder"}, {"login": ""}]}]}
            run = lambda *extra, pr=pr, rc=0, signer="decider": fake_gh_run(  # noqa: E731
                tmp, pr, rc, "spec", "INIT-FX-030", "--pr", "8", "--facts-ref", facts, "--signer", signer,
                "--actor-type", "human", "--repo", str(repo), *extra)
            self.assertIn("--upstream", run().stdout)  # a spec attestation names its PRD
            up = f"acme/fx-meta#4@{facts}"
            (repo / "README.md").write_text("edited\n")  # a tracked file changed (or added)
            g("add", "README.md")
            self.assertIn("uncommitted changes (README.md)", run("--upstream", up).stdout)
            g("rm", "-q", "--cached", "README.md"); (repo / "README.md").unlink()
            # untracked build output (no .gitignore entry) does not count; inside a signed path it does
            (repo / "node_modules" / "x").mkdir(parents=True); (repo / "node_modules" / "x" / "i.js").write_text("x")
            (repo / ".next").mkdir(); (repo / ".next" / "build.json").write_text("{}")
            self.assertNotIn("uncommitted", run("--upstream", up).stdout)
            stray = repo / "docs" / "grounding" / "INIT-FX-030" / "report.md"  # a paper the spec gate drops, back untracked
            stray.parent.mkdir(parents=True, exist_ok=True)
            stray.write_text("x")
            self.assertIn("uncommitted changes (docs/grounding/INIT-FX-030/report.md)", run("--upstream", up).stdout)
            stray.unlink()
            # the pull request cannot be read -> fail closed
            out = run("--upstream", up, rc=1)
            self.assertEqual(out.returncode, 1)
            self.assertIn("cannot read pull request #8's head", out.stdout)
            # a draft, and a signer among the authors
            self.assertIn("draft", run("--upstream", up, pr=pr | {"isDraft": True}).stdout)
            out = run("--upstream", up, signer="Builder")
            self.assertEqual(out.returncode, 1)
            self.assertIn("among pull request #8's authors", out.stdout)
            # a committer is an author; a Co-Authored-By co-author is not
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
            self.assertIn("repo: acme/fx-api", out.stdout)
            self.assertIn("docs/spec/INIT-FX-030/spec.md:", out.stdout)
            self.assertIn("docs/specification/adr/adr-0001-typed-error-body.md", out.stdout)
            self.assertIn("role: design-decider", out.stdout)
            self.assertIn("skill-version: 3.0.0-rc", out.stdout)
            self.assertIn("lane: forge", out.stdout)
            self.assertIn("actor: decider", out.stdout)
            self.assertIn("model: n/a", out.stdout)
            # no prd gate on the bug path: the upstream is the triaged intake issue (spec upstream_else)
            self.assertIn("--upstream owner/name#ISSUE", run("--kind", "bug").stdout)
            out = run("--kind", "bug", "--upstream", "acme/fx-api#31")
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertIn("issue: 31", out.stdout)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
