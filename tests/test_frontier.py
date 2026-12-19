"""The frontier: state from files and branch tips, done-by-a-later-gate, inference, the next steps."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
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


class Programme(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta = repo(root, "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD})
        self.api = repo(root, "tst-api", {"README.md": "api\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def test_prd_on_develop_means_the_pm_lane_is_done(self):
        fr = frontier.Frontier(self.meta, ID).run()
        done = {e.get("step") or e.get("gate") for e in fr["entries"] if e["state"] == "done"}
        self.assertTrue({"triage-item", "write-outline", "write-prd", "run-readiness", "prd"} <= done, done)
        nxt = [e for e in fr["entries"] if e["state"] == "runnable"]
        self.assertEqual([(e["step"], e["repo"]) for e in nxt], [("ground-prd", "tst-api")])

    def test_waiting_entries_name_what_they_wait_for(self):
        fr = frontier.Frontier(self.meta, ID).run()
        waits = [e for e in fr["entries"] if e["state"] == "waiting"]
        self.assertTrue(waits and all(e["reason"].startswith("after ") for e in waits))

    def test_next_steps_are_plain_lines_naming_the_repo(self):
        box = frontier.render(frontier.Frontier(self.meta, ID).run())
        self.assertIn(f"- Run /ground-prd {ID} in tst-api", box)
        self.assertTrue(box.startswith(f"Next for {ID} (initiative) — spec lane:"), box)
        self.assertIn("- Pending in the spec lane: /ground-prd, /write-spec, /write-tests, /review-spec, /open-pr, "
                      "/sign-gate spec.", box)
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
        git(self.api, "config", f"prayog.claim.{ID}.ground-prd", "nikd10x")
        e = [x for x in frontier.Frontier(self.meta, ID).run()["entries"] if x.get("step") == "ground-prd"][0]
        self.assertEqual((e["state"], e["by"]), ("taken", "nikd10x"))

    def test_a_taken_step_says_how_to_free_a_stale_claim(self):
        git(self.api, "config", f"prayog.claim.{ID}.ground-prd", "claude-code for lena")
        box = frontier.render(frontier.Frontier(self.meta, ID).run())
        self.assertIn(f"prayog claim ground-prd {ID} --release", box)


class AdvisoryGate(unittest.TestCase):
    """The outline gate is advisory (blocking: false): the decider may sign it, and the walk never waits for it."""

    def test_write_prd_runs_while_the_outline_gate_is_unsigned(self):
        fx = Path(__file__).resolve().parent / "fixtures" / "outline"
        with tempfile.TemporaryDirectory() as d:
            files = {str(p.relative_to(fx)).replace("outline/", "docs/outline/", 1): p.read_text()
                     for p in fx.rglob("INIT-FX-010*") if p.is_file()}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n"})
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-010")  # the outline is on its work branch, unsigned
            for rel, text in files.items():
                (meta / rel).parent.mkdir(parents=True, exist_ok=True)
                (meta / rel).write_text(text)
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "outline")
            fr = frontier.Frontier(meta, "INIT-FX-010", "initiative").run()
            by = {(e.get("step") or e.get("gate")): e for e in fr["entries"]}
            self.assertEqual(by["write-outline"]["state"], "done", by["write-outline"])
            self.assertTrue(by["outline"].get("optional"), by["outline"])
            self.assertEqual(by["write-prd"]["state"], "runnable", by.get("write-prd"))

    def test_a_written_uncommitted_outline_says_commit_then_names_write_prd(self):
        """A step whose paper passes but is not committed is finished, not re-run: the next steps say commit
        first, then the step after it — never the finished step again."""
        fx = Path(__file__).resolve().parent / "fixtures" / "outline"
        with tempfile.TemporaryDirectory() as d:
            files = {str(p.relative_to(fx)).replace("outline/", "docs/outline/", 1): p.read_text()
                     for p in fx.rglob("INIT-FX-010*") if p.is_file()}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n"})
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
            self.assertIn("- Optional: outline gate", box)
            self.assertNotIn("Run /write-outline", box)


    def test_papers_written_on_the_integration_branch_are_flagged_and_the_commit_names_the_work_branch(self):
        """Walk papers live on the work branch and reach the integration branch through a gate: written on
        develop, the check warns (on-integration) and the commit line names the work branch."""
        from prayog.commands import check
        fx = Path(__file__).resolve().parent / "fixtures" / "outline"
        with tempfile.TemporaryDirectory() as d:
            files = {str(p.relative_to(fx)).replace("outline/", "docs/outline/", 1): p.read_text()
                     for p in fx.rglob("INIT-FX-010*") if p.is_file()}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n"})  # on develop
            for rel, text in files.items():
                (meta / rel).parent.mkdir(parents=True, exist_ok=True)
                (meta / rel).write_text(text)
            r = check.check("write-outline", "INIT-FX-010", meta, "initiative")
            self.assertTrue(any("on-integration" in str(w) for w in r.get("warnings") or []), r.get("warnings"))
            box = frontier.render(frontier.Frontier(meta, "INIT-FX-010", "initiative").run())
            self.assertIn("on the work branch initiative/INIT-FX-010", box)


class ReadinessPassPromotes(unittest.TestCase):
    """Readiness passing hands the candidate back to /write-prd promote: the prd gate waits for the live PRD."""

    def test_promote_runs_before_the_prd_gate(self):
        fx = Path(__file__).resolve().parent / "fixtures" / "readiness" / "good-promote"
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "fx-meta", {".prayog/programme.json": "{}\n"})  # the report read fx-meta
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
            for f in fx.rglob("*.md"):
                (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
                (meta / f.relative_to(fx)).write_text(f.read_text())
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "candidates and readiness")
            f = frontier.Frontier(meta, "INIT-FX-030", "initiative")
            real = f.step_state  # the outline and the readiness check are done here; only the handoff matters
            f.step_state = lambda node, *a: ("done", "") if node in ("write-outline", "run-readiness") else real(node, *a)
            fr = f.run()
            by = {(e.get("step") or e.get("gate")): e for e in fr["entries"]}
            self.assertEqual((by["write-prd"]["state"], by["write-prd"].get("command")), ("runnable", "/write-prd promote"))
            self.assertNotEqual(by.get("prd", {}).get("state"), "runnable", by.get("prd"))


class ReadinessPassDraftsRival(unittest.TestCase):
    """Readiness passing a lone candidate recommends the red team's rival: /write-prd drafts candidate 2, never
    promote; once candidate 2 exists, readiness judges it."""

    def run_frontier(self, d, with_rival: bool):
        fx = Path(__file__).resolve().parent / "fixtures" / "readiness" / "good-fold"
        meta = repo(Path(d), "fx-meta", {".prayog/programme.json": "{}\n"})
        git(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
        for f in fx.rglob("*.md"):
            (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
            (meta / f.relative_to(fx)).write_text(f.read_text())
        if with_rival:
            c = meta / "docs" / "prd" / "INIT-FX-030"
            (c / "2.md").write_text((c / "1.md").read_text())
        git(meta, "add", "-A")
        git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "candidate and readiness")
        f = frontier.Frontier(meta, "INIT-FX-030", "initiative")
        real = f.step_state
        f.step_state = lambda node, *a: ("done", "") if node in ("write-outline", "run-readiness") else real(node, *a)
        fr = self.fr = f.run()
        return {(e.get("step") or e.get("gate")): e for e in fr["entries"]}

    def test_a_pass_that_drafts_the_rival_is_still_the_loop(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_frontier(d, with_rival=False)
            box = frontier.render(self.fr)
            self.assertIn("- Loop: /write-prd ↔ /run-readiness, round", box)
            self.assertIn("round so far", box.split("- Done in the pm lane: ")[1])  # the rounds, kept while it runs
            self.assertIn("/write-prd promote", box.split("- Pending in the pm lane: ")[1])
            self.assertNotIn("a new chat", box.split("- Run /write-prd")[1].splitlines()[0])  # the author is no judge

    def test_a_judge_runs_in_a_new_chat(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_frontier(d, with_rival=True)
            box = frontier.render(self.fr)
            self.assertIn("- Run /run-readiness INIT-FX-030 in fx-meta (a new chat or a sub-agent given only the "
                          "files)", box)

    def test_a_lone_ready_candidate_drafts_the_rival_not_promote(self):
        with tempfile.TemporaryDirectory() as d:
            by = self.run_frontier(d, with_rival=False)
            self.assertEqual((by["write-prd"]["state"], by["write-prd"].get("command")), ("runnable", "/write-prd"))
            self.assertIn("drafts candidate 2", by["write-prd"]["reason"])

    def test_once_the_rival_exists_readiness_judges_it(self):
        with tempfile.TemporaryDirectory() as d:
            by = self.run_frontier(d, with_rival=True)
            self.assertEqual(by["run-readiness"]["state"], "runnable", by["run-readiness"])
            self.assertIn("judge candidate 2", by["run-readiness"]["reason"])


class AfterPromote(unittest.TestCase):
    """Promote drops the outline and the candidates before any gate: the steps that wrote them stay done, and
    readiness that passed and was handed on is done though the papers it read are gone."""

    def test_the_pm_lane_is_done_up_to_the_prd_gate(self):
        fx = Path(__file__).resolve().parent / "fixtures" / "walk" / "post-promote"
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "fx-meta", {".prayog/programme.json": "{}\n"})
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
            self.assertIn("- Pending in the pm lane: /open-pr, /sign-gate prd.", box)
            self.assertIn("/resolve-decisions.", box)
            # once the pull request is open, the gate is the step: named by its command
            from unittest import mock
            with mock.patch.object(frontier.pm, "open_pr", return_value=(7, "")):
                git(meta, "remote", "add", "origin", "https://example.invalid/fx-meta.git")
                box = frontier.render(frontier.Frontier(meta, "INIT-FX-030", "initiative").run())
            self.assertIn("- Run /sign-gate prd INIT-FX-030 in fx-meta (signed by intent-decider).", box)
            self.assertIn("- Pending in the pm lane: /sign-gate prd.", box)
            self.assertNotIn("Run /open-pr", box)


class LanePlan(unittest.TestCase):
    """Pending comes from the contract: the lane's steps through its gate, with the steps reached only through
    outcomes — promote, the gate's review, the gate's pull request (every gate an open_pr action leads to)."""

    def plan(self):
        from types import SimpleNamespace
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.c, f.iid, f.kind, f.entries = frontier.pm.contract(), ID, "initiative", []
        f.graph = f.c["kind_graphs"]["initiative"]
        f.p = SimpleNamespace(repo=None, meta=None, services=[])
        return f, f.lane_plan()

    def test_the_pm_lane_runs_through_promote_review_and_pull_request(self):
        _, plan = self.plan()
        self.assertEqual(plan["pm"], ["/write-outline", "/write-prd", "/run-readiness", "/write-prd promote",
                                      "/resolve-decisions", "/open-pr", "/sign-gate prd"])

    def test_every_lane_gate_with_a_pull_request_opens_it_before_the_sign(self):
        f, plan = self.plan()
        for lane, gate in (("ux", "ux"), ("solution", "solution"), ("spec", "spec"), ("plan", "plan")):
            self.assertEqual(f.pr_node(gate), f"{gate}-pr-action")
            self.assertEqual(plan[lane][-2:], ["/open-pr", f"/sign-gate {gate}"], plan[lane])
        self.assertEqual(plan["ux"], ["/design-ux", "/review-ux", "/open-pr", "/sign-gate ux"])
        self.assertIsNone(f.pr_node("outline"))  # advisory, no pull request of its own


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


class AdvisoryOnlyRightAfter(unittest.TestCase):
    """An advisory gate is offered while its paper is the lane's latest, not on every later message."""

    def test_once_the_next_step_has_started_the_advisory_gate_is_not_offered(self):
        f = frontier.Frontier.__new__(frontier.Frontier)
        gate = {"state": "runnable", "type": "gate", "gate": "outline", "lane": "pm", "optional": True}
        fresh = {"state": "runnable", "type": "step", "step": "write-prd", "lane": "pm"}
        f.entries = [gate, fresh]
        self.assertFalse(f.advisory_passed(0, gate))   # right after the outline: offered
        f.entries = [gate, dict(fresh, reason="revise — …")]
        self.assertTrue(f.advisory_passed(0, gate))    # the candidate is being written
        f.entries = [gate, dict(fresh, state="done")]
        self.assertTrue(f.advisory_passed(0, gate))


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
                            {"state": "waiting", "type": "step", "name": "ground-prd", "lane": "spec"}]}

    def test_a_live_loop_says_its_pair_and_round(self):
        box = frontier.render(self.fr("findings"))
        self.assertIn("- Loop: /write-prd ↔ /run-readiness, round 3 of 5 → findings.", box)
        self.assertIn("- Pending in the pm lane: /write-prd, prd gate.", box)
        self.assertNotIn("ground-prd", box)   # beyond the lane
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
            meta = repo(Path(d), "fx-meta", {".prayog/programme.json": "{}\n"})
            git(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
            for f in fx.rglob("*.md"):
                (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
                (meta / f.relative_to(fx)).write_text(f.read_text())
            prd = meta / "docs" / "prd" / "INIT-FX-030.md"
            text = prd.read_text()
            m = re.search(r"```json\n(.*?)\n```", text, re.S)
            doc = json.loads(m.group(1))
            doc["assumptions"][0].update(status="open", confirm_by={"who": "orders-team", "stage": "prd-gate"})
            doc["assumptions"][0].pop("status_note", None)
            prd.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):])
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "promoted")
            fr = frontier.Frontier(meta, "INIT-FX-030", "initiative").run()
            write_prd = next(e for e in fr["entries"] if e.get("step") == "write-prd")
            self.assertNotEqual(write_prd["state"], "done", write_prd)
            self.assertIn("assumption-open-at-gate", write_prd["reason"])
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
            meta = repo(root, "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD})
            repo(root, "tst-api", {"README.md": "x"})
            r = check.check("run-readiness", ID, meta)
            self.assertEqual(r["verdict"], "N/A", r)
            self.assertIn("dropped at the prd gate", r["next"][0])


class LaneBranch(unittest.TestCase):
    """A lane step is never claimed on the integration branch: its papers go to their own pull request."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta = repo(root, "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD})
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
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD})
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


class GateSignedWithoutAnAdr(unittest.TestCase):
    def test_an_optional_repo_level_artifact_does_not_keep_a_gate_open(self):
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD})
            api = repo(Path(d), "tst-api", {f"docs/spec/{ID}/spec.md": "x", f"docs/spec/{ID}/manifest.yaml": "x",
                                             f"docs/spec/{ID}/test-cases.md": "x"})
            f = frontier.Frontier(meta, ID)
            f.run()
            self.assertTrue(f.signed_on("spec", api, {}))  # no ADR in the repo, the spec gate's papers are there


class BuildFollowsThePlan(unittest.TestCase):
    """A wave that needs a library waits for the provider's wave; without a plan nothing waits."""
    def test_a_library_need_waits_for_its_provider_wave(self):
        import json as _j
        with tempfile.TemporaryDirectory() as d:
            sol = {"contracts": [{"id": "CTR-01", "version": 1, "type": "library"}]}
            plan = {"covers": ["tst-common", "tst-api"], "order": [{"repo": "tst-common", "wave": 1},
                                                                   {"repo": "tst-api", "wave": 1}]}
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD,
                                               f"docs/solution/{ID}.md": f"# s\n\n## manifest\n\n```json\n{_j.dumps(sol)}\n```\n",
                                               f"docs/plan/{ID}.md": f"# p\n\n## manifest\n\n```json\n{_j.dumps(plan)}\n```\n"})
            spec = lambda w: {f"docs/spec/{ID}/manifest.yaml": _j.dumps({"work": [w]})}
            repo(Path(d), "tst-common", spec({"wave": 1, "provides": ["CTR-01@v1"], "tasks": [{"id": "TSK-W1-01"}]}))
            api = repo(Path(d), "tst-api", spec({"wave": 1, "needs": ["CTR-01@v1"], "tasks": [{"id": "TSK-W1-01"}]}))
            f = frontier.Frontier(meta, ID)
            f.run()
            self.assertEqual(len(f.plan_waits(api, 1)), 1)
            self.assertIn("tst-common W1", f.plan_waits(api, 1)[0])
            (meta / "docs" / "plan" / f"{ID}.md").unlink()
            self.assertEqual(f.plan_waits(api, 1), [])


class WaitingOnSetup(unittest.TestCase):
    """A repo the plan names that the setup has not created yet: build waits on the setup, naming what to set up,
    and continues once the repo is live and cloned."""

    def test_build_waits_on_the_setup_then_continues(self):
        import json as _j
        facts = {"repos": {"tst-meta": {"role": "meta", "status": "live"},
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
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n", f"docs/prd/{ID}.md": PRD})
            repo(Path(d), "tst-api", {"README.md": "x"})
            repo(Path(d), "tst-web", {"README.md": "x"})
            fr = frontier.Frontier(meta, ID).run()
            reasons = {e.get("reason") for e in fr["entries"] if e["state"] == "waiting"}
            self.assertIn("after the solution lane", reasons)
            self.assertNotIn("after design", reasons)


class FreshItem(unittest.TestCase):
    def test_a_triaged_item_with_no_papers_yet_offers_the_outline(self):
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "tst-meta", {".prayog/programme.json": "{}\n"})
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
        facts = {"repos": {"hub": {"role": "meta", "status": "live"}, "tst-api": {"role": "service", "status": "live"}}}
        with tempfile.TemporaryDirectory() as d:
            meta = repo(Path(d), "hub", {".prayog/programme.json": json.dumps(facts)})
            repo(Path(d), "tst-meta", {})
            fr = frontier.Frontier(meta, ID, "initiative")
            self.assertEqual(fr.p.meta, meta.resolve())
            from prayog import manifest as pm
            self.assertEqual(pm.meta_name(Path(d) / "tst-meta"), "hub")


if __name__ == "__main__":
    unittest.main()
