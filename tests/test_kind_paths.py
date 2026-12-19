"""Kinds that skip lanes: a bug or enhancement grounded on its intake issue, a chore with no work-manifest,
a shortcut, and a held item."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from prayog.commands import check
from prayog.rules.gates import integrate as integrate_gate
from prayog import manifest as pm
from support import codes, fake_gh, git  # noqa: E402
from test_integrate_lane import ID, Fixture  # noqa: E402
def run(command: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), command, *args], capture_output=True, text=True)
from prayog.rules.papers import ground as ground_lint
from prayog.rules.gates import spec as spec_gate
from intake_grounding import ground_on_intake  # noqa: E402
FX = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
CHR = "CHR-API-7"
STAMP = ("---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.8\nkind: chore\nrepo: acme/shop-api\n"
         "role: {role}\nlane: {lane}\nact: {act}\nactor: dev-c\nactor-type: human\nmodel: n/a\n---\n")
def chore_record(task: str, sha: str, files: list[str]) -> str:
    br = f"chore/{CHR}-{task}"
    m = {"task": task, "wave": 1, "flow": "shortcut", "branch": br, "base": "develop", "cases": [], "files": files,
         "commits": [sha], "deviations": [],
         "handoff": {"stage": "build-task", "outcome": "shortcut"}}
    return (STAMP.format(skill="build-task", role="software-engineer", lane="build", act="code")
            + f"\n# Task record — {CHR} {task}\n\n## built\nThe run section in the README.\n\n## cases\nNone "
              f"(a chore: the repo's own tests).\n\n## deviations\nNone.\n\n## manifest\n```json\n"
            + json.dumps(m, indent=2) + "\n```\n")
def chore_closeout() -> str:
    m = {"repo": "shop-api", "wave": 1, "reqs": [],
         "tasks": [{"task": "TSK-W1-01", "pull-request": None, "merged": False,
                    "coded": {"actor": "dev-c", "actor-type": "human"}}],
         "risks": ["none: documentation only"], "learnings": [],
         "handoff": {"stage": "close-wave", "outcome": "shortcut",
                     "forge": {"title": f"chore: {CHR}", "body-from": f"docs/spec/{CHR}/closeout/W1.md",
                               "head_ref": f"chore/{CHR}-TSK-W1-01", "base_ref": "develop",
                               "includable": [f"docs/spec/{CHR}/closeout/W1.md"]}}}
    return (STAMP.format(skill="close-wave", role="tech-lead", lane="integrate", act="close")
            + f"\n# Closeout — {CHR} wave 1 (shortcut)\n\n## requirements-met\nNo requirement (a chore): TSK-W1-01."
              f"\n\n## leftover-risk\n- none: documentation only\n\n## manifest\n```json\n"
            + json.dumps(m, indent=2) + "\n```\n")
import os
from prayog.commands import board_plan
from prayog.rules.papers import task as task_lint
LANE = ROOT / "tests" / "fixtures" / "build-lane"
SHOP = "INIT-SHOP-012"


class ChoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        origin = self.tmp / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(origin)], check=True)
        self.repo = self.tmp / "shop-api"
        subprocess.run(["git", "clone", "-q", str(origin), str(self.repo)], check=True, capture_output=True)
        git(self.repo, "config", "remote.origin.pushurl", str(origin))  # papers name the GitHub repo they are in
        git(self.repo, "config", "remote.origin.url", "https://github.com/acme/shop-api.git")
        git(self.repo, "switch", "-q", "-c", "develop")
        (self.repo / "README.md").write_text("# shop-api\n", encoding="utf-8")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "base"); git(self.repo, "push", "-q", "-u", "origin", "develop")
        # TSK-W1-01 takes the single-task shortcut: code, record and the shortcut closeout on its branch
        self.t1 = f"chore/{CHR}-TSK-W1-01"
        git(self.repo, "switch", "-q", "-c", self.t1)
        (self.repo / "README.md").write_text("# shop-api\n\n## Run\n`make run`\n", encoding="utf-8")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "run section")
        sha = git(self.repo, "rev-parse", "HEAD")
        d = self.repo / "docs" / "spec" / CHR
        (d / "tasks").mkdir(parents=True); (d / "closeout").mkdir()
        (d / "tasks" / "TSK-W1-01.md").write_text(chore_record("TSK-W1-01", sha, ["README.md"]), encoding="utf-8")
        (d / "closeout" / "W1.md").write_text(chore_closeout(), encoding="utf-8")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "record and closeout")
        git(self.repo, "push", "-q", "-u", "origin", self.t1)

    def test_a_chore_passes_close_wave_without_a_manifest(self) -> None:
        self.assertFalse((self.repo / "docs" / "spec" / CHR / "manifest.yaml").exists())
        r = check.check("close-wave", CHR, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        b = check.check("build-task", CHR, self.repo)
        self.assertEqual(b["verdict"], "PASS", b["findings"])

    def test_a_grown_shortcut_resumes_by_following_its_stop(self) -> None:
        from prayog.rules.papers import task as task_lint
        _, refuse = task_lint.plan(self.repo, CHR, "TSK-W1-02", None)
        self.assertEqual(codes(refuse), {"grown-shortcut"}, refuse)
        stop = refuse[0]
        for cmd in (f"git switch -c feature/{CHR} origin/develop && git push -u origin feature/{CHR}",
                    f"prayog lint task to-feature . {CHR}", f"gh pr edit <TSK-W1-01 pull request> --base feature/{CHR}",
                    f"git switch -c chore/{CHR}-TSK-W1-02 origin/feature/{CHR}", f"/build-task {CHR} TSK-W1-02"):
            self.assertIn(cmd, stop)
        # follow it: (1) cut feature/{id}; (2) rewrite the first record on its branch, commit, push
        git(self.repo, "switch", "-q", "-c", f"feature/{CHR}", "origin/develop")
        git(self.repo, "push", "-q", "-u", "origin", f"feature/{CHR}")
        git(self.repo, "switch", "-q", self.t1)
        out = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "lint", "task", "to-feature", ".", CHR],
                             cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertFalse((self.repo / "docs" / "spec" / CHR / "closeout" / "W1.md").exists())
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "move to the feature flow"); git(self.repo, "push", "-q")
        # (3) the retarget is a forge act; the record now targets feature/{id}, and build-task passes on it
        r = check.check("build-task", CHR, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        m = pm.manifest((self.repo / "docs" / "spec" / CHR / "tasks" / "TSK-W1-01.md").read_text(encoding="utf-8"))[0]
        self.assertEqual((m["flow"], m["base"], m["handoff"]["outcome"], m["handoff"]["forge"]["base_ref"]),
                         ("feature", f"feature/{CHR}", "pass", f"feature/{CHR}"))
        self.assertNotIn("next", m["handoff"])  # where pass leads is the contract's, derived
        # (4) TSK-W1-02 from feature/{id}: the plan is the feature flow, no refusal
        git(self.repo, "switch", "-q", "-c", f"chore/{CHR}-TSK-W1-02", f"origin/feature/{CHR}")
        lines, refuse = task_lint.plan(self.repo, CHR, "TSK-W1-02", None)
        self.assertEqual(refuse, [])
        self.assertIn(f"base:    feature/{CHR}", lines)


class ChoreIntegrateTest(unittest.TestCase):
    """A chore on its shortcut branch, through the integrate gate."""

    setUp = ChoreTest.setUp

    def test_a_chore_integrate_never_asks_for_a_work_manifest(self) -> None:
        r = check.check("integrate", CHR, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        pre = git(self.repo, "rev-parse", "HEAD")
        for d in r["drop"]:
            git(self.repo, "rm", "-rq", d)
        git(self.repo, "commit", "-qm", "drop")
        found = integrate_gate.gate(CHR, "chore", self.repo, "integrate")
        self.assertFalse(any("no work-manifest docs" in f for f in found), found)
        self.assertIn(f"missing-artifact: no task record under docs/spec/{CHR}/tasks/ (a chore path writes no "
                      f"work-manifest: its waves are its task records)", found)
        r = check.check("integrate", CHR, self.repo)
        self.assertFalse(any("no work-manifest docs" in f["message"] for f in r["findings"]), r["findings"])
        drop = git(self.repo, "rev-parse", "--short=12", "HEAD")
        self.assertIn(f"--ref {drop}^", r["next"][0])  # check where the papers were: the commit before the drop
        out = run("check", "integrate", CHR, "--repo", str(self.repo), "--ref", pre)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn(f"PASS  integrate {CHR}", out.stdout)

    def test_an_initiative_still_needs_its_work_manifest(self) -> None:
        fx = Fixture("feature")
        self.addCleanup(fx.close)
        (fx.path(ID, "manifest.yaml")).unlink()
        found = integrate_gate.gate(ID, "initiative", fx.repo, "integrate")
        self.assertIn(f"missing-artifact: no work-manifest docs/spec/{ID}/manifest.yaml", found)


class IntakeGroundingTest(unittest.TestCase):
    """bug and enhancement through the spec gate, grounded on the intake issue."""

    def make(self, iid: str, kind: str) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        for d in ("fx-api", "fx-meta"):
            shutil.copytree(FX / d, tmp / d)
        return ground_on_intake(tmp, iid, kind)

    def test_the_grounding_source_is_derived_from_the_kind_path(self) -> None:
        for kind in pm.contract()["kind_graphs"]:
            want = "prd" if "prd" in pm.kind_path(kind) else ("intake" if "spec" in pm.kind_path(kind) else None)
            self.assertEqual(pm.grounding_source(kind), want, kind)

    def test_a_data_migration_writes_its_migration_plan(self) -> None:
        """#19: the migration-plan artifact is the contract's (artifacts.migration-plan.kinds): a data-migration's
        spec writes it with its steps, how each is undone, and how the result is checked; a bug writes none."""
        from prayog.rules.papers import spec as spec_lint
        iid = "DMG-FX-31"
        repo = self.make(iid, "data-migration")
        spec = repo / "docs" / "spec" / iid / "spec.md"
        self.assertIn(f"missing-migration-plan: a data-migration writes docs/migration/{iid}.md "
                      "(## steps, ## undo, ## check)", spec_lint.lint(spec))
        plan = repo / "docs" / "migration" / f"{iid}.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("# Migration\n\n## steps\nBackfill the name column in batches.\n\n## undo\n\n"
                        "## check\nRow counts match before and after.\n")
        self.assertEqual([e for e in spec_lint.lint(spec) if e.startswith("missing-migration-plan")],
                         [f"missing-migration-plan: docs/migration/{iid}.md § undo is not stated"])
        plan.write_text(plan.read_text().replace("## undo\n", "## undo\nCannot be undone; the old column stays.\n"))
        self.assertEqual(spec_lint.lint(spec), [])
        self.assertEqual(spec_lint.migration_plan_problems(repo, "BUG-FX-31", "bug"), [])

    def test_bug_and_enhancement_pass_the_spec_gate(self) -> None:
        for iid, kind in (("BUG-FX-31", "bug"), ("ENH-FX-004", "enhancement")):
            with self.subTest(kind=kind):
                repo = self.make(iid, kind)
                r = check.check("spec", iid, repo)
                self.assertEqual(r["verdict"], "PASS", r["findings"])
                self.assertIn(f"docs/grounding/{iid}/", r["drop"])
                self.assertIn("papers.ground", [c["check"] for c in check.walk_checks("spec", iid, kind, repo)])
                self.assertEqual(spec_gate.gate(iid, kind, repo, "spec"), [])
                # the sign names the triaged intake issue as the attestation's upstream
                flags = check._attest_flags("spec", iid, kind, repo, None)
                self.assertIn("--upstream drivestream-lab/fx-api#31", flags)

    def test_an_initiative_still_checks_its_prd_source(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(FX / "fx-api", tmp / "fx-api")  # no meta clone beside it
        self.assertIn("prd-source-unchecked", codes(spec_gate.gate("INIT-FX-030", "initiative", tmp / "fx-api", "spec")))

    def test_a_bug_needs_its_intake_snapshot(self) -> None:
        repo = self.make("BUG-FX-31", "bug")
        report = repo / "docs" / "grounding" / "BUG-FX-31" / "report.md"
        snap = report.parent / "intake.md"
        text = snap.read_text(encoding="utf-8")
        cases = {
            "unquoted-req": text.replace("a waiting state shows, and it turns into a failure after 10 s\"",
                                         "the page reloads itself\""),
            "unmarked-intake": text.replace("<!-- prayog-board: BUG-FX-31 -->", ""),
            "untriaged-intake": text.replace("| kind | bug |", "| kind | chore |"),
        }
        for code, body in cases.items():
            with self.subTest(code=code):
                snap.write_text(body, encoding="utf-8")
                self.assertIn(code, codes(ground_lint.lint(report)))
        snap.unlink()
        found = ground_lint.lint(report)
        self.assertIn("ungrounded-intake", codes(found))
        r = check.check("write-spec", "BUG-FX-31", repo)
        self.assertIn("ungrounded-prd", codes(f["message"] for f in r["findings"]))  # write-spec's grounding gate


class ChoreRoundTest(unittest.TestCase):
    setUp = ChoreTest.setUp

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
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), *a], capture_output=True, text=True,
                                         env=env, cwd=repo)  # noqa: E731
        for out in (run("lint", "task", "plan", ".", SHOP, "TSK-W1-01"),
                    run("check", "build-task", SHOP)):
            self.assertEqual(out.returncode, 3, out.stdout + out.stderr)
            self.assertTrue(out.stdout.startswith("HELD  example-org/shop-meta#3 carries hold"), out.stdout)
            self.assertNotIn("PASS", out.stdout)
        out = run("check", "build-task", SHOP, "--json")
        self.assertEqual((out.returncode, json.loads(out.stdout)["verdict"]), (pm.HELD_EXIT, "HELD"))
        self.assertEqual(pm.HELD_EXIT, 3)
        # only a wave ticket carries hold: the item is not held
        from unittest import mock
        with mock.patch.dict(os.environ, fake_gh(tmp, f"print({json.dumps(hits[:1])!r})")):
            self.assertEqual(pm.item_hold(repo, SHOP), (None, ""))
        # a governed session that reads no forge never searches: the hold is not checked here, never "not held"
        with mock.patch.dict(os.environ, {**fake_gh(tmp, f"print({held!r})"), "PRAYOG_GOVERNOR": "gov"}):
            where, unread = pm.item_hold(repo, SHOP)
            self.assertIsNone(where)
            self.assertIn("this session reads no forge (governed by gov", unread)
        out = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "check", "build-task", SHOP],
                             capture_output=True, text=True, cwd=repo, env=env | {"PRAYOG_GOVERNOR": "gov"})
        self.assertNotEqual(out.returncode, 3, out.stdout)
        self.assertIn(f"NOT CHECKED HERE  whether {SHOP} is held (hold)", out.stdout)
        # gh that cannot search (no auth, no network) is not checked here either
        with mock.patch.dict(os.environ, fake_gh(tmp, "sys.exit(1)")):
            self.assertIn("gh could not search the tickets", pm.item_hold(repo, SHOP)[1])

    def test_an_enterprise_origin_is_searched_on_its_own_host_under_the_programmes_org(self) -> None:
        """#23: the hold is read wherever the code host is — not only github.com — and under the programme's
        org (programme.json), not a name parsed from the origin; a local path origin has no tickets."""
        import os
        from unittest import mock
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "hub" / ".prayog").mkdir(parents=True)
        (tmp / "hub" / ".prayog" / "programme.json").write_text(json.dumps({"org": "platform", "repos": {}}))
        repo = tmp / "shop-api"
        repo.mkdir()
        git(repo, "init", "-q")
        git(repo, "remote", "add", "origin", "git@ghe.corp.example:someone/shop-api.git")
        hit = [{"number": 9, "body": pm.contract()["board"]["marker"].format(key=SHOP), "labels": [{"name": "hold"}],
                "repository": {"nameWithOwner": "platform/shop-meta"}}]
        seen = tmp / "seen.json"
        script = (f"import os\nopen({str(seen)!r}, 'w').write(json.dumps([os.environ.get('GH_HOST'), args]))\n"
                  f"print({json.dumps(hit)!r})")
        with mock.patch.dict(os.environ, fake_gh(tmp, script)):
            self.assertEqual(pm.item_hold(repo, SHOP), ("platform/shop-meta#9 carries hold", ""))
        host, args = json.loads(seen.read_text())
        self.assertEqual((host, args[args.index("--owner") + 1]), ("ghe.corp.example", "platform"))
        git(repo, "remote", "set-url", "origin", str(tmp / "local-origin"))
        self.assertEqual(pm.item_hold(repo, SHOP), (None, ""))


if __name__ == "__main__":
    unittest.main()
