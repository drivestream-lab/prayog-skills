"""prayog board-plan (schema v3) decides every ticket from the lock's board block, the artifacts and forge facts."""

from __future__ import annotations

import copy
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.commands import board_plan
from prayog import manifest as pm

FX = ROOT / "tests" / "fixtures" / "board"
PRD = FX / "shop-meta" / "docs" / "prd" / "INIT-SHOP-012.md"
API = FX / "shop-api" / "docs" / "spec" / "INIT-SHOP-012" / "manifest.yaml"
WEB = FX / "shop-web" / "docs" / "spec" / "INIT-SHOP-012" / "manifest.yaml"
BUG = FX / "shop-api" / "docs" / "spec" / "BUG-API-31" / "manifest.yaml"
SHOP = [(API, "org/shop-api"), (WEB, "org/shop-web")]
PROGRAMME = FX / "shop-meta" / ".prayog" / "programme.json"
DESIGN = FX / "shop-design" / "docs"
# the signed design papers every planned item carries (the solution lane is on every delivery kind's path)
PAPERS = {"programme": PROGRAMME, "impact": DESIGN / "impact" / "INIT-SHOP-012.md",
          "solution": DESIGN / "solution" / "INIT-SHOP-012.md", "build_plan": DESIGN / "plan" / "INIT-SHOP-012.md"}
BUG_PAPERS = {"programme": PROGRAMME, "impact": DESIGN / "impact" / "BUG-API-31.md",
              "solution": DESIGN / "solution" / "BUG-API-31.md"}
FIELDS = {"Lane": None, "Contract": None, "Order": None, "Appetite": None, "Estimate": None, "Actual": None,
          "Context": None}
STOP = {"item": "INIT-SHOP-012", "step": "task", "finding": "unverified-task: TSK-W2-01",
        "next": "verify TSK-W2-01", "mention": "@shop/qa", "actor": "shop-agent[bot]",
        "actor-type": "agent", "at": "2026-12-07T10:00:00Z", "status": "open"}
import subprocess  # noqa: E402
FIX = ROOT / "tests" / "fixtures"
def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), *args], capture_output=True, text=True,
                          cwd=cwd)


def facts(name: str) -> dict:
    return json.loads((FX / f"{name}.facts.json").read_text(encoding="utf-8"))


def shop(f: dict | None = None, **kw):
    return board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta",
                           f if f is not None else facts("INIT-SHOP-012"), PRD, SHOP, **(PAPERS | kw))


def bug(f: dict | None = None, **kw):
    return board_plan.plan("BUG-API-31", "bug", "org/shop-meta", f if f is not None else facts("BUG-API-31"),
                           None, [(BUG, "org/shop-api")], **(BUG_PAPERS | kw))


def by_key(out: dict) -> dict:
    return {t["key"]: t for t in out["tickets"]}


class FeatureItemAcrossTwoReposTest(unittest.TestCase):
    def setUp(self) -> None:
        self.out, errs = shop()
        self.assertEqual(errs, [])
        self.t = by_key(self.out)

    def test_versioned_shape_and_one_key_map_per_repo(self) -> None:
        self.assertEqual((self.out["schema_version"], self.out["flow"], self.out["held"]), (3, "feature", False))
        self.assertEqual(self.out["repos"], {
            "org/shop-meta": ["INIT-SHOP-012"],
            "org/shop-api": ["INIT-SHOP-012/shop-api", "INIT-SHOP-012/contract/CTR-01", "INIT-SHOP-012/shop-api/W1",
                             "INIT-SHOP-012/shop-api/TSK-W1-01", "INIT-SHOP-012/shop-api/TSK-W1-02",
                             "INIT-SHOP-012/shop-api/W2", "INIT-SHOP-012/shop-api/TSK-W2-01"],
            "org/shop-web": ["INIT-SHOP-012/shop-web", "INIT-SHOP-012/shop-web/W1",
                             "INIT-SHOP-012/shop-web/TSK-W1-01"]})
        self.assertEqual({tuple(sorted(t)) for t in self.out["tickets"]}, {tuple(sorted(
            ["key", "kind", "repo_role", "repo", "adopt", "title", "body", "labels", "parent", "state", "closed",
             "close_reason", "held", "link", "attributes", "progress", "fields", "blocked_by"]))})

    def test_the_item_adopts_the_intake_issue(self) -> None:
        item = self.t["INIT-SHOP-012"]
        self.assertEqual((item["adopt"], item["body"], item["repo"], item["state"]),
                         ("intake", None, "org/shop-meta", "in-progress"))
        self.assertEqual((item["title"], item["labels"]), ("INIT-SHOP-012: Search suggestions", ["kind/initiative"]))

    def test_sub_issue_chain_item_repo_wave_task(self) -> None:
        self.assertEqual(self.t["INIT-SHOP-012/shop-api"]["parent"], "INIT-SHOP-012")
        self.assertEqual(self.t["INIT-SHOP-012/shop-api/W2"]["parent"], "INIT-SHOP-012/shop-api")
        self.assertEqual(self.t["INIT-SHOP-012/shop-web/TSK-W1-01"]["parent"], "INIT-SHOP-012/shop-web/W1")
        keys = [t["key"] for t in self.out["tickets"]]
        for t in self.out["tickets"]:
            if t["parent"]:
                self.assertLess(keys.index(t["parent"]), keys.index(t["key"]), "parents come first")

    def test_task_links_its_pr_and_shows_verified(self) -> None:
        task = self.t["INIT-SHOP-012/shop-api/TSK-W1-01"]
        self.assertEqual((task["state"], task["closed"]), ("done", True))
        self.assertEqual((task["link"]["type"], task["link"]["number"]), ("task-pr", 31))
        self.assertEqual(task["attributes"]["verified"],
                         {"actor": "qa-ana", "actor-type": "human", "at": "2026-12-07T09:10:00Z",
                          "label": "task/verified"})
        self.assertIn("<!-- prayog-board: INIT-SHOP-012/shop-api/TSK-W1-01 -->", task["body"])
        self.assertIn("https://github.com/org/shop-api/pull/31", task["body"])
        open_task = self.t["INIT-SHOP-012/shop-api/TSK-W2-01"]
        self.assertEqual((open_task["state"], open_task["attributes"]), ("in-progress", {"verified": None}))

    def test_wave_state_and_progress_come_from_its_tasks(self) -> None:
        w1, w2, web = (self.t[f"INIT-SHOP-012/{k}"] for k in ("shop-api/W1", "shop-api/W2", "shop-web/W1"))
        self.assertEqual((w1["state"], w1["progress"]), ("done", {"total": 2, "done": 2, "verified": 2}))
        self.assertIn("2 of 2 tasks done, 2 verified.", w1["body"])
        self.assertEqual((w2["state"], web["state"]), ("in-progress", "in-progress"))
        self.assertEqual(web["progress"], {"total": 1, "done": 0, "verified": 1})

    def test_the_same_plan_twice_is_identical(self) -> None:
        self.assertEqual(shop(), shop())

    def test_done_at_closure_after_every_repo_integrates(self) -> None:
        f = facts("INIT-SHOP-012")
        f["repos"]["org/shop-api"].append("integrate")
        self.assertEqual(by_key(shop(f)[0])["INIT-SHOP-012"]["state"], "in-progress")
        f["reached"] += ["release", "closure"]
        self.assertEqual(by_key(shop(f)[0])["INIT-SHOP-012"]["state"], "done")

    def test_a_repo_ticket_per_impacted_repo_in_that_repo(self) -> None:
        """The impact map's `in` rows, each in its repo under the programme's org (shop-docs is out)."""
        repos = [t for t in self.out["tickets"] if t["kind"] == "repo"]
        self.assertEqual([(t["key"], t["repo"], t["title"]) for t in repos], [
            ("INIT-SHOP-012/shop-api", "org/shop-api", "INIT-SHOP-012: shop-api"),
            ("INIT-SHOP-012/shop-web", "org/shop-web", "INIT-SHOP-012: shop-web")])
        self.assertTrue(all(t["state"] == "in-progress" for t in repos))   # a task pull request is open in each
        out, _ = shop(programme=FX / "nowhere" / ".prayog" / "programme.json")
        self.assertEqual(out, {})

    def test_a_contract_ticket_in_its_providers_repo_linked_to_its_pull_request(self) -> None:
        c = self.t["INIT-SHOP-012/contract/CTR-01"]
        self.assertEqual((c["repo"], c["parent"], c["title"], c["state"]),
                         ("org/shop-api", "INIT-SHOP-012/shop-api", "INIT-SHOP-012 CTR-01: suggest-api", "done"))
        self.assertEqual((c["link"]["type"], c["link"]["number"]), ("contract-pr", 7))
        self.assertEqual(c["fields"], FIELDS | {"Lane": "contract", "Contract": "CTR-01@v1"})
        self.assertNotIn("Contract", {f for t in self.out["tickets"] if t["kind"] != "contract"
                                      for f, v in t["fields"].items() if v})

    def test_lane_shows_the_lane_of_the_latest_step_reached(self) -> None:
        self.assertEqual({k: self.t[k]["fields"]["Lane"] for k in (
            "INIT-SHOP-012", "INIT-SHOP-012/shop-api/W1", "INIT-SHOP-012/shop-api/TSK-W2-01")},
            {"INIT-SHOP-012": "integrate", "INIT-SHOP-012/shop-api/W1": "integrate",
             "INIT-SHOP-012/shop-api/TSK-W2-01": "build"})
        out, _ = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["triage-item", "prd"]})
        self.assertEqual(out["tickets"][0]["fields"], FIELDS | {"Lane": "pm"})

    def test_the_plan_orders_the_waves_by_blocked_by_and_order(self) -> None:
        got = {k: (self.t[k]["fields"]["Order"], self.t[k]["blocked_by"]) for k in (
            "INIT-SHOP-012/shop-api/W1", "INIT-SHOP-012/shop-web/W1", "INIT-SHOP-012/shop-api/W2")}
        self.assertEqual(got, {"INIT-SHOP-012/shop-api/W1": (1, []),
                               "INIT-SHOP-012/shop-web/W1": (2, ["INIT-SHOP-012/shop-api/W1",
                                                                 "INIT-SHOP-012/contract/CTR-01"]),
                               "INIT-SHOP-012/shop-api/W2": (3, [])})
        out, _ = shop(build_plan=None)
        self.assertTrue(all(t["fields"]["Order"] is None for t in out["tickets"]))
        self.assertEqual({t["key"]: t["blocked_by"] for t in out["tickets"] if t["blocked_by"]},
                         {"INIT-SHOP-012/shop-web/W1": ["INIT-SHOP-012/contract/CTR-01"]})

    def test_a_task_a_builder_may_claim_is_ready(self) -> None:
        """Ready: the plan signed, its wave blocked by no open ticket (the plan's order, the contracts it needs),
        every task of the repo's earlier waves merged, and no assignee."""
        f = facts("INIT-SHOP-012")
        f["reached"].append("plan")
        for k in ("INIT-SHOP-012/shop-api/TSK-W2-01", "INIT-SHOP-012/shop-web/TSK-W1-01"):
            f["tickets"][k] = {}
        state = lambda f: {k: t["state"] for k, t in by_key(shop(f)[0]).items()  # noqa: E731
                           if k.endswith(("TSK-W2-01", "web/TSK-W1-01"))}
        self.assertEqual(state(f), {"INIT-SHOP-012/shop-api/TSK-W2-01": "ready",
                                    "INIT-SHOP-012/shop-web/TSK-W1-01": "ready"})
        unsigned = copy.deepcopy(f)
        unsigned["reached"].remove("plan")   # the task gate's upstream is the plan: not signed
        self.assertEqual(set(state(unsigned).values()), {"planned"})
        claimed = copy.deepcopy(f)
        claimed["tickets"]["INIT-SHOP-012/shop-api/TSK-W2-01"]["assignees"] = ["dev-c"]
        self.assertEqual(state(claimed)["INIT-SHOP-012/shop-api/TSK-W2-01"], "planned")
        earlier = copy.deepcopy(f)            # TSK-W1-02 of the earlier wave not merged
        earlier["tickets"]["INIT-SHOP-012/shop-api/TSK-W1-02"]["reached"] = ["task-pr-action"]
        self.assertEqual(state(earlier)["INIT-SHOP-012/shop-api/TSK-W2-01"], "planned")
        blocked = copy.deepcopy(f)            # web W1 needs CTR-01, whose contract gate has not signed
        blocked["tickets"]["INIT-SHOP-012/contract/CTR-01"]["reached"] = []
        self.assertEqual(state(blocked)["INIT-SHOP-012/shop-web/TSK-W1-01"], "planned")
        after = copy.deepcopy(f)              # web W1 comes after api W1 in the plan's order
        after["tickets"]["INIT-SHOP-012/shop-api/W1"]["reached"] = []
        self.assertEqual(state(after)["INIT-SHOP-012/shop-web/TSK-W1-01"], "planned")
        stop = copy.deepcopy(f) | {"stops": [STOP]}
        self.assertEqual(set(state(stop).values()), {"blocked"})
        f["tickets"]["INIT-SHOP-012/shop-api/TSK-W2-01"]["assignees"] = "dev-c"
        self.assertEqual(shop(f)[1], ["bad-facts: tickets.INIT-SHOP-012/shop-api/TSK-W2-01.assignees is a list of "
                                      "logins"])

    def test_with_one_service_repo_there_is_no_plan_and_a_task_is_ready_after_its_spec(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        one = tmp / "shop-meta" / ".prayog" / "programme.json"
        one.parent.mkdir(parents=True)
        one.write_text(json.dumps({"org": "org", "repos": {"shop-meta": {"role": "meta"},
                                   "shop-design": {"role": "solution-design"}, "shop-api": {"role": "service"}}}))
        f = facts("BUG-API-31")
        f["repos"]["org/shop-api"] = ["spec"]
        f["tickets"]["BUG-API-31/shop-api/TSK-W1-01"] = {}
        task = lambda **kw: by_key(bug(f, **kw)[0])["BUG-API-31/shop-api/TSK-W1-01"]["state"]  # noqa: E731
        self.assertEqual(task(programme=one), "ready")
        self.assertEqual(task(), "planned")   # three service repos: the plan comes first

    def test_a_wave_that_needs_a_contract_is_blocked_by_its_ticket_which_lists_its_providers(self) -> None:
        web, ctr = self.t["INIT-SHOP-012/shop-web/W1"], self.t["INIT-SHOP-012/contract/CTR-01"]
        self.assertIn("INIT-SHOP-012/contract/CTR-01", web["blocked_by"])
        self.assertIn("needs: CTR-01@v1 (INIT-SHOP-012/contract/CTR-01)", web["body"])
        self.assertIn("provided by: INIT-SHOP-012/shop-api/W1", ctr["body"])
        self.assertEqual(self.out["notes"], [])

    def test_a_contract_no_wave_provides_and_an_unknown_ref_are_noted_never_invented(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        api = json.loads((FIX / "board/shop-api/docs/spec/INIT-SHOP-012/manifest.yaml").read_text())
        web = json.loads((FIX / "board/shop-web/docs/spec/INIT-SHOP-012/manifest.yaml").read_text())
        api["work"][0].pop("provides")
        web["work"][0]["needs"] = ["CTR-01@v1", "CTR-09@v1"]
        (tmp / "api.yaml").write_text(json.dumps(api))
        (tmp / "web.yaml").write_text(json.dumps(web))
        out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", facts("INIT-SHOP-012"), PRD,
                                    [(tmp / "api.yaml", "org/shop-api"), (tmp / "web.yaml", "org/shop-web")], **PAPERS)
        self.assertEqual(errs, [])
        self.assertEqual(out["notes"], [
            "unknown-ref: INIT-SHOP-012/shop-web/W1 needs CTR-09@v1, which no contract ticket is (not invented)",
            "unprovided: CTR-01@v1 — nothing in org/shop-api's work-manifest provides it"])
        self.assertFalse([k for k in by_key(out) if "CTR-09" in k])

    def test_appetite_estimate_actual_and_context_on_the_board(self) -> None:
        """Appetite from the live PRD, the latest lane's estimate, the actual weeks from merge dates and the
        intake's context check — shown, never compared."""
        tmp = Path(tempfile.mkdtemp())
        papers = dict(PAPERS)
        for name in ("impact", "solution", "build_plan"):
            text = PAPERS[name].read_text(encoding="utf-8")
            m = pm.manifest(text)[0]
            m["estimate"] = {"weeks": {"impact": 5, "solution": 6, "build_plan": 7}[name]}
            if name == "build_plan":
                m["estimate"]["calendar"] = "2027-W05–2027-W11"
                m["order"][0]["estimate"] = {"weeks": 2}
            papers[name] = tmp / f"{name}.md"
            papers[name].write_text(re.sub(r"```json\n.*?\n```", lambda _m: "```json\n" + json.dumps(m) + "\n```",
                                           text, count=1, flags=re.S), encoding="utf-8")
        api = json.loads(API.read_text(encoding="utf-8"))
        api["estimate"] = {"weeks": 3}
        (tmp / "api.yaml").write_text(json.dumps(api), encoding="utf-8")
        intake = FIX / "outline" / "intake" / "INIT-FX-010.md"
        partial = tmp / "intake.md"
        partial.write_text(re.sub(r"### actors\n.*?(?=\n### )", "", intake.read_text(encoding="utf-8"), flags=re.S),
                           encoding="utf-8")
        f = facts("INIT-SHOP-012") | {"merged": {"prd": "2027-01-06", "closure": "2027-02-02"}}
        manifests = [(tmp / "api.yaml", "org/shop-api"), (WEB, "org/shop-web")]
        out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", f, PRD, manifests,
                                    intake_text=intake, **papers)
        self.assertEqual(errs, [])
        t = by_key(out)
        item = t["INIT-SHOP-012"]["fields"]
        self.assertEqual((item["Appetite"], item["Estimate"], item["Actual"], item["Context"]),
                         (4, "plan 7 wk (2027-W05–2027-W11)", "5 wk (2027-W01–2027-W05)", "supplied"))
        self.assertEqual(t["INIT-SHOP-012/shop-api"]["fields"]["Estimate"], "spec 3 wk")
        self.assertEqual(t["INIT-SHOP-012/shop-web"]["fields"]["Estimate"], "spec not estimated")
        self.assertEqual(t["INIT-SHOP-012/shop-api/W1"]["fields"]["Estimate"], "plan 2 wk")
        self.assertEqual(t["INIT-SHOP-012/shop-web/W1"]["fields"]["Estimate"], "plan not estimated")
        self.assertEqual(t["INIT-SHOP-012/contract/CTR-01"]["fields"]["Estimate"], None)
        self.assertTrue(all(x["fields"][k] is None for x in out["tickets"][1:] for k in ("Appetite", "Actual", "Context")))
        out, _ = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", f, PRD, manifests,
                                 intake_text=partial, **(papers | {"build_plan": None}))
        self.assertEqual((by_key(out)["INIT-SHOP-012"]["fields"]["Estimate"],
                          by_key(out)["INIT-SHOP-012"]["fields"]["Context"]), ("solution 6 wk", "partial"))
        out, _ = bug(intake_text=intake)   # a bug brings no context
        self.assertIsNone(out["tickets"][0]["fields"]["Context"])

    def test_a_merge_day_that_is_not_a_date_and_a_missing_intake_are_refused(self) -> None:
        _, errs = shop(facts("INIT-SHOP-012") | {"merged": {"prd": "last week"}})
        self.assertIn("bad-facts: merged.prd 'last week' is not a day (YYYY-MM-DD)", errs)
        _, errs = shop(intake_text=FX / "nowhere.md")
        self.assertTrue(errs and errs[0].startswith("bad-source:"), errs)

    def test_a_repo_ticket_is_done_when_its_integrate_merges(self) -> None:
        f = facts("INIT-SHOP-012")
        f["repos"]["org/shop-api"].append("integrate")
        t = by_key(shop(f)[0])
        self.assertEqual((t["INIT-SHOP-012/shop-api"]["state"], t["INIT-SHOP-012/shop-web"]["state"]),
                         ("done", "in-progress"))
        self.assertEqual(t["INIT-SHOP-012"]["state"], "in-progress")   # the item closes at closure

    def test_the_solution_gate_counts_on_the_board(self) -> None:
        """The design fork's steps are on the path: the solution gate moves the item and creates repo tickets."""
        self.assertIn("solution", board_plan.kind_path(pm.contract(), "bug"))
        self.assertIn("map-impact", board_plan.kind_path(pm.contract(), "bug"))
        out, errs = bug({"reached": ["triage-item", "prd", "solution"]})
        self.assertEqual(errs, [])
        self.assertEqual([(t["key"], t["state"]) for t in out["tickets"]],
                         [("BUG-API-31", "in-progress"), ("BUG-API-31/shop-api", "planned")])
        self.assertEqual(out["tickets"][0]["fields"]["Lane"], "solution")

    def test_an_initiative_is_planned_from_triage(self) -> None:
        out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["triage-item"]})
        self.assertEqual(errs, [])
        self.assertEqual([(t["key"], t["state"], t["adopt"]) for t in out["tickets"]],
                         [("INIT-SHOP-012", "planned", "intake")])

    def test_before_the_solution_gate_only_the_item(self) -> None:
        out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, PRD, SHOP,
                                    **PAPERS)
        self.assertEqual(errs, [])
        self.assertEqual([(t["key"], t["state"]) for t in out["tickets"]], [("INIT-SHOP-012", "planned")])
        out, _ = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {}, PRD, SHOP, **PAPERS)
        self.assertEqual(out["tickets"], [])


    def test_a_merged_prd_is_read_for_its_title_only(self) -> None:
        """The board reads a merged PRD for its id and title only: it is never re-linted."""
        with tempfile.TemporaryDirectory() as d:
            prd = Path(d) / "docs" / "prd" / "INIT-SHOP-012.md"
            prd.parent.mkdir(parents=True)
            prd.write_text(PRD.read_text(encoding="utf-8").replace(
                "skill-version: 3.0.0-rc.6\n", "skill-version: 3.0.0-rc.8\nact: write-prd\n"), encoding="utf-8")
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, SHOP,
                                        **PAPERS)
            self.assertEqual(errs, [])
            self.assertEqual(out["tickets"][0]["title"], "INIT-SHOP-012: Search suggestions")


class BugTest(unittest.TestCase):
    def test_a_single_task_bug_follows_the_feature_flow(self) -> None:
        out, errs = bug()
        self.assertEqual(errs, [])
        self.assertEqual(out["flow"], "feature")
        self.assertEqual(by_key(out)["BUG-API-31/shop-api/W1"]["state"], "in-progress")  # its closeout is to come
        self.assertIsNone(out["tickets"][0]["title"], "no PRD given: the intake issue keeps its title")
        self.assertEqual(out["tickets"][0]["labels"], ["kind/bug"])

    def test_only_steps_on_the_kind_path_count(self) -> None:
        out, errs = bug({"reached": ["triage-item", "rollout"]})  # the rollout gate is not on the bug path
        self.assertEqual(errs, [])
        self.assertEqual([(t["key"], t["state"]) for t in out["tickets"]], [("BUG-API-31", "planned")])
        self.assertNotIn("rollout", board_plan.kind_path(pm.contract(), "bug"))
        self.assertIn("task-pr-action", board_plan.kind_path(pm.contract(), "bug"))


class OverlaysTest(unittest.TestCase):
    def test_an_open_stop_blocks_every_open_ticket(self) -> None:
        f = facts("INIT-SHOP-012")
        f["stops"] = [STOP]
        t = by_key(shop(f)[0])
        self.assertEqual(t["INIT-SHOP-012"]["state"], "blocked")
        self.assertEqual(t["INIT-SHOP-012/shop-api/TSK-W2-01"]["state"], "blocked")
        self.assertEqual(t["INIT-SHOP-012/shop-api/W1"]["state"], "done")
        f["stops"] = [dict(STOP, status="resolved")]
        self.assertEqual(by_key(shop(f)[0])["INIT-SHOP-012"]["state"], "in-progress")

    def test_hold_marks_every_ticket_held_without_moving_it(self) -> None:
        f = facts("INIT-SHOP-012")
        f["hold"] = True
        out, _ = shop(f)
        self.assertTrue(out["held"] and all(t["held"] for t in out["tickets"]))
        self.assertEqual([t["state"] for t in out["tickets"]], [t["state"] for t in shop()[0]["tickets"]])

    def test_stopped_stops_what_is_not_done(self) -> None:
        f = facts("INIT-SHOP-012")
        f["stopped"] = True
        t = by_key(shop(f)[0])
        self.assertEqual((t["INIT-SHOP-012"]["state"], t["INIT-SHOP-012"]["closed"]), ("stopped", True))
        self.assertEqual(t["INIT-SHOP-012/shop-api/W1"]["state"], "done")

    def test_a_closed_ticket_names_its_close_reason(self) -> None:
        f = facts("INIT-SHOP-012")
        f["stopped"] = True
        t = by_key(shop(f)[0])
        self.assertEqual({k: t[k]["close_reason"] for k in ("INIT-SHOP-012", "INIT-SHOP-012/shop-api/W1")},
                         {"INIT-SHOP-012": "not planned", "INIT-SHOP-012/shop-api/W1": "completed"})
        self.assertIsNone(by_key(shop()[0])["INIT-SHOP-012/shop-api/W2"]["close_reason"])


class FindingsTest(unittest.TestCase):
    def test_bad_facts(self) -> None:
        f = facts("INIT-SHOP-012")
        f["reached"].append("not-a-step")
        f["tickets"]["INIT-SHOP-012/shop-api/TSK-W9-01"] = {"reached": []}
        f["tickets"]["INIT-SHOP-012/shop-web/TSK-W1-01"]["verified"] = {"actor": "qa-ben"}
        f["stops"] = [{"item": "INIT-SHOP-012"}]
        _, errs = shop(f)
        self.assertEqual(len(errs), 4, errs)
        self.assertTrue(all(e.startswith("bad-facts") for e in errs))

    def test_no_ticket_without_a_manifest(self) -> None:
        _, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", facts("INIT-SHOP-012"), PRD,
                                  [(API, "org/shop-api")], **PAPERS)
        self.assertTrue(any(e.startswith("no-ticket: org/shop-web") for e in errs), errs)

    def test_no_ticket_without_the_impact_map_or_solution_after_the_solution_gate(self) -> None:
        for gone, flag in (("impact", "--impact"), ("solution", "--solution")):
            with self.subTest(gone=gone):
                _, errs = shop(**{gone: None})
                self.assertIn(f"no-ticket: the item reached solution but no {gone} was given ({flag})", errs)

    def test_design_papers_are_this_items_and_the_manifests_impacted(self) -> None:
        _, errs = shop(impact=DESIGN / "impact" / "BUG-API-31.md")
        self.assertTrue(any(e.startswith("bad-source:") and "impact map of 'BUG-API-31'" in e for e in errs), errs)
        _, errs = shop(programme=None)
        self.assertTrue(any("no programme org" in e for e in errs), errs)
        with tempfile.TemporaryDirectory() as d:
            impact = Path(d) / "INIT-SHOP-012.md"
            impact.write_text(PAPERS["impact"].read_text(encoding="utf-8").replace(
                '{"repo": "shop-web", "verdict": "in"}', '{"repo": "shop-web", "verdict": "out"}'), encoding="utf-8")
            _, errs = shop(impact=impact)
            self.assertIn("bad-source: a work-manifest for org/shop-web, which the impact map does not put in (its "
                          "repos: org/shop-api)", errs)
            plan = Path(d) / "plan.md"
            plan.write_text(PAPERS["build_plan"].read_text(encoding="utf-8").replace(
                '"after": [{"repo": "shop-api", "wave": 1}]', '"after": [{"repo": "shop-api", "wave": 9}]'),
                encoding="utf-8")
            _, errs = shop(build_plan=plan)
            self.assertIn("bad-source: the plan's order has no INIT-SHOP-012/shop-api/W9 (an `after` of "
                          "INIT-SHOP-012/shop-web/W1)", errs)

    def test_bad_sources(self) -> None:
        _, errs = board_plan.plan("INIT-SHOP-099", "initiative", "org/shop-meta", {}, PRD)
        self.assertTrue(errs[0].startswith("bad-source"))
        _, errs = board_plan.plan("INIT-SHOP-012", "nope", "org/shop-meta", {}, PRD)
        self.assertTrue(errs[0].startswith("bad-source: unknown kind"))
        _, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {}, PRD, [(BUG, "org/shop-api")])
        self.assertTrue(errs[0].startswith("bad-source"))
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "INIT-SHOP-012.md"
            shutil.copy(PRD, bad)
            bad.write_text(bad.read_text(encoding="utf-8").replace("## summary", "## nothing"), encoding="utf-8")
            # the board reads the merged PRD's id and title only; prd_lint's rules belong to the prd gate
            _, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {}, bad)
            self.assertEqual(errs, [])

    def test_a_manifest_before_the_spec_gate_must_pass_spec_lint(self) -> None:
        base = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
        with tempfile.TemporaryDirectory() as d:
            impact = Path(d) / "INIT-FX-030.md"
            impact.write_text('## manifest\n```json\n{"item": "INIT-FX-030", "repos": [{"repo": "fx-api", '
                              '"verdict": "in"}]}\n```\n', encoding="utf-8")
            out, errs = board_plan.plan("INIT-FX-030", "initiative", "org/fx-meta",
                                        {"reached": ["prd"], "repos": {"org/fx-api": ["spec"]}},
                                        base / "fx-meta/docs/prd/INIT-FX-030.md",
                                        [(base / "fx-api/docs/spec/INIT-FX-030/manifest.yaml", "org/fx-api")],
                                        programme=PROGRAMME, impact=impact)
        self.assertEqual(errs, [])
        self.assertIn("INIT-FX-030/fx-api/TSK-W1-02", out["repos"]["org/fx-api"])


class GenericTicketTypesTest(unittest.TestCase):
    """Ticket types come from the lock alone: renamed types and a fourth level plan with no code change."""

    def toy_lock(self) -> dict:
        lock = copy.deepcopy(pm.contract())
        b = lock["board"]
        ren = {"item": "epic", "repo": "component", "contract": "interface", "wave": "sprint", "task": "story"}
        tickets = {}
        for old, spec in b["tickets"].items():
            spec = dict(spec, key=spec["key"].replace("{wave}", "{sprint}").replace("{task}", "{story}"),
                        title=spec["title"].replace("{wave}", "{sprint}").replace("{task}", "{story}"))
            if spec.get("parent"):
                spec["parent"] = ren[spec["parent"]]
            tickets[ren[old]] = spec
        tickets["sprint"]["key"] = "{id}/{repo}/S{sprint}"
        tickets["story"]["attributes"] = ["checked"]
        tickets["file"] = {"repo_role": "service", "source": "work-manifest", "key": "{id}/{repo}/{story}/{path}",
                           "title": "{story} touches {path}", "parent": "story"}
        b["tickets"] = tickets
        b["derive"] = {ren[k]: v for k, v in b["derive"].items()} | {"file": {"spec": "planned"}}
        lock["bindings"]["github"]["labels"] = lock["bindings"]["github"]["labels"] + [{"name": "story/checked"}]
        return lock

    def test_a_toy_ticket_tree_plans(self) -> None:
        f = {"reached": ["triage-item", "solution"], "repos": {"org/shop-api": ["spec"]},
             "tickets": {"BUG-API-31/shop-api/TSK-W1-01": {"reached": ["task-pr-action"],
                                                        "checked": {"actor": "a", "at": "t"}}}}
        with mock.patch.object(board_plan.pm, "contract", return_value=self.toy_lock()):
            out, errs = bug(f)
        self.assertEqual(errs, [])
        self.assertEqual([(t["kind"], t["key"], t["state"]) for t in out["tickets"]], [
            ("epic", "BUG-API-31", "in-progress"),
            ("component", "BUG-API-31/shop-api", "in-progress"),
            ("sprint", "BUG-API-31/shop-api/S1", "in-progress"),
            ("story", "BUG-API-31/shop-api/TSK-W1-01", "in-progress"),
            ("file", "BUG-API-31/shop-api/TSK-W1-01/src/api/suggest.py", "planned")])
        self.assertEqual(out["tickets"][3]["attributes"]["checked"]["label"], "story/checked")
        self.assertEqual(out["tickets"][4]["parent"], "BUG-API-31/shop-api/TSK-W1-01")

    def test_the_script_names_no_ticket_type(self) -> None:
        code = (ROOT / "prayog" / "commands" / "board_plan.py").read_text(encoding="utf-8").split('"""', 2)[2]
        # record fields read with .get() (a stop's `item`, a manifest's `initiative`) are not ticket types
        self.assertEqual(re.findall(r"""(?<!get\()["'](?:item|wave|task|initiative)["']""", code), [])


class BoardPlanInterfaceTest(unittest.TestCase):
    def test_versioned_shape(self) -> None:
        board = FIX / "board"
        out = run("board-plan", "--id", "INIT-SHOP-012", "--kind", "initiative",
                  "--intake", "org/shop-meta", "--facts", str(board / "INIT-SHOP-012.facts.json"),
                  "--prd", str(board / "shop-meta/docs/prd/INIT-SHOP-012.md"),
                  "--manifest", str(board / "shop-api/docs/spec/INIT-SHOP-012/manifest.yaml"), "--repo", "org/shop-api",
                  "--manifest", str(board / "shop-web/docs/spec/INIT-SHOP-012/manifest.yaml"), "--repo", "org/shop-web",
                  "--programme", str(PROGRAMME), "--impact", str(PAPERS["impact"]),
                  "--solution", str(PAPERS["solution"]), "--plan", str(PAPERS["build_plan"])).stdout
        plan = json.loads(out)
        self.assertEqual((plan["schema_version"], plan["id"], plan["kind"]), (3, "INIT-SHOP-012", "initiative"))
        self.assertEqual(set(plan), {"schema_version", "id", "kind", "flow", "held", "repos", "tickets", "notes"})
        self.assertEqual(set(plan["tickets"][0]), {"key", "kind", "repo_role", "repo", "adopt", "title", "body",
                                                    "labels", "parent", "state", "closed", "close_reason", "held", "link",
                                                    "attributes", "progress", "fields", "blocked_by"})
        self.assertEqual(by_key(plan), by_key(shop()[0]))


class BoardAndIdsTest(unittest.TestCase):
    def test_a_bug_item_ticket_is_in_the_service_repo_that_holds_its_intake(self) -> None:
        from prayog.commands import board_plan
        board = ROOT / "tests" / "fixtures" / "board"
        facts = json.loads((board / "BUG-API-31.facts.json").read_text(encoding="utf-8"))
        out, errs = board_plan.plan("BUG-API-31", "bug", "org/shop-api", facts, None,
                                    [(board / "shop-api" / "docs" / "spec" / "BUG-API-31" / "manifest.yaml", "org/shop-api")],
                                    **BUG_PAPERS)
        self.assertEqual(errs, [])
        item = next(t for t in out["tickets"] if t["kind"] == "item")
        self.assertEqual((item["repo"], item["adopt"]), ("org/shop-api", "intake"))
        self.assertEqual(pm.contract()["board"]["tickets"]["item"]["repo_role"], "any")
        task = next(t for t in out["tickets"] if t["kind"] == "task")
        self.assertIn(pm.contract()["board"]["marker"].format(key=task["key"]), task["body"])

    def test_a_missing_code_is_recommended_from_the_programme_not_the_org(self) -> None:
        with self.assertRaises(pm.ItemIdError) as e:
            pm.render_item_id("initiative", {"repo_codes": {"order-desk-api": "API", "order-desk-web": "WEB"}})
        self.assertIn("programme_code (recommended: OD, from order-desk)", str(e.exception))
        with self.assertRaises(pm.ItemIdError) as e:
            pm.render_item_id("bug", {"repo_codes": {"order-desk-web": "WEB"}}, repo="order-desk-api", issue=3)
        self.assertIn("repos.order-desk-api.code (recommended: API", str(e.exception))

    def test_nnn_is_counted_programme_wide(self) -> None:
        from prayog.commands import item_ids
        self.assertEqual((pm.contract()["item_id"]["nnn_scope"], pm.contract()["item_id"]["nnn_sources"]),
                         ("programme", ["intake-markers", "branches", "pr-heads", "merge-subjects"]))
        ids = {"programme_code": "OD", "repo_codes": {"order-desk-meta": "META", "order-desk-api": "API"}}
        # what every repo shows: meta's harness branch, api's merge subject of another harness change
        seen = ("refs/heads/harness/HARNESS-OD-001\n"
                "Merge pull request #31 from acme/harness/HARNESS-OD-002\n")
        self.assertEqual(pm.render_item_id("harness", ids, existing=item_ids.existing_ids("harness", ids, [], seen)),
                         "HARNESS-OD-003")


if __name__ == "__main__":
    unittest.main()
