"""The frontier: state from files and branch tips, done-by-a-later-gate, inference, the next steps."""
import subprocess
import sys
import json
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm
from prayog.commands import frontier
from prayog import session

for _v in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT"):  # a test run inside an agent session is not an agent's claim
    __import__("os").environ.pop(_v, None)
# the tests switch people by git user.name; the session's GitHub login is not theirs
_REAL_PERSON = session.person


def setUpModule() -> None:
    session.person = lambda repo, env=None: (subprocess.run(["git", "-C", str(repo), "config", "user.name"],
                                                            capture_output=True, text=True).stdout.strip(), "git")


def tearDownModule() -> None:
    session.person = _REAL_PERSON

ID = "INIT-TST-001"


from support import git  # noqa: E402
def repo(root: Path, name: str, files: dict[str, str]) -> Path:
    r = root / name
    r.mkdir()
    git(r, "init", "-q", "-b", "develop")
    for rel, text in files.items():
        (r / rel).parent.mkdir(parents=True, exist_ok=True)
        (r / rel).write_text(text)
    (r / ".keep").write_text("")
    git(r, "add", "-A")
    git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed")
    return r


PRD = f"---\nkind: initiative\n---\n# {ID}\n"



def pm_doc(rel: str) -> str:
    """A tests/fixtures/outline path as it lives in a meta repo: the outline and the intake under docs/."""
    return "docs/" + rel if rel.startswith(("outline/", "intake/")) else rel

class Programme(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta = repo(root, "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n', f"docs/prd/{ID}.md": PRD})
        self.api = repo(root, "tst-api", {"README.md": "api\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def test_prd_on_develop_means_the_pm_lane_is_done(self):
        fr = frontier.Frontier(self.meta, ID).run()
        done = {e.get("step") or e.get("gate") for e in fr["entries"] if e["state"] == "done"}
        self.assertTrue({"triage-item", "write-outline", "write-prd", "run-readiness", "prd"} <= done, done)
        nxt = [e for e in fr["entries"] if e["state"] == "runnable"]
        self.assertEqual([(e["step"], e["repo"]) for e in nxt], [("map-impact", "tst-meta")])  # one service too

    def test_waiting_entries_name_what_they_wait_for(self):
        fr = frontier.Frontier(self.meta, ID).run()
        waits = [e for e in fr["entries"] if e["state"] == "waiting"]
        self.assertTrue(waits and all(e["reason"].startswith("after ") for e in waits))

    def test_next_steps_are_plain_lines_naming_the_repo(self):
        box = frontier.render(frontier.Frontier(self.meta, ID).run())
        self.assertIn(f"- Run /map-impact {ID} in tst-meta", box)
        self.assertTrue(box.startswith(f"Next for {ID} (initiative) — solution lane:"), box)
        self.assertIn("- Pending in the solution lane: /map-impact, /write-solution, /review-solution, "
                      "/write-solution-red, /evaluate-solution, /write-solution promote, /resolve-solution, "
                      "/write-solution fold, /open-pr, solution gate (design-decider approves).", box)
        self.assertIn("- Done in the pm lane: prd gate signed.", box)  # the lane before, closed in one line
        self.assertNotIn("Waiting", box)                               # nothing beyond the lane
        self.assertTrue(all(line.startswith(("Next for ", "- ")) for line in box.splitlines()), box)
        self.assertLess(len(box.splitlines()), 9)

    def test_json_is_schema_versioned(self):
        fr = frontier.Frontier(self.meta, ID).run()
        self.assertEqual(fr["schema_version"], frontier.SCHEMA)
        self.assertEqual(fr["kind"], "initiative")

    def test_the_item_is_inferred_from_the_branch_or_the_only_item(self):
        self.assertEqual(frontier.infer_item(self.meta)[0], ID)
        git(self.api, "switch", "-q", "-c", f"initiative/{ID}-TSK-W1-01")
        self.assertEqual(frontier.infer_item(self.api)[0], ID)

    def test_several_items_are_listed_not_guessed(self):
        (self.meta / "docs/prd/INIT-TST-002.md").write_text(PRD)
        iid, choices = frontier.infer_item(self.meta)
        self.assertIsNone(iid)
        self.assertEqual(choices, [ID, "INIT-TST-002"])

    def test_a_claim_shows_the_step_as_taken(self):
        git(self.meta, "config", f"prayog.claim.{ID}.map-impact", "nikd10x")
        e = [x for x in frontier.Frontier(self.meta, ID).run()["entries"] if x.get("step") == "map-impact"][0]
        self.assertEqual((e["state"], e["by"]), ("taken", "nikd10x"))

    def test_a_taken_step_says_how_to_free_a_stale_claim(self):
        git(self.meta, "config", f"prayog.claim.{ID}.map-impact", "claude-code for lena")
        box = frontier.render(frontier.Frontier(self.meta, ID).run())
        self.assertIn(f"prayog claim map-impact {ID} --release", box)


class OutlineStep(unittest.TestCase):
    """The outline has no gate of its own: checked at its step, it rides the PRD's pull request."""

    def test_write_prd_runs_once_the_outline_passes(self):
        fx = Path(__file__).resolve().parent / "fixtures" / "outline"
        with tempfile.TemporaryDirectory() as d:
            files = {pm_doc(str(p.relative_to(fx))): p.read_text() for p in fx.rglob("INIT-FX-010*") if p.is_file()}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-010")  # the outline is on its work branch, unsigned
            for rel, text in files.items():
                (meta / rel).parent.mkdir(parents=True, exist_ok=True)
                (meta / rel).write_text(text)
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "outline")
            fr = frontier.Frontier(meta, "INIT-FX-010", "initiative").run()
            by = {(e.get("step") or e.get("gate")): e for e in fr["entries"]}
            self.assertEqual(by["write-outline"]["state"], "done", by["write-outline"])
            self.assertNotIn("outline", by)
            self.assertEqual(by["write-prd"]["state"], "runnable", by.get("write-prd"))

    def test_a_written_uncommitted_outline_says_commit_then_names_write_prd(self):
        """A step whose paper passes but is not committed is finished, not re-run: the next steps say commit
        first, then the step after it — never the finished step again."""
        fx = Path(__file__).resolve().parent / "fixtures" / "outline"
        with tempfile.TemporaryDirectory() as d:
            files = {pm_doc(str(p.relative_to(fx))): p.read_text() for p in fx.rglob("INIT-FX-010*") if p.is_file()}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-010")
            for rel, text in files.items():  # written, not committed
                (meta / rel).parent.mkdir(parents=True, exist_ok=True)
                (meta / rel).write_text(text)
            fr = frontier.Frontier(meta, "INIT-FX-010", "initiative").run()
            by = {(e.get("step") or e.get("gate")): e for e in fr["entries"]}
            self.assertEqual(by["write-outline"]["state"], "uncommitted", by["write-outline"])
            self.assertEqual(by["write-prd"]["state"], "runnable", by.get("write-prd"))
            box = frontier.render(fr)
            self.assertIn("- Commit first: /write-outline", box)
            self.assertIn("- Then run /write-prd INIT-FX-010", box)
            self.assertNotIn("outline gate", box)
            self.assertNotIn("Run /write-outline", box)


    def test_papers_written_on_the_integration_branch_are_flagged_and_the_commit_names_the_work_branch(self):
        """Walk papers live on the work branch and reach the integration branch through a gate: written on
        develop, the check warns (on-integration) and the commit line names the work branch."""
        from prayog.commands import check
        fx = Path(__file__).resolve().parent / "fixtures" / "outline"
        with tempfile.TemporaryDirectory() as d:
            files = {pm_doc(str(p.relative_to(fx))): p.read_text() for p in fx.rglob("INIT-FX-010*") if p.is_file()}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})  # on develop
            for rel, text in files.items():
                (meta / rel).parent.mkdir(parents=True, exist_ok=True)
                (meta / rel).write_text(text)
            r = check.check("write-outline", "INIT-FX-010", meta, "initiative")
            self.assertTrue(any("on-integration" in str(w) for w in r.get("warnings") or []), r.get("warnings"))
            box = frontier.render(frontier.Frontier(meta, "INIT-FX-010", "initiative").run())
            self.assertIn("on the work branch initiative/INIT-FX-010", box)


class AfterPromote(unittest.TestCase):
    """Promote drops the outline and the candidates before any gate: the steps that wrote them stay done, and
    readiness that passed and was handed on is done though the papers it read are gone."""

    def test_the_pm_lane_is_done_up_to_the_prd_gate(self):
        fx = Path(__file__).resolve().parent / "fixtures" / "walk" / "post-promote"
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "fx-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
            for f in fx.rglob("*.md"):
                (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
                (meta / f.relative_to(fx)).write_text(f.read_text())
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "promoted")
            fr = frontier.Frontier(meta, "INIT-FX-030", "initiative").run()
            by = {(e.get("step") or e.get("gate")): e for e in fr["entries"]}
            for step in ("write-outline", "write-prd", "run-readiness"):
                self.assertEqual(by[step]["state"], "done", by[step])
            # the facts pass, so the gate's pull request opens first: the gate waits for it (no remote: none open)
            self.assertEqual(by["prd"]["state"], "waiting", by["prd"])
            self.assertEqual(by["open-pr"]["state"], "runnable", by["open-pr"])
            box = frontier.render(fr)  # the lane's story: the loop is over, the dropped outline's gate is gone
            self.assertEqual(box.splitlines()[:2], [
                "Next for INIT-FX-030 (initiative) — pm lane:",
                "- Run /open-pr INIT-FX-030 in fx-meta (a ready pull request from initiative/INIT-FX-030 into "
                "develop, not a draft)."], box)
            self.assertIn("- Done in the pm lane: /write-outline, /write-prd ↔ /run-readiness", box)
            self.assertNotIn("Loop:", box)
            self.assertNotIn("outline gate", box)
            self.assertNotIn("Commit first", box)  # everything is committed
            self.assertIn("- Pending in the pm lane: /open-pr, prd gate (intent-decider approves).", box)
            self.assertIn("/resolve-decisions.", box)
            # once the pull request is open, the engine says the act: the decider approves it
            from unittest import mock
            git(meta, "remote", "add", "origin", "https://example.invalid/fx-meta.git")
            git(meta, "update-ref", "refs/remotes/origin/develop", "develop")   # as fetched
            with mock.patch.object(frontier.Frontier, "item_prs", return_value=[_pr(7, "initiative/INIT-FX-030")]):
                box = frontier.render(frontier.Frontier(meta, "INIT-FX-030", "initiative").run())
            self.assertIn("- Approval: intent-decider approves PR #7 in fx-meta.", box)
            self.assertIn("- Pending in the pm lane: prd gate (intent-decider approves).", box)
            self.assertNotIn("Run /open-pr", box)


def _pr(number: int, head: str, state: str = "OPEN", reviews: list | None = None, oid: str = "h" * 40) -> dict:
    """A pull request as prayog/facts/pr.py item_prs reads it."""
    return {"number": number, "title": head, "state": state, "headRefName": head, "baseRefName": "develop",
            "headRefOid": oid, "mergedAt": "2026-12-01T00:00:00Z" if state == "MERGED" else None,
            "reviews": reviews or []}


class ForgeGate(unittest.TestCase):
    """A gate reads its pull request on the forge, never an attestation or a label: done when it merged; the next
    act on an open one is "<team> approves PR #N", said by the engine; a Request-changes review on the head is a
    gate round that sends the version back to its producer; the item ticket's hold pauses everything runnable."""

    def setUp(self):
        from unittest import mock
        self.mock = mock
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        fx = Path(__file__).resolve().parent / "fixtures" / "walk" / "post-promote"
        self.meta = repo(root, "fx-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
        git(self.meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
        for f in fx.rglob("*.md"):
            (self.meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
            (self.meta / f.relative_to(fx)).write_text(f.read_text())
        git(self.meta, "add", "-A")
        git(self.meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "promoted")
        git(self.meta, "remote", "add", "origin", "https://example.invalid/fx-meta.git")
        git(self.meta, "update-ref", "refs/remotes/origin/develop", "develop")   # as fetched

    def tearDown(self):
        self.tmp.cleanup()

    def run_with(self, prs: list[dict], held: str | None = None) -> dict:
        with self.mock.patch.object(frontier.Frontier, "item_prs", return_value=prs), \
                self.mock.patch.object(frontier.pm, "item_hold", return_value=(held, "")):
            return frontier.Frontier(self.meta, "INIT-FX-030", "initiative").run()

    def gate(self, fr: dict, gid: str = "prd") -> dict:
        return next(e for e in fr["entries"] if e.get("gate") == gid)

    def test_a_merged_pull_request_is_the_gate_done(self):
        fr = self.run_with([_pr(7, "initiative/INIT-FX-030", "MERGED")])
        self.assertEqual((self.gate(fr)["state"], self.gate(fr)["pr"]), ("done", 7))

    def test_an_open_pull_request_is_not_done_whatever_its_labels_or_comments(self):
        pr = _pr(7, "initiative/INIT-FX-030") | {"labels": ["prd/approved"]}
        e = self.gate(self.run_with([pr]))
        self.assertEqual((e["state"], e["act"]), ("runnable", "intent-decider approves PR #7"))

    def test_the_team_comes_from_the_repos_policy(self):
        pol = self.meta / ".github/prayog/policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text('{"org": "acme", "deciders": {"intent-decider": "product-leads"}}\n')
        e = self.gate(self.run_with([_pr(7, "initiative/INIT-FX-030")]))
        self.assertEqual(e["act"], "acme/product-leads approves PR #7")

    def test_an_approval_on_the_head_says_merge_and_on_an_older_commit_does_not(self):
        ok = [{"author": "pm", "state": "APPROVED", "commit": "h" * 40}]
        self.assertTrue(self.gate(self.run_with([_pr(7, "initiative/INIT-FX-030", reviews=ok)]))["act"]
                        .startswith("merge PR #7"))
        old = [{"author": "pm", "state": "APPROVED", "commit": "o" * 40}]
        self.assertEqual(self.gate(self.run_with([_pr(7, "initiative/INIT-FX-030", reviews=old)]))["act"],
                         "intent-decider approves PR #7")

    def test_request_changes_on_the_head_is_a_round_that_sends_the_version_back(self):
        asked = [{"author": "pm", "state": "CHANGES_REQUESTED", "commit": "h" * 40}]
        fr = self.run_with([_pr(7, "initiative/INIT-FX-030", reviews=asked)])
        e = self.gate(fr)
        self.assertEqual(e["state"], "waiting")
        self.assertIn("changes requested on PR #7, round 1", e["reason"])
        back = next(x for x in fr["entries"] if x.get("step") == "write-prd" and x["state"] == "runnable")
        self.assertIn("revise: changes requested on PR #7 by pm (round 1)", back["reason"])
        # pushed since: the team approves again; at the cap the next request is the owner's question
        cap = int(frontier.pm.contract()["gate_rounds"])
        many = [{"author": "pm", "state": "CHANGES_REQUESTED", "commit": f"{i}" * 40} for i in range(cap)]
        e = self.gate(self.run_with([_pr(7, "initiative/INIT-FX-030", reviews=many)]))
        self.assertEqual(e["state"], "runnable")
        self.assertIn(f"last round: {cap} Request-changes reviews", e["reason"])

    def test_the_tickets_hold_pauses_what_would_run(self):
        fr = self.run_with([_pr(7, "initiative/INIT-FX-030")], held="acme/fx-meta#3 carries hold")
        self.assertEqual(fr["held"], "acme/fx-meta#3 carries hold")
        self.assertFalse([e for e in fr["entries"] if e["state"] == "runnable"])
        self.assertIn("- Held: acme/fx-meta#3 carries hold", frontier.render(fr))

    def test_a_merged_gate_whose_upstream_changed_on_the_integration_branch_is_stale(self):
        f = frontier.Frontier(self.meta, "INIT-FX-030", "initiative")
        e = {"state": "done"}
        prd = self.meta / "docs/prd/INIT-FX-030.md"
        text = prd.read_text()
        git(self.meta, "switch", "-q", "develop")
        (self.meta / "docs/outline").mkdir(parents=True, exist_ok=True)
        (self.meta / "docs/outline/INIT-FX-030.md").write_text("v1\n")
        git(self.meta, "add", "-A")
        git(self.meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "v1")
        v1 = frontier._git(self.meta, "rev-parse", "HEAD")
        (self.meta / "docs/outline/INIT-FX-030.md").write_text("v2\n")
        git(self.meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "v2")
        git(self.meta, "update-ref", "refs/remotes/origin/develop", "develop")   # as fetched
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text(text)  # the signed PRD, made from the outline at v1
        with self.mock.patch.object(frontier.pm, "artifact_doc", return_value={"sources": [
                {"artifact": "outline", "path": "docs/outline/INIT-FX-030.md", "commit": v1, "status": "signed"}]}):
            f.stale_signed("prd", self.meta, e)
        self.assertEqual(e["state"], "stale", e)
        self.assertIn("changed on the integration branch since", e["reason"])


class Closure(unittest.TestCase):
    """The closure gate is one per repo whose role holds a paper it drops: the meta repo its PRD, the solution-design
    repo its design papers; a service keeps nothing to closure. A stopped item closes where its papers are."""

    FACTS = {"branches": {"integration": "develop"}, "repos": {"tst-meta": {"role": "meta"}, "tst-design": {"role": "solution-design"},
                       "tst-api": {"role": "service"}}}

    def programme(self, d: Path, design_files: dict[str, str]) -> tuple[Path, Path, Path]:
        import json as _j
        meta = repo(d, "tst-meta", {".prayog/programme.json": _j.dumps(self.FACTS), f"docs/prd/{ID}.md": PRD})
        return meta, repo(d, "tst-design", design_files), repo(d, "tst-api", {"README.md": "api\n"})

    def test_closure_fans_out_over_the_repos_that_hold_its_papers(self):
        with tempfile.TemporaryDirectory() as d:
            meta, design, api = self.programme(Path(d).resolve(), {})
            f = frontier.Frontier(meta, ID, "initiative")
            self.assertEqual(f.repos_for("closure", {}), [meta, design])   # a service holds no closure paper
            self.assertEqual(f.repos_for("release", {}), [api])             # the integration branch's

    def test_a_stopped_item_closes_where_its_papers_are(self):
        with tempfile.TemporaryDirectory() as d:
            meta, design, api = self.programme(Path(d).resolve(), {
                f"docs/impact/{ID}.md": "x\n", f"docs/solution/{ID}.md": "x\n", f"docs/solution/{ID}/1.md": "x\n"})
            f = frontier.Frontier(meta, ID, "initiative")
            f.stopped = "the contract gate (Q4)"
            fr = f.run()
            self.assertEqual(fr["stopped"], "the contract gate (Q4)")
            close = {e["repo"]: e for e in fr["entries"] if e.get("gate") == "closure"}
            self.assertEqual(sorted(close), ["tst-design", "tst-meta"])      # nothing of the item in tst-api
            self.assertEqual(close["tst-design"]["drops"], [f"docs/impact/{ID}.md", f"docs/solution/{ID}.md",
                                                            f"docs/solution/{ID}/1.md"])   # the design papers leave
            self.assertIn("the item stopped at the contract gate (Q4)", close["tst-design"]["reason"])
            self.assertFalse([e for e in fr["entries"] if e["state"] in ("runnable", "taken")
                              and e.get("gate") != "closure" and e.get("step") != "open-pr"])
            self.assertFalse(fr["done"])
            for r in (meta, design):     # each closure pull request merged: the papers have left
                git(r, "rm", "-rq", "docs")
                git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "closure")
            f = frontier.Frontier(meta, ID, "initiative")
            f.stopped = "the contract gate (Q4)"
            self.assertTrue(f.run()["done"])

    def test_the_owners_stop_at_a_gate_stops_the_item(self):
        with tempfile.TemporaryDirectory() as d:
            meta, design, _ = self.programme(Path(d).resolve(), {})
            f = frontier.Frontier(meta, ID, "initiative")
            e = {"state": "runnable", "type": "gate", "gate": "contract", "repo": "tst-api", "instance": None}
            real = pm.send_back_state
            pm.send_back_state = lambda *a, **k: {"refusals": 3, "pending": None, "last": {},
                                                  "escalation": {"decision": "stop", "question": "Q4"}}
            try:
                f.sent_back("contract", design, {}, e)
            finally:
                pm.send_back_state = real
            self.assertEqual((e["state"], f.stopped), ("blocked", "the contract gate (Q4)"))


class LanePlan(unittest.TestCase):
    """Pending comes from the contract: the lane's steps through its gate — a skill's later run named with its stage
    (promote, fold) — and the gate's pull request (every gate an open_pr action leads to)."""

    def plan(self):
        from types import SimpleNamespace
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.c, f.iid, f.kind, f.entries = frontier.pm.contract(), ID, "initiative", []
        f.graph = f.c["kind_graphs"]["initiative"]
        f.p = SimpleNamespace(repo=None, meta=None, services=[])
        return f, f.lane_plan()

    def test_the_pm_lane_runs_both_candidates_through_promote_review_fold_and_pull_request(self):
        _, plan = self.plan()
        self.assertEqual(plan["pm"], ["/write-outline", "/write-prd", "/run-readiness", "/write-prd-red",
                                      "/evaluate-prd", "/write-prd promote", "/resolve-decisions", "/write-prd fold",
                                      "/open-pr", "prd gate (intent-decider approves)"])

    def test_every_lane_gate_with_a_pull_request_opens_it_before_the_sign(self):
        f, plan = self.plan()
        for lane, gate in (("ux", "ux"), ("solution", "solution"), ("spec", "spec"), ("plan", "plan")):
            self.assertEqual(f.pr_node(gate), f"{gate}-pr-action")
            self.assertEqual(plan[lane][-2:], ["/open-pr", f"{gate} gate ({frontier.pm.gate_decider(gate, 'initiative')} "
                                                           "approves)"], plan[lane])
        self.assertEqual(plan["ux"], ["/design-ux", "/review-ux", "/open-pr", "ux gate (design-decider approves)"])
        self.assertNotIn("outline", plan["pm"])  # no gate of its own: the outline rides the prd pull request


class Reasons(unittest.TestCase):
    """A reason is read by a person: whole words, the rule code and the count in brackets, never cut mid-word."""

    def test_a_refusal_reads_as_words_then_its_code(self):
        why = frontier._why(["bad-reopen: PDC-06 decided items this shape keeps unchanged or drops — dropping an "
                             "item does not reopen the decision on the ones that remain, only adding does", "x", "y"],
                            "prayog check write-prd INIT-SAP-001")
        self.assertTrue(why.startswith("PDC-06 decided items"), why)
        self.assertTrue(why.endswith("(bad-reopen; +2 more — prayog check write-prd INIT-SAP-001)"), why)
        words = {w.strip(",") for w in "PDC-06 decided items this shape keeps unchanged or drops — dropping an item "
                 "does not reopen the decision on the ones that remain, only adding does …".split()}
        self.assertTrue({w.strip(",") for w in why.split(" (")[0].split()} <= words, why)  # no word cut in half

    def test_a_short_reason_is_whole(self):
        self.assertEqual(frontier._clip("one wave, one repo"), "one wave, one repo")
        self.assertFalse(frontier._clip("x" * 50 + " " + "y" * 200).endswith("y"))


class NextStepsByLane(unittest.TestCase):
    """The message is told from the lane of the next step: a live loop says its pair and round; a loop that
    passed is over; nothing beyond the lane, and no count of steps that wait."""

    def fr(self, outcome):
        return {"item": ID, "kind": "initiative", "done": False,
                "loops": [{"node": "run-readiness", "author": "write-prd", "round": 3, "cap": 5, "outcome": outcome,
                           "packet": ""}],
                "entries": [{"state": "done", "type": "step", "step": "write-outline", "lane": "pm"},
                            {"state": "runnable" if outcome != "pass" else "done", "type": "step",
                             "step": "write-prd", "lane": "pm", "command": "/write-prd", "driver": "agent"},
                            {"state": "done" if outcome != "pass" else "runnable", "type": "step",
                             "step": "run-readiness", "lane": "pm", "command": "/run-readiness"},
                            {"state": "waiting", "type": "gate", "name": "prd", "lane": "pm"},
                            {"state": "waiting", "type": "step", "name": "ground-solution", "lane": "spec"}]}

    def test_a_live_loop_says_its_pair_and_round(self):
        box = frontier.render(self.fr("findings"))
        self.assertIn("- Loop: /write-prd ↔ /run-readiness, round 3 of 5 → findings.", box)
        self.assertIn("- Pending in the pm lane: /write-prd, prd gate.", box)
        self.assertNotIn("ground-solution", box)   # beyond the lane
        self.assertNotIn("Waiting", box)

    def test_a_loop_that_passed_is_not_a_loop_line(self):
        self.assertNotIn("Loop:", frontier.render(self.fr("pass")))


class SaysWhyItDoesNotProceed(unittest.TestCase):
    """The next steps says why the walk does not proceed, and whoever runs it (a person or an agent) resolves it: a
    live PRD with an open assumption is not done, with the refusal naming the assumption and who confirms it."""

    def test_an_open_assumption_holds_the_live_prd(self):
        import json
        import re
        fx = Path(__file__).resolve().parent / "fixtures" / "walk" / "post-promote"
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "fx-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
            for f in fx.rglob("*.md"):
                (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
                (meta / f.relative_to(fx)).write_text(f.read_text())
            prd = meta / "docs" / "prd" / "INIT-FX-030.md"
            text = prd.read_text()
            m = re.search(r"```json\n(.*?)\n```", text, re.S)
            doc = json.loads(m.group(1))
            doc["assumptions"][0].update(status="open", confirm_by={"who": "orders-team", "stage": "readiness"})
            doc["assumptions"][0].pop("status_note", None)
            prd.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):])
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "promoted")
            fr = frontier.Frontier(meta, "INIT-FX-030", "initiative").run()
            staged = {e.get("stage"): e for e in fr["entries"] if e.get("step") == "write-prd"}
            self.assertEqual(staged["candidate-1"]["state"], "done")  # its stage passed long ago
            held = next(e for e in fr["entries"] if e["state"] == "runnable")  # the step after promote reads it
            self.assertIn("assumption-open-at-gate", held["reason"], held)
            self.assertFalse([e for e in fr["entries"] if e.get("gate") == "prd" and e["state"] == "runnable"])


class Claims(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = repo(Path(self.tmp.name), "tst-api", {"README.md": "x"})
        from prayog.commands import claim
        self.claim = claim

    def tearDown(self):
        self.tmp.cleanup()

    def as_(self, name):
        git(self.r, "config", "user.name", name)

    def test_one_step_one_holder_and_release(self):
        self.as_("tech-lead")
        self.assertTrue(self.claim.claim(self.r, ID, "write-spec")[0])
        self.as_("qa")
        ok, msg = self.claim.claim(self.r, ID, "write-spec")
        self.assertFalse(ok)
        self.assertIn("taken by tech-lead", msg)
        self.assertTrue(self.claim.claim(self.r, ID, "write-tests")[0])  # the next step of the lane is free
        self.claim.release(self.r, ID, "write-spec")
        self.assertIsNone(self.claim.holder(self.r, ID, "write-spec"))

    def test_a_person_takes_over_their_own_agents_claim_only(self):
        git(self.r, "config", f"prayog.claim.{ID}.build-task", "claude-code for lena")
        self.as_("ravi")
        ok, msg = self.claim.claim(self.r, ID, "build-task")
        self.assertFalse(ok)  # another person's agent: theirs to release
        self.assertIn("taken by claude-code for lena", msg)
        self.as_("lena")
        ok, msg = self.claim.claim(self.r, ID, "build-task")
        self.assertTrue(ok, msg)
        self.assertIn("taken over from claude-code for lena", msg)
        self.assertEqual(self.claim.holder(self.r, ID, "build-task"), "lena")
        self.assertFalse(self.claim.own_agent("lena", "claude-code for ravi"))  # an agent never takes a person's


class LaneDriver(unittest.TestCase):
    """Who drives a lane: the repo's policy.json autonomy.authorize (governance), else the contract."""

    def test_governance_overrides_the_contract_per_lane(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            self.assertEqual(frontier.pm.lane_driver("spec", r), "human")  # the contract: a person drives
            pol = r / frontier.pm.binding()["policy_json"]["path"]
            pol.parent.mkdir(parents=True)
            pol.write_text('{"autonomy": {"authorize": {"spec": "agent", "build": "agent"}}}')
            self.assertEqual(frontier.pm.lane_driver("spec", r), "agent")
            self.assertEqual(frontier.pm.lane_driver("pm", r), "human")


class DroppedPapers(unittest.TestCase):
    """a step checked after its gate dropped the papers is N/A, not a failure."""

    def test_a_step_after_a_passed_gate_is_not_applicable(self):
        from prayog.commands import check
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            meta = repo(root, "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n', f"docs/prd/{ID}.md": PRD})
            repo(root, "tst-api", {"README.md": "x"})
            r = check.check("run-readiness", ID, meta)
            self.assertEqual(r["verdict"], "N/A", r)
            self.assertIn("dropped at the prd gate", r["next"][0])


class LaneBranch(unittest.TestCase):
    """A lane step is never claimed on the integration branch: its papers go to their own pull request."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta = repo(root, "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n', f"docs/prd/{ID}.md": PRD})
        repo(root, "tst-api", {"README.md": "api\n"})
        from prayog.commands import claim
        self.claim = claim

    def tearDown(self):
        self.tmp.cleanup()

    def test_branches_per_lane(self):
        lb = self.claim.lane_branch
        self.assertEqual(lb("map-impact", ID, "initiative"), f"initiative/{ID}-solution")
        self.assertEqual(lb("plan-build", ID, "initiative"), f"initiative/{ID}-plan")
        self.assertEqual(lb("write-contract", ID, "initiative", "CTR-01"), f"initiative/{ID}-contract-CTR-01")
        self.assertEqual(lb("write-spec", ID, "initiative"), f"initiative/{ID}")
        self.assertIsNone(lb("build-task", ID, "initiative"))

    def test_claim_on_develop_is_refused_naming_the_branch(self):
        import contextlib, io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.claim.main(["prayog claim", "map-impact", "--repo", str(self.meta)])
        self.assertEqual(rc, 1)
        self.assertIn(f"git switch -c initiative/{ID}-solution", out.getvalue())
        git(self.meta, "switch", "-q", "-c", f"initiative/{ID}-solution")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.claim.main(["prayog claim", "map-impact", "--repo", str(self.meta)]), 0)

    def test_claim_on_a_branch_of_its_own_making_is_refused(self):
        """An agent once grounded on initiative/<id>-CTR-02, a branch no lane names, and claimed under that id."""
        import contextlib, io
        git(self.meta, "switch", "-q", "-c", f"initiative/{ID}-CTR-02")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.claim.main(["prayog claim", "map-impact", ID, "--repo", str(self.meta)])
        self.assertEqual(rc, 1)
        self.assertIn(f"initiative/{ID}-solution", out.getvalue())

    def test_an_item_id_is_what_the_id_formats_write(self):
        from prayog import manifest as pm
        self.assertIsNone(pm.item_from_branch(f"initiative/{ID}-CTR-02"))
        self.assertEqual(pm.item_from_branch(f"initiative/{ID}-contract-CTR-02"), ID)


class InFlight(unittest.TestCase):
    def test_a_paper_on_its_lane_branch_shows_as_in_progress_there(self):
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n', f"docs/prd/{ID}.md": PRD})
            repo(Path(d), "tst-api", {"README.md": "x"})
            repo(Path(d), "tst-web", {"README.md": "x"})
            git(meta, "switch", "-q", "-c", f"initiative/{ID}-solution")
            (meta / "docs/impact").mkdir()
            (meta / f"docs/impact/{ID}.md").write_text("x")
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "impact")
            git(meta, "switch", "-q", "develop")
            box = frontier.render(frontier.Frontier(meta, ID).run())
            self.assertIn("- Elsewhere: /map-impact", box)
            self.assertIn(f"git switch initiative/{ID}-solution", box)


class ContractClaims(unittest.TestCase):
    def test_two_contracts_in_one_repo_are_two_claims(self):
        from prayog.commands import claim
        with tempfile.TemporaryDirectory() as d:
            r = repo(Path(d), "tst-api", {"README.md": "x"})
            self.assertTrue(claim.claim(r, ID, "write-contract", "CTR-02")[0])
            git(r, "config", "user.name", "someone-else")
            self.assertTrue(claim.claim(r, ID, "write-contract", "CTR-03")[0])
            self.assertFalse(claim.claim(r, ID, "write-contract", "CTR-02")[0])


class ContractFiles(unittest.TestCase):
    def test_a_contract_version_belongs_to_the_item_its_manifest_names(self):
        from prayog import manifest as pm
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for c, item in (("CTR-01", ID), ("CTR-02", "INIT-TST-009")):
                p = r / "contracts" / f"{item}-{c}" / "v1" / "contract.md"
                p.parent.mkdir(parents=True)
                p.write_text(f'# x\n\n## manifest\n\n```json\n{{"item": "{item}", "contract": "{c}"}}\n```\n')
            self.assertEqual(pm.artifact_files("contract", ID, r), [f"contracts/{ID}-CTR-01/v1/contract.md"])


class ReviewLoop(unittest.TestCase):
    """A review that does not pass sends the work back; the gate is never offered on a failed review."""
    def test_findings_send_the_work_back_and_a_revision_asks_for_a_re_review(self):
        import os
        import time
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.iid, f.entries = ID, [{"step": "write-contract", "repo": "r", "instance": "i", "state": "done"}]
        f.c = frontier.pm.contract()
        with tempfile.TemporaryDirectory() as d:
            work, review = Path(d) / "contract.md", Path(d) / "review.md"
            work.write_text("x")
            review.write_text('## manifest\n\n```json\n{"round": 1, "handoff": {"outcome": "findings", '
                              '"next": "write-contract"}}\n```\n')
            os.utime(work, (time.time() - 60, time.time() - 60))
            from prayog.commands import check
            real = check.handoff_path
            check.handoff_path = lambda n, *a, **k: (review if n == "review-contract" else work, [], None)
            try:
                got = f.review_sent_back("review-contract", Path(d), {}, {"repo": "r", "instance": "i"})
                self.assertEqual(got["state"], "waiting")
                self.assertEqual(f.entries[0]["state"], "runnable")
                os.utime(work, None)
                f.entries[0]["state"] = "done"
                self.assertEqual(f.review_sent_back("review-contract", Path(d), {},
                                                    {"repo": "r", "instance": "i"})["state"], "runnable")
            finally:
                check.handoff_path = real


class ReviewLoopStage(unittest.TestCase):
    def test_the_next_round_is_counted_within_the_stage(self):
        """A staged judge sent back: NEXT names the round within its stage against the cap, not the log's round."""
        import os
        import time
        node, stage = "review-solution", "candidate-2"
        author = frontier.pm.outcome_target(node, "findings", stage)
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.iid, f.entries = ID, [{"step": author, "repo": "r", "instance": "i", "state": "done"}]
        f.c = frontier.pm.contract()
        hist = [{"round": r, "stage": "candidate-1", "outcome": "findings", "failed": []} for r in range(1, 6)]
        with tempfile.TemporaryDirectory() as d:
            work, review = Path(d) / "solution.md", Path(d) / "review.md"
            review.write_text('## manifest\n\n```json\n' + json.dumps(
                {"round": 6, "stage": stage, "history": hist, "handoff": {"outcome": "findings"}}) + '\n```\n')
            os.utime(review, (time.time() - 60, time.time() - 60))
            work.write_text("revised")
            from prayog.commands import check
            real = check.handoff_path
            check.handoff_path = lambda n, *a, **k: (review if n == node else work, [], None)
            try:
                got = f.review_sent_back(node, Path(d), {}, {"repo": "r", "instance": "i", "stage": stage})
            finally:
                check.handoff_path = real
        self.assertEqual(got["state"], "runnable")
        self.assertIn(f"round 2 of {frontier.pm.loop_cap(node)}", got["reason"])


class ReshapeRoute(unittest.TestCase):
    """walk 1 (F86): candidate 1's judge ended reshape while its packet held facts the owner brings; the packet
    made /resolve-decisions "reached", so the stage read as done and NEXT named /write-prd-red. A reshape goes to
    /write-outline; once the outline is revised, candidate 1's author revises before the judge runs again."""

    def frontier(self, d: Path, report: Path, papers: dict) -> frontier.Frontier:
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.iid, f.kind, f.c = ID, "initiative", frontier.pm.contract()
        f._reached = {d.name: ["write-outline", "write-prd@candidate-1", "run-readiness@candidate-1",
                               "resolve-decisions"]}
        f.entries = [{"step": s, "repo": "r", "instance": "i", "state": "done"} for s in papers]
        return f

    def test_a_reshape_is_not_done_by_a_reached_packet_and_goes_upstream_then_to_the_author(self):
        import os
        import time
        node, stage = "run-readiness", "candidate-1"
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            report = d / "report.md"
            report.write_text('## manifest\n\n```json\n' + json.dumps(
                {"round": 1, "stage": stage, "handoff": {"outcome": "reshape"}}) + '\n```\n')
            papers = {"write-outline": d / "outline.md", "write-prd": d / "1.md"}
            old = time.time() - 120
            for p in papers.values():
                p.write_text("x")
                os.utime(p, (old, old))
            from prayog.commands import check
            real = check.handoff_path
            check.handoff_path = lambda n, *a, **k: (report if n == node else papers.get(n), [], None)
            try:
                f = self.frontier(d, report, papers)
                block = next(b for b in f.blocks if frontier.graph.node_name(b) == f"{node}@{stage}")
                self.assertIsNone(f.stage_state(block, d))   # judged on its own paper: it sent the work back
                e = {"repo": "r", "instance": "i", "stage": stage}
                self.assertEqual(f.review_sent_back(node, d, {}, e)["state"], "waiting")
                self.assertEqual([x["step"] for x in f.entries if x["state"] == "runnable"], ["write-outline"])
                os.utime(papers["write-outline"], None)   # the outline is amended
                f = self.frontier(d, report, papers)
                self.assertEqual(f.review_sent_back(node, d, {}, e)["state"], "waiting")
                self.assertEqual([x["step"] for x in f.entries if x["state"] == "runnable"], ["write-prd"])
                later = time.time() + 60
                os.utime(papers["write-prd"], (later, later))   # candidate 1 revised against it
                f = self.frontier(d, report, papers)
                self.assertEqual(f.review_sent_back(node, d, {}, e)["state"], "runnable")
            finally:
                check.handoff_path = real


class Stages(unittest.TestCase):
    """State per skill@stage: a staged node is done once a node after it is reached; a node the step before it
    handed past is skipped; a skill's later stage not yet reached is its next run."""

    def copy(self, d: Path, fixture: str, outcome: str | None = None) -> Path:
        import re
        fx = Path(__file__).resolve().parent.parent / fixture
        meta = repo(d, "fx-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
        for f in fx.rglob("*.md"):
            (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
            (meta / f.relative_to(fx)).write_text(f.read_text())
        if outcome:  # the judge's latest round sends the work back
            rep = meta / "docs" / "readiness" / "INIT-FX-030" / "report.md"
            rep.write_text(re.sub(r'("outcome": )"pass"', rf'\1"{outcome}"', rep.read_text(), count=1))
        git(meta, "add", "-A")
        git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "papers")
        return meta

    def states(self, meta: Path) -> dict:
        f = frontier.Frontier(meta, "INIT-FX-030", "initiative")
        f._reached = {}
        return {frontier.graph.node_name(b): f.stage_state(b, meta) for b in f.blocks}

    def test_candidate_one_is_done_once_the_rival_is_judged_however_the_rival_fares(self):
        from prayog.commands import check
        with tempfile.TemporaryDirectory() as d:
            meta = self.copy(Path(d), "tests/fixtures/readiness/good-candidate-2", outcome="findings")
            self.assertEqual(check.reached_nodes("initiative", "INIT-FX-030", meta)[-1], "run-readiness@candidate-2")
            st = self.states(meta)
            for done in ("write-prd@candidate-1", "run-readiness@candidate-1"):  # never re-checked on the latest
                self.assertEqual(st[done], ("done", ""), done)
            self.assertIsNone(st["run-readiness@candidate-2"])  # judged on its own paper
            self.assertEqual(st["write-prd@promote"], ("runnable", ""))

    def test_no_rival_skips_the_rivals_readiness(self):
        with tempfile.TemporaryDirectory() as d:
            meta = self.copy(Path(d), "evals/planted/review/base")
            st = self.states(meta)
            self.assertEqual(st["run-readiness@candidate-2"][0], "skipped")
            self.assertIn("no-rival to /evaluate-prd", st["run-readiness@candidate-2"][1])
            self.assertEqual(st["run-readiness@candidate-1"], ("done", ""))

    def test_the_loop_and_its_round_in_its_stage_survive_while_another_step_is_next(self):
        with tempfile.TemporaryDirectory() as d:  # no outline: the walk is at /write-outline, the judge waits
            meta = self.copy(Path(d), "tests/fixtures/readiness/good-candidate-2", outcome="findings")
            fr = frontier.Frontier(meta, "INIT-FX-030", "initiative").run()
            lp = next(x for x in fr["loops"] if x["node"] == "run-readiness")
            self.assertEqual((lp["stage"], lp["round"], lp["author"]), ("candidate-2", 1, "write-prd-red"))
            self.assertIn(f"- Loop: /write-prd-red ↔ /run-readiness candidate-2, round 1 of {lp['cap']} → findings.",
                          frontier.render(fr))
            (Path(d) / "passed").mkdir()  # the rival's round passed: the pair reads as done, with its rounds
            meta2 = self.copy(Path(d) / "passed", "tests/fixtures/readiness/good-candidate-2")
            box = frontier.render(frontier.Frontier(meta2, "INIT-FX-030", "initiative").run())
            self.assertIn("/write-prd-red ↔ /run-readiness candidate-2 (1 round)", box)


class PacketAfterPromote(unittest.TestCase):
    """Rule R5: readiness collects its packet entries through the loops; the owner resolves them at
    /resolve-decisions after promote, never mid-loop (walk 216, C49)."""

    def walk(self, d: Path, fixture: str, outcome: str | None = None, drop: tuple = ()) -> str:
        import re
        fx = Path(__file__).resolve().parent
        extra = {"docs/readiness/INIT-FX-030/decisions.md":
                 fx / "fixtures/readiness/good-owner-packet/docs/readiness/INIT-FX-030/decisions.md",
                 "docs/outline/INIT-FX-030.md": fx / "fixtures/walk/post-promote/docs/outline/INIT-FX-030.md",
                 "docs/intake/INIT-FX-030.md": fx / "fixtures/walk/post-promote/docs/intake/INIT-FX-030.md"}
        meta = repo(d, "fx-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
        git(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
        for f in (fx.parent / fixture).rglob("*.md"):
            (meta / f.relative_to(fx.parent / fixture)).parent.mkdir(parents=True, exist_ok=True)
            (meta / f.relative_to(fx.parent / fixture)).write_text(f.read_text())
        for rel in drop:  # back to an earlier stage: the papers the later steps wrote are not there yet
            (meta / rel).unlink()
        if outcome:  # the judge's round sends the work back: the loop runs
            rep = meta / "docs" / "readiness" / "INIT-FX-030" / "report.md"
            text = re.sub(r'("outcome": )"pass"', rf'\1"{outcome}"', rep.read_text(), count=1)
            rep.write_text(text.replace('"action": "handover"', '"action": "revise"', 1))
        for rel, src in extra.items():
            if not (meta / rel).is_file():
                (meta / rel).parent.mkdir(parents=True, exist_ok=True)
                (meta / rel).write_text(src.read_text())
        self.assertIn("- status: awaiting-owner", (meta / "docs/readiness/INIT-FX-030/decisions.md").read_text())
        git(meta, "add", "-A")
        git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "packet")
        return frontier.render(frontier.Frontier(meta, "INIT-FX-030", "initiative").run())

    def test_an_awaiting_owner_packet_mid_loop_never_sends_the_person_to_resolve(self):
        before_promote = ("docs/prd/INIT-FX-030.md", "docs/prd/INIT-FX-030/2.md",
                          "docs/readiness/INIT-FX-030/evaluation.md")
        for fixture, drop, pair in (("evals/planted/review/base", before_promote, ("/write-prd", "candidate-1")),
                                    ("tests/fixtures/readiness/good-owner-packet", (), ("/write-prd-red", "candidate-2"))):
            with self.subTest(fixture), tempfile.TemporaryDirectory() as d:
                box = self.walk(Path(d), fixture, outcome="findings", drop=drop)
                author, stage = pair
                self.assertIn(f"- Loop: {author} ↔ /run-readiness {stage}, round 1", box)
                run = next(line for line in box.splitlines() if line.startswith("- Run "))
                self.assertTrue(run.startswith((f"- Run {author} INIT-FX-030", "- Run /run-readiness INIT-FX-030")),
                                run)  # the loop's own step: its author or its judge
                self.assertNotIn("Run /resolve-decisions", box)
                self.assertNotIn("the owner decides", box)

    def test_after_promote_the_packet_is_resolved_at_resolve_decisions(self):
        with tempfile.TemporaryDirectory() as d:
            box = self.walk(Path(d), "evals/planted/review/base")
            self.assertIn("- Run /resolve-decisions INIT-FX-030", box)


class JudgeReasons(unittest.TestCase):
    """A revise names what the judge found — its critical rows first — not only the author's own lint (C41)."""

    def test_a_revised_paper_that_still_fails_its_check_carries_the_judges_critical_rows(self):
        import os
        import time
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.iid, f.c = ID, frontier.pm.contract()
        f.entries = [{"step": "write-prd", "repo": "r", "instance": None, "state": "runnable",
                      "reason": "revise — answer-unfolded: Q15"}]
        with tempfile.TemporaryDirectory() as d:
            work, report = Path(d) / "1.md", Path(d) / "report.md"
            report.write_text('## manifest\n\n```json\n{"round": 1, "stage": "candidate-1", "handoff": {"outcome": '
                              '"findings"}, "candidates": [{"n": 1, "rows": {"H1": {"verdict": "FAIL", "severity": '
                              '"critical", "quote": "counted_by names no actor"}, "R2": {"verdict": "PASS"}}}], '
                              '"recommend": {"reasons": [{"id": "1", "text": "H1 fails on candidate 1"}]}}\n```\n')
            work.write_text("x")
            os.utime(report, (time.time() - 60, time.time() - 60))  # the PRD was revised after the round
            from prayog.commands import check
            real = check.handoff_path
            check.handoff_path = lambda n, *a, **k: (report if n == "run-readiness" else work, [], None)
            try:
                got = f.review_sent_back("run-readiness", Path(d), {}, {"repo": "r", "instance": None,
                                                                        "stage": "candidate-1"})
            finally:
                check.handoff_path = real
            self.assertEqual(got["state"], "waiting")  # the judge waits for a paper that passes its own check
            why = f.entries[0]["reason"]
            self.assertIn("answer-unfolded: Q15", why)
            self.assertIn("candidate 1 H1 critical: counted_by names no actor", why)
            self.assertLess(why.index("H1 critical"), why.index("H1 fails on candidate 1"))


class GateSignedWithoutAnAdr(unittest.TestCase):
    def test_an_optional_repo_level_artifact_does_not_keep_a_gate_open(self):
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n', f"docs/prd/{ID}.md": PRD})
            api = repo(Path(d), "tst-api", {f"docs/spec/{ID}/spec.md": "x", f"docs/spec/{ID}/manifest.yaml": "x",
                                             f"docs/spec/{ID}/test-cases.md": "x"})
            f = frontier.Frontier(meta, ID)
            f.run()
            self.assertTrue(f.signed_on("spec", api, {}))  # no ADR in the repo, the spec gate's papers are there


class BuildFollowsThePlan(unittest.TestCase):
    """A wave that needs a library waits for the provider's wave; without a signed plan (merged on the
    solution-design repo's integration branch) nothing waits."""
    def test_a_library_need_waits_for_its_provider_wave(self):
        import json as _j
        with tempfile.TemporaryDirectory() as d:
            sol = {"contracts": [{"id": "CTR-01", "version": 1, "type": "library"}]}
            plan = {"covers": ["tst-common", "tst-api"], "order": [{"repo": "tst-common", "wave": 1},
                                                                   {"repo": "tst-api", "wave": 1}]}
            facts = {"branches": {"integration": "develop"}, "repos": {"tst-meta": {"role": "meta"}, "tst-design": {"role": "solution-design"}}}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": _j.dumps(facts), f"docs/prd/{ID}.md": PRD})
            design = repo(Path(d), "tst-design", {
                f"docs/solution/{ID}.md": f"# s\n\n## manifest\n\n```json\n{_j.dumps(sol)}\n```\n",
                f"docs/plan/{ID}.md": f"# p\n\n## manifest\n\n```json\n{_j.dumps(plan)}\n```\n"})
            spec = lambda w: {f"docs/spec/{ID}/manifest.yaml": _j.dumps({"work": [w]})}
            repo(Path(d), "tst-common", spec({"wave": 1, "provides": ["CTR-01@v1"], "tasks": [{"id": "TSK-W1-01"}]}))
            api = repo(Path(d), "tst-api", spec({"wave": 1, "needs": ["CTR-01@v1"], "tasks": [{"id": "TSK-W1-01"}]}))
            f = frontier.Frontier(meta, ID)
            f.run()
            self.assertEqual(len(f.plan_waits(api, 1)), 1)
            self.assertIn("tst-common W1", f.plan_waits(api, 1)[0])
            self.assertNotIn(design, f.p.services)                   # never a service instance
            git(design, "branch", f"initiative/{ID}-plan")   # the plan only on its lane branch: not signed
            git(design, "rm", "-q", f"docs/plan/{ID}.md")
            git(design, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "unsigned")
            git(design, "checkout", "-q", f"initiative/{ID}-plan")   # the working tree holds it; develop does not
            self.assertEqual(f.plan_waits(api, 1), [])


class TheDesignRepoIsNoService(unittest.TestCase):
    """The solution-design repo is never a service instance and never counts toward the services: a programme of
    meta, design and one service has one service, so services_gt_1 is false; design nodes run in the design repo."""

    def test_the_design_repo_never_counts_as_a_service(self):
        import json as _j
        facts = {"branches": {"integration": "develop"}, "repos": {"tst-meta": {"role": "meta"}, "tst-design": {"role": "solution-design"},
                           "tst-api": {"role": "service"}, "tst-web": {"role": "frontend"}}}
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp).resolve()
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": _j.dumps(facts), f"docs/prd/{ID}.md": PRD})
            design = repo(Path(d), "tst-design", {})
            api = repo(Path(d), "tst-api", {})
            web = repo(Path(d), "tst-web", {})
            f = frontier.Frontier(meta, ID, "initiative")
            self.assertEqual(f.p.services, [api, web])                 # an app role of any kind is a service
            self.assertEqual(pm.service_repos(meta), {"tst-api", "tst-web"})
            self.assertEqual(f.p.role(design), "solution-design")
            for node in ("map-impact", "write-solution", "solution", "plan-build", "plan"):
                self.assertEqual(f.repos_for(node, {}), [design], node)
            self.assertEqual(f.repos_for("write-prd", {}), [meta])
            self.assertEqual(f.repos_for("closure", {}), [meta, design])
            (Path(d) / "tst-web" / ".git").rename(Path(d) / "tst-web" / ".git-off")
            f = frontier.Frontier(meta, ID, "initiative")
            self.assertEqual(f.p.service_names(), ["tst-api", "tst-web"])
            facts["repos"].pop("tst-web")
            (meta / ".prayog" / "programme.json").write_text(_j.dumps(facts))
            self.assertFalse(frontier.Frontier(meta, ID, "initiative").cond("programme.services_gt_1"))


class WaitingOnSetup(unittest.TestCase):
    """A repo the plan names that the setup has not created yet: build waits on the setup, naming what to set up,
    and continues once the repo is live and cloned."""

    def test_build_waits_on_the_setup_then_continues(self):
        import json as _j
        facts = {"branches": {"integration": "develop"}, "repos": {"tst-meta": {"role": "meta", "status": "live"},
                           "tst-new": {"role": "service", "stack": "python-backend", "status": "planned"}}}
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": _j.dumps(facts),
                                               ".prayog/service-catalog-tst.yaml": "services:\n  tst-new: {owner: backend-devs}\n"})
            block = {"id": "build", "from": "plan.covers", "of": "repo", "body": []}

            def entries(f):
                f.instances = lambda _src: [("tst-new", {"repo": "tst-new"}), ("tst-gone", {"repo": "tst-gone"})]
                f.entries = []
                f.parallel_from(block, {})
                return {e["instance"]: e for e in f.entries if e.get("instance")}

            got = entries(frontier.Frontier(meta, ID))
            self.assertEqual(got["tst-new"]["code"], "waiting-on-setup")
            self.assertEqual(got["tst-new"]["setup"], {"repo": "tst-new", "status": "planned", "role": "service",
                                                       "stack": "python-backend", "team": "backend-devs"})
            self.assertIn("role service, stack python-backend, team backend-devs", got["tst-new"]["reason"])
            self.assertEqual(got["tst-gone"]["setup"]["status"], "missing")  # named, but not in the setup yet

            facts["repos"]["tst-new"]["status"] = "live"  # the setup created it
            (meta / ".prayog" / "programme.json").write_text(_j.dumps(facts))
            self.assertEqual(entries(frontier.Frontier(meta, ID))["tst-new"]["reason"], "clone tst-new beside the meta repo")
            repo(Path(d), "tst-new", {"README.md": "x"})
            self.assertNotIn("tst-new", entries(frontier.Frontier(meta, ID)))


class Uncommitted(unittest.TestCase):
    def test_uncommitted_papers_are_not_done(self):
        from prayog import manifest as pm
        with tempfile.TemporaryDirectory() as d:
            r = repo(Path(d), "tst-api", {"docs/a.md": "x"})
            self.assertFalse(pm.uncommitted(r / "docs" / "a.md"))
            (r / "docs" / "a.md").write_text("y")
            self.assertTrue(pm.uncommitted(r / "docs" / "a.md"))
            (r / "docs" / "b.md").write_text("new")
            self.assertTrue(pm.uncommitted(r / "docs" / "b.md"))


class WaitWording(unittest.TestCase):
    def test_a_wait_behind_a_fork_names_the_open_lane_not_the_fork(self):
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n', f"docs/prd/{ID}.md": PRD})
            repo(Path(d), "tst-api", {"README.md": "x"})
            repo(Path(d), "tst-web", {"README.md": "x"})
            fr = frontier.Frontier(meta, ID).run()
            reasons = {e.get("reason") for e in fr["entries"] if e["state"] == "waiting"}
            self.assertIn("after the solution lane", reasons)
            self.assertNotIn("after design", reasons)


class FreshItem(unittest.TestCase):
    def test_a_triaged_item_with_no_papers_yet_offers_the_outline(self):
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": '{"branches": {"integration": "develop"}}\n'})
            fr = frontier.Frontier(meta, ID, "initiative").run()
            runnable = [e.get("step") for e in fr["entries"] if e["state"] == "runnable"]
            self.assertEqual(runnable, ["write-outline"])



class ProgrammeFacts(unittest.TestCase):
    """The frontier reads the programme from .prayog/programme.json and the delivery file, nothing of the setup's."""

    def test_service_repos_come_from_programme_json_and_the_ux_lane_from_the_delivery_file(self):
        import json
        facts = {"branches": {"integration": "develop"}, "repos": {
            "tst-meta": {"role": "meta", "status": "live"}, "tst-api": {"role": "service", "status": "live"},
            "tst-web": {"role": "service", "status": "planned"}, "tst-old": {"role": "service", "status": "archived"}}}
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": json.dumps(facts)})
            repo(Path(d), "tst-api", {})
            fr = frontier.Frontier(meta, ID, "initiative")
            self.assertEqual(fr.p.service_names(), ["tst-api", "tst-web"])
            self.assertTrue(fr.cond("programme.services_gt_1"))
            self.assertFalse(fr.cond("lanes.ux.enabled"))
            (meta / ".prayog" / "delivery-tst.yaml").write_text("ux_lane: true\n")
            self.assertTrue(frontier.Frontier(meta, ID, "initiative").cond("lanes.ux.enabled"))

    def test_the_meta_repo_is_the_one_holding_programme_json_whatever_its_name(self):
        """#22: no `*-meta` naming rule — a repo named like a meta without programme.json is a sibling."""
        import json
        facts = {"branches": {"integration": "develop"}, "repos": {"hub": {"role": "meta", "status": "live"}, "tst-api": {"role": "service", "status": "live"}}}
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "hub", {".prayog/programme.json": json.dumps(facts)})
            repo(Path(d), "tst-meta", {})
            fr = frontier.Frontier(meta, ID, "initiative")
            self.assertEqual(fr.p.meta, meta.resolve())
            from prayog import manifest as pm
            self.assertEqual(pm.meta_name(Path(d) / "tst-meta"), "hub")


if __name__ == "__main__":
    unittest.main()
