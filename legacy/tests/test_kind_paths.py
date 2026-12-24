"""Every delivery kind starts at /triage-item and walks the initiative's graph — outline/PRD → solution → spec →
build → closure — grounding its spec on the signed solution; rollout and harness keep their own paths. Lane jump (a
kind naming lanes it skips) is provisioned, not built. Item ids are unchanged. And a held item stops plan and check."""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
import prove_contract  # noqa: E402
from prayog import manifest as pm  # noqa: E402
from prayog.rules.gates import integrate as integrate_gate  # noqa: E402
from prayog.rules.gates import spec as spec_gate  # noqa: E402
from support import codes, fake_gh, git, rekind  # noqa: E402
from test_integrate_lane import ID, Fixture  # noqa: E402

FX = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
LANE = ROOT / "tests" / "fixtures" / "build-lane"
SHOP = "INIT-SHOP-012"
OWN_PATH = ("rollout", "harness")
DELIVERY = [k for k in pm.contract()["kind_graphs"] if k not in OWN_PATH]
# a delivery kind's item, by its id format (item_id.formats; BUG-{repo}-{issue}, ENH-{prog}-{nnn}, …)
ITEMS = {"initiative": "INIT-FX-030", "enhancement": "ENH-FX-004", "bug": "BUG-FX-31", "chore": "CHR-FX-7",
         "incident-fix": "INC-FX-77", "data-migration": "DATA-MIGRATION-FX-031", "deprecation": "DEPRECATION-FX-002"}


def sources() -> tuple[dict, dict]:
    return (yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8")),
            yaml.safe_load((ROOT / "workflow.yaml").read_text(encoding="utf-8")))


def prover(contract: dict, workflow: dict) -> list[str]:
    errors: list[str] = []
    workflow = {**workflow, "nodes": contract["steps"]}   # as the prover's main joins the flow and the step rules
    prove_contract.prove_workflow(workflow, contract, errors)
    prove_contract.prove_gates(contract, workflow, set(contract["roles"]["deciders"]), set(contract["repo_roles"]),
                               set(contract["branches"]["roles"]), errors)
    return errors


class OnePathTest(unittest.TestCase):
    def test_a_bug_reaches_the_solution_and_spec_lanes_and_is_done_at_closure(self) -> None:
        path = pm.kind_path("bug")
        for step in ("triage-item", "write-outline", "write-prd", "prd", "map-impact", "write-solution", "solution",
                     "ground-solution", "write-spec", "spec", "build-task", "integrate", "closure"):
            self.assertIn(step, path)
        self.assertEqual(pm.contract()["kind_flows"]["bug"]["done_at"], "closure")
        for kind in DELIVERY:
            with self.subTest(kind=kind):
                self.assertEqual(pm.kind_path(kind), pm.kind_path("initiative"))
                self.assertEqual(pm.contract()["kind_flows"][kind]["done_at"], "closure")
        # one definition: the workflow shares the initiative's graph by an anchor, never a copy
        raw = (ROOT / "workflow.yaml").read_text(encoding="utf-8")
        self.assertEqual(raw.count("graph: &delivery"), 1)
        self.assertEqual(raw.count("graph: *delivery"), len(DELIVERY) - 1)
        c, w = sources()
        self.assertEqual(prover(c, w), [])
        short = copy.deepcopy(w)  # the old bug path: triage → ground-solution → spec → build → integrate
        short["kinds"]["bug"]["graph"] = [b for b in w["kinds"]["bug"]["graph"] if b.get("skill") != "write-outline"]
        self.assertIn("kinds.bug walks the initiative's graph (workflow.yaml `graph: *delivery`)", prover(c, short))
        early = copy.deepcopy(c)
        early["kind_flows"]["bug"]["done_at"] = "integrate"
        self.assertIn("kind_flows.bug: done_at 'integrate'; a delivery kind is done at closure", prover(early, w))

    def test_rollout_and_harness_never_reach_the_pm_lane(self) -> None:
        pm_lane = set(pm.contract()["lanes"]["pm"]["skills"])
        for kind in OWN_PATH:
            with self.subTest(kind=kind):
                self.assertFalse(pm_lane & set(pm.kind_path(kind)), pm.kind_path(kind))
                self.assertEqual(pm.contract()["kind_flows"][kind]["done_at"], kind)
        c, w = sources()
        drift = copy.deepcopy(w)
        drift["kinds"]["rollout"]["graph"][0]["next"] = "write-prd"
        drift["kinds"]["rollout"]["graph"].insert(1, {"block": "step", "skill": "write-prd", "role": "product-manager",
                                                       "next": "rollout"})
        self.assertIn("kinds.rollout keeps its own path and never reaches the PM lane (write-prd)", prover(c, drift))

    def test_lane_jump_is_declared_provisioned_and_read_by_nothing(self) -> None:
        c, w = sources()
        self.assertEqual(c["lane_jump"]["status"], "provisioned")
        self.assertNotIn("lane_jump", pm.contract())  # not in the lock: nothing reads it
        built = copy.deepcopy(c)
        built["lane_jump"] = {"status": "active", "bug": ["pm"]}
        self.assertIn("lane_jump is declared provisioned (a kind may later name the lanes it skips; nothing reads it)",
                      prover(built, w))


class SpecGroundsOnTheSolutionTest(unittest.TestCase):
    def make(self, kind: str) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        for d in ("fx-api", "fx-meta", "fx-design"):
            shutil.copytree(FX / d, tmp / d)
        return rekind(tmp, ITEMS[kind], kind) if ITEMS[kind] != "INIT-FX-030" else tmp / "fx-api"

    def test_a_spec_gate_with_no_solution_upstream_is_refused_for_every_delivery_kind(self) -> None:
        self.assertEqual(set(ITEMS), set(DELIVERY))
        for kind in DELIVERY:
            with self.subTest(kind=kind):
                repo, iid = self.make(kind), ITEMS[kind]
                if kind != "data-migration":   # a data-migration's spec also writes its migration plan
                    self.assertEqual(spec_gate.gate(iid, kind, repo, "spec"), [])
                (repo / "docs" / "grounding" / iid / "solution.md").unlink()
                self.assertIn("ungrounded-solution", codes(spec_gate.gate(iid, kind, repo, "spec")))
        self.assertNotIn("upstream_else", pm.contract()["gates"]["spec"])
        self.assertNotIn("grounding-intake", pm.contract()["artifacts"])

    def test_an_initiative_still_checks_its_solution_source(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(FX / "fx-api", tmp / "fx-api")  # no solution-design clone beside it
        self.assertIn("ungrounded-solution", codes(spec_gate.gate("INIT-FX-030", "initiative", tmp / "fx-api", "spec")))

    def test_a_data_migration_writes_its_migration_plan(self) -> None:
        """#19: the migration-plan artifact is the contract's (artifacts.migration-plan.kinds): a data-migration's
        spec writes it with its steps, how each is undone, and how the result is checked; a bug writes none."""
        from prayog.rules.papers import spec as spec_lint
        iid = ITEMS["data-migration"]
        repo = self.make("data-migration")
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
        self.assertEqual(spec_gate.gate(iid, "data-migration", repo, "spec"), [])
        self.assertEqual(spec_lint.migration_plan_problems(repo, "BUG-FX-31", "bug"), [])


class WorkManifestTest(unittest.TestCase):
    def test_every_building_kind_needs_its_work_manifest(self) -> None:
        fx = Fixture("feature")
        self.addCleanup(fx.close)
        (fx.path(ID, "manifest.yaml")).unlink()
        for kind in ("initiative", "chore"):
            with self.subTest(kind=kind):
                found = integrate_gate.gate(ID, kind, fx.repo, "integrate")
                self.assertIn(f"missing-artifact: no work-manifest docs/spec/{ID}/manifest.yaml", found)


class ItemIdTest(unittest.TestCase):
    """The item ids are unchanged: a kind's format names it before anything is stamped."""

    def test_a_kind_comes_from_its_id_format_before_any_stamp(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "shop-api"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "develop")
        pol = repo / ".github" / "prayog" / "policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps({"item_ids": pm.id_formats({}), "programme_code": "SHOP",
                                   "repo_codes": {"shop-api": "API"}}), encoding="utf-8")
        for iid, kind in (("CHR-API-7", "chore"), ("BUG-API-31", "bug"), ("INC-API-77", "incident-fix"),
                          ("ENH-SHOP-004", "enhancement"), ("INIT-SHOP-012", "initiative")):
            with self.subTest(iid=iid):
                self.assertEqual(pm.resolve_kind(repo, iid), (kind, []))
        self.assertIsNone(pm.kind_from_id(repo, "NOPE-1"))
        self.assertEqual({k: pm.contract()["item_id"]["formats"][k] for k in ("bug", "chore", "incident-fix")},
                         {"bug": "BUG-{repo}-{issue}", "chore": "CHR-{repo}-{issue}",
                          "incident-fix": "INC-{repo}-{issue}"})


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
