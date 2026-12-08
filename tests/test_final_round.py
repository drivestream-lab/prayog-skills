"""#177: the re-run walk's findings (PK-N1 merge-commit authors; PK-N2, PK-N4, PK-N5, PK-N6, PK7, PK12, PK13, PK14,
PK15)."""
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
sys.path.insert(0, str(Path(__file__).resolve().parent))

import attest  # noqa: E402
import board_plan  # noqa: E402
import check  # noqa: E402
import fold_acceptance  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import task_gate  # noqa: E402
import task_lint  # noqa: E402
import test_failure_cases as tfc  # noqa: E402
from test_failure_cases import CHR, chore_record, codes, git  # noqa: E402
from test_forge_gate_fixes import fake_gh_run  # noqa: E402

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
    gh.write_text(f"#!{sys.executable}\nimport json, sys\nargs = sys.argv[1:]\n{script}\n", encoding="utf-8")
    gh.chmod(0o755)
    return {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}


# --- PK-N1: a merge commit's author is an author, except a web-flow "Update branch" merge ---------------------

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
        self.assertEqual(attest.authors(pr), {"dev-c", "qa-b"})
        pr["commits"] = [merge_commit("web-flow", author="qa-b")]
        self.assertEqual(attest.authors(pr), {"dev-c"})
        # web-flow on an ordinary commit (a web edit) exempts nothing; a commit read without parents never is
        pr["commits"] = [{"parents": 1, "authors": [{"login": "qa-b"}], "committer": {"login": "web-flow"}},
                         {"authors": [{"login": "rev-d"}], "committer": {"login": "web-flow"}}]
        self.assertEqual(attest.authors(pr), {"dev-c", "qa-b", "rev-d", "web-flow"})
        # a Co-Authored-By co-author still never counts, merge or not
        pr["commits"] = [merge_commit("qa-b") | {"authors": [{"login": "qa-b"}, {"login": "rev-d"}]}]
        self.assertNotIn("rev-d", attest.authors(pr))

    def test_a_conflict_resolution_in_a_merge_makes_the_verifier_an_author(self) -> None:
        self.assertEqual(self.gate(self.happy), [])
        facts = json.loads(json.dumps(self.happy))
        facts["commits"].insert(1, merge_commit("qa-b"))  # qa-b, the verifier, resolved a conflict by hand
        found = self.gate(facts)
        self.assertIn("not-independent", codes(found), found)
        self.assertTrue(any("qa-b added task/verified but is an author" in f for f in found), found)
        # the same merge made with GitHub's "Update branch" button (committer web-flow) makes no author
        facts["commits"][1] = merge_commit("web-flow")
        self.assertEqual(self.gate(facts), [])

    def test_attest_refuses_a_signer_who_made_a_merge_commit(self) -> None:
        repo = self.tmp / "fx-api"
        shutil.copytree(ROOT / "tests" / "fixtures" / "spec-lane" / "base" / "fx-api", repo)
        (repo / ".github" / "prayog").mkdir(parents=True)
        (repo / ".github" / "prayog" / "policy.json").write_text(  # attest.py reads the spec signers here
            '{"gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider"], "attesters": []}}}')
        git(repo, "init", "-q")
        git(repo, "remote", "add", "origin", "https://github.com/acme/fx-api.git")
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "facts")
        facts = git(repo, "rev-parse", "HEAD")
        for d in pm.gate_drops("spec", "INIT-FX-030", "initiative", repo)[0]:  # attest.py signs after the drop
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
        self.assertNotIn("qa-b", attest.authors(facts))  # the "Update branch" merge: qa-b may verify


# --- PK-N2 / PK14 / PK13: a chore on the board, its read scope, its kind before any stamp ---------------------

class ChoreRoundTest(unittest.TestCase):
    setUp = tfc.ChoreTest.setUp

    def test_the_board_plans_a_chore_from_its_task_records(self) -> None:
        tasks = self.repo / "docs" / "spec" / CHR / "tasks"
        facts = {"reached": ["triage-item"], "repos": {}, "tickets": {
            f"{CHR}/shop-api/W1": {"reached": ["wave"]},
            f"{CHR}/shop-api/TSK-W1-01": {"reached": ["task-pr-action", "task"],
                                          "link": {"number": 5, "url": "https://example.test/pull/5", "state": "MERGED"}}}}
        out, errs = board_plan.plan(CHR, "chore", "acme/shop-api", facts, None, [(tasks, "acme/shop-api")])
        self.assertEqual(errs, [])
        keys = {t["key"]: t for t in out["tickets"]}
        self.assertEqual(set(keys), {CHR, f"{CHR}/shop-api/W1", f"{CHR}/shop-api/TSK-W1-01"})
        self.assertEqual(keys[f"{CHR}/shop-api/TSK-W1-01"]["title"], f"{CHR} shop-api TSK-W1-01: The run section in the README.")
        self.assertEqual(keys[f"{CHR}/shop-api/TSK-W1-01"]["state"], "done")
        # an initiative still needs its work-manifest; an empty records directory names the fix
        _, errs = board_plan.plan(CHR, "initiative", "acme/shop-api", facts, None, [(tasks, "acme/shop-api")])
        self.assertTrue(errs and "work-manifest" in errs[0], errs)
        empty = self.tmp / "empty"
        empty.mkdir()
        _, errs = board_plan.plan(CHR, "chore", "acme/shop-api", {}, None, [(empty, "acme/shop-api")])
        self.assertIn("holds no task record", errs[0])

    def test_a_chore_reads_its_own_files_root_manifests_and_ci(self) -> None:
        (self.repo / "package.json").write_text("{}\n", encoding="utf-8")
        rec = self.repo / "docs" / "spec" / CHR / "tasks" / "TSK-W1-01.md"
        sha = git(self.repo, "rev-parse", "HEAD~1")
        text = chore_record("TSK-W1-01", sha, ["README.md"])
        m = pm.manifest(text)[0]
        for reads, bad in ((["package.json", ".github/workflows/ci.yml", "README.md"], set()),
                           (["docs/spec/OTHER-1/spec.md"], {"borrowed-answer"})):
            m["read"] = reads
            rec.write_text(text.replace(text[text.index("```json"):], "```json\n" + json.dumps(m, indent=2) + "\n```\n"),
                           encoding="utf-8")
            found = [f for f in task_lint.lint(rec) if f.startswith("borrowed-answer")]
            self.assertEqual(codes(found), bad, found)

    def test_a_chore_kind_comes_from_its_id_format_before_any_stamp(self) -> None:
        git(self.repo, "switch", "-q", "develop")
        self.assertEqual(pm.item_kind(self.repo, CHR), (None, []))
        self.assertIn("unknown-kind", pm.resolve_kind(self.repo, CHR)[1][0])
        pol = self.repo / ".github" / "prayog" / "policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps({"item_ids": pm.id_formats({}), "programme_code": "SHOP",
                                   "repo_codes": {"shop-api": "API"}}), encoding="utf-8")
        self.assertEqual(pm.resolve_kind(self.repo, CHR), ("chore", []))
        self.assertIsNone(pm.kind_from_id(self.repo, "NOPE-1"))


# --- PK15: plan and check print only HELD while the item ticket carries hold ----------------------------------

class HoldTest(unittest.TestCase):
    def test_plan_and_check_stop_at_a_held_item(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "shop-api"
        shutil.copytree(LANE / "base" / "shop-api", repo)
        git(repo, "init", "-q")
        git(repo, "remote", "add", "origin", "https://github.com/example-org/shop-api.git")
        marker = pm.contract()["board"]["marker"]
        hits = [{"number": 7, "body": marker.format(key=f"{SHOP}/shop-api/W1"), "labels": [{"name": "hold"}],
                 "repository": {"nameWithOwner": "example-org/shop-api"}},
                {"number": 3, "body": "intake\n" + marker.format(key=SHOP), "labels": [{"name": "hold"}],
                 "repository": {"nameWithOwner": "example-org/shop-meta"}}]
        held = json.dumps(hits)
        env = os.environ | fake_gh(tmp, f"print({held!r} if args[:2] == ['search', 'issues'] else '[]')")
        run = lambda *a: subprocess.run([sys.executable, *a], capture_output=True, text=True, env=env, cwd=repo)  # noqa: E731
        for out in (run(str(ROOT / "scripts" / "task_lint.py"), "plan", ".", SHOP, "TSK-W1-01"),
                    run(str(ROOT / "scripts" / "check.py"), "build-task", SHOP)):
            self.assertEqual(out.returncode, 3, out.stdout + out.stderr)
            self.assertTrue(out.stdout.startswith("HELD  example-org/shop-meta#3 carries hold"), out.stdout)
            self.assertNotIn("PASS", out.stdout)
        out = run(str(ROOT / "scripts" / "check.py"), "build-task", SHOP, "--json")
        self.assertEqual((out.returncode, json.loads(out.stdout)["verdict"]), (pm.HELD_EXIT, "HELD"))
        self.assertEqual(pm.HELD_EXIT, 3)
        # only a wave ticket carries hold: the item is not held
        from unittest import mock
        with mock.patch.dict(os.environ, fake_gh(tmp, f"print({json.dumps(hits[:1])!r})")):
            self.assertIsNone(pm.item_hold(repo, SHOP))


# --- PK7: item_ids check binds {repo} and {issue} to the intake -------------------------------------------------

class ItemIdBindingTest(unittest.TestCase):
    IDS = {"item_ids": pm.id_formats({}), "programme_code": "SHOP",
           "repo_codes": {"shop-meta": "META", "shop-api": "API", "shop-web": "WEB"}}

    def test_another_repo_or_issue_is_refused(self) -> None:
        self.assertEqual(pm.item_id_problems("BUG-API-48", "bug", self.IDS, "shop-api", 48), [])
        wrong_repo = pm.item_id_problems("BUG-WEB-48", "bug", self.IDS, "shop-api", 48)
        self.assertIn("not this intake's {repo} API (shop-api) and {issue} 48 (e.g. BUG-API-48)", wrong_repo[0])
        self.assertTrue(pm.item_id_problems("BUG-API-31", "bug", self.IDS, "shop-api", 48))
        self.assertEqual(pm.item_id_problems("BUG-WEB-48", "bug", self.IDS), [])  # unbound: the shape only
        self.assertIn("(e.g. BUG-API-48)", pm.item_id_problems("bug-48", "bug", self.IDS, "shop-api", 48)[0])

    def test_the_cli_takes_the_repo_from_the_origin(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        pol = tmp / ".github" / "prayog" / "policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps(self.IDS), encoding="utf-8")
        git(tmp, "init", "-q")
        git(tmp, "remote", "add", "origin", "git@github.com:example-org/shop-api.git")
        cli = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts" / "item_ids.py"), *a, "--policy", str(tmp)],  # noqa: E731
                                        capture_output=True, text=True)
        self.assertEqual(cli("check", "BUG-API-48", "--kind", "bug", "--issue", "48").returncode, 0)
        out = cli("check", "BUG-WEB-48", "--kind", "bug", "--issue", "48")
        self.assertEqual(out.returncode, 1)
        self.assertIn("e.g. BUG-API-48", out.stdout)

    def test_an_abandoned_pull_request_head_counts(self) -> None:
        import item_ids
        self.assertIn("pr-heads", pm.contract()["item_id"]["nnn_sources"])
        seen = "enhancement/ENH-SHOP-002-TSK-W1-01\n"  # a closed, unmerged pull request's head (branch deleted)
        self.assertEqual(pm.render_item_id("enhancement", self.IDS,
                                           existing=item_ids.existing_ids("enhancement", self.IDS, [], seen)),
                         "ENH-SHOP-003")


# --- PK12: the fold names case-id files with the item; a different shared file refuses -------------------------

class FoldTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "shop-api"
        area = self.repo / "tests" / "acceptance" / "search"
        acc = self.repo / "tests" / "acceptance" / SHOP
        area.mkdir(parents=True)
        acc.mkdir(parents=True)
        (area / "test_bug_api_31_tcs_01_menu.py").write_text("def test_tcs_01(): pass\n", encoding="utf-8")
        (area / "conftest.py").write_text("SHARED = 1\n", encoding="utf-8")
        (acc / "test_tcs_01_suggest.py").write_text("def test_tcs_01(): pass\n", encoding="utf-8")
        (acc / "conftest.py").write_text("SHARED = 1\n", encoding="utf-8")
        (acc / "helpers.py").write_text("X = 1\n", encoding="utf-8")
        git(self.repo, "init", "-q"); git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "tests")

    def test_a_case_file_takes_the_item_id(self) -> None:
        moved, left = fold_acceptance.fold_item(self.repo, SHOP, "search")
        self.assertEqual((sorted(moved), left), (["helpers.py", "test_init_shop_012_tcs_01_suggest.py"], []))
        names = sorted(p.name for p in (self.repo / "tests" / "acceptance" / "search").iterdir())
        self.assertEqual(names, ["conftest.py", "helpers.py", "test_bug_api_31_tcs_01_menu.py",
                                 "test_init_shop_012_tcs_01_suggest.py"])

    def test_a_different_shared_file_refuses_the_fold(self) -> None:
        (self.repo / "tests" / "acceptance" / SHOP / "conftest.py").write_text("SHARED = 2\n", encoding="utf-8")
        git(self.repo, "commit", "-qam", "other conftest")
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "fold_acceptance.py"), SHOP, "--repo",
                              str(self.repo), "--area", "search"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("fold-conflict: tests/acceptance/search/ already has tests/acceptance/search/conftest.py", out.stdout)
        self.assertTrue((self.repo / "tests" / "acceptance" / SHOP / "test_tcs_01_suggest.py").is_file())  # nothing moved


# --- PK-N5 / PK-N4: the texts that say when and what -----------------------------------------------------------

class TextTest(unittest.TestCase):
    def test_sign_gate_says_when_to_run_the_spec_receipt(self) -> None:
        text = (ROOT / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("**before the drop commit**", text)
        import inspect
        import receipt
        self.assertIn("run this check on its pre-drop commit", inspect.getsource(receipt))

    def test_build_task_says_learn_the_harness_from_tests(self) -> None:
        text = (ROOT / "skills" / "build-task" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Learn the test harness (the app factory, clients, fixtures) from `tests/`", text)


if __name__ == "__main__":
    unittest.main()
