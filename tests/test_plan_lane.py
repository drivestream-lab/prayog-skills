"""The plan lane: reconcile every repo's waves into one order; refuse orders that cannot work."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog.rules.gates import plan as plan_gate
from prayog.rules.papers import plan as plan_lint
from prayog.rules.papers import plan_review
sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import git, programme  # noqa: E402

ID = "INIT-TST-001"


def doc(skill, act, lane, m, body=""):
    return (f"---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.9\nkind: initiative\nrepo: o/x\n"
            f"role: tech-lead\nlane: {lane}\nact: {act}\nactor: nikd10x\nactor-type: human\nmodel: n/a\n---\n"
            f"# {skill}\n\n{body}## manifest\n\n```json\n{json.dumps(m)}\n```\n")


PLAN_SECTIONS = "".join(f"## {s}\n\nx\n\n" for s in ("summary", "order", "waits", "waiting", "callouts"))


class PlanFixture(unittest.TestCase):
    """A solution-design repo with a solution, an impact map and three repos' specs; the meta repo beside it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.design, self.meta = self.root / "tst-design", self.root / "tst-meta"
        programme(self.meta, {"tst-design": "solution-design"})
        (self.design / "docs" / "solution").mkdir(parents=True)
        (self.design / "docs" / "impact").mkdir(parents=True)
        (self.design / "docs" / "plan").mkdir(parents=True)
        (self.design / "docs" / "solution" / f"{ID}.md").write_text(doc("write-solution", "author", "solution", {
            "item": ID, "contracts": [
                {"id": "CTR-01", "type": "api", "provider": "tst-api", "consumers": ["tst-web"], "version": 2,
                 "breaking": False},
                {"id": "CTR-07", "type": "library", "provider": "tst-common", "consumers": ["tst-api"],
                 "version": 3, "breaking": False}]}))
        (self.design / "docs" / "impact" / f"{ID}.md").write_text(doc("map-impact", "author", "solution", {
            "item": ID, "repos": [{"repo": r, "verdict": "in", "why": "x"} for r in
                                  ("tst-api", "tst-web", "tst-common")]}))
        self.spec("tst-common", [{"wave": 1, "provides": ["CTR-07@v3"]}])
        self.spec("tst-api", [{"wave": 1, "needs": ["CTR-07@v3"], "provides": ["CTR-01@v2"]}])
        self.spec("tst-web", [{"wave": 1, "needs": ["CTR-01@v2"]}])
        self.publish()

    def tearDown(self):
        self.tmp.cleanup()

    PROVIDED = (("tst-api", "CTR-01", 2), ("tst-common", "CTR-07", 3))

    def publish(self):
        """Each provider's contract gate merged its contract file on the provider's integration branch."""
        for repo, cid, v in self.PROVIDED:
            r = self.root / repo
            git(r, "init", "-q", "-b", "develop")
            git(r, "add", "-A")
            git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed")
            f = r / "contracts" / f"{ID}-{cid}" / f"v{v}" / "contract.md"
            f.parent.mkdir(parents=True)
            f.write_text("# contract\n")
            git(r, "add", "-A")
            git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", f"contract: {ID} {cid}")

    def spec(self, repo, work):
        d = self.root / repo / "docs" / "spec" / ID
        d.mkdir(parents=True, exist_ok=True)
        (d / "manifest.yaml").write_text(json.dumps({"work": [dict(w, tasks=[]) for w in work]}))
        if (self.root / repo / ".git").exists():   # the spec gate merged it on the repo's integration branch
            git(self.root / repo, "add", "-A")
            git(self.root / repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "spec signed")

    def plan(self, order, covers=("tst-common", "tst-api", "tst-web"), waiting=()):
        p = self.design / "docs" / "plan" / f"{ID}.md"
        p.write_text(doc("plan-build", "author", "plan", {
            "item": ID, "covers": list(covers), "waiting": list(waiting),
            "order": [{"repo": r, "wave": w} for r, w in order],
            "handoff": {"stage": "plan-build", "outcome": "pass"}}, PLAN_SECTIONS))
        (self.design / "docs" / "plan" / f"{ID}-review.md").write_text(doc("review-plan", "judge", "plan", {
            "item": ID, "round": 1, "rows": [{"id": f"P{i}", "verdict": "PASS", "quote": "x"} for i in range(1, 7)],
            "sources": [{"artifact": "plan", "path": f"docs/plan/{ID}.md"}], "judge": {"mode": "new-chat"},
            "critical_path": ["tst-common W1"], "recommend": {"action": "pass", "reasons": [{"id": "1", "text": "x", "rows": ["P1"]}]},
            "handoff": {"stage": "review-plan", "outcome": "pass",
                        "forge": {"title": f"plan: {ID}", "body-from": f"docs/plan/{ID}.md",
                                  "comment-from": f"docs/plan/{ID}-review.md", "includable": ["docs/plan/"]}}}))
        return p

    def codes(self, errs):
        return sorted({e.split(":")[0] for e in errs if not e.startswith("bad-stamp")})


class Plan(PlanFixture):

    def test_a_reconciled_plan_passes(self):
        p = self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        self.assertEqual(self.codes(plan_lint.lint(p)), [])
        self.assertEqual(self.codes(plan_gate.gate(ID, "initiative", self.design, "plan")), [])

    def test_each_wave_and_the_critical_path_carry_a_best_effort_estimate(self):
        p = self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        text = p.read_text()
        good = text.replace('"wave": 1}', '"wave": 1, "estimate": {"weeks": 2}}', 1).replace(
            '"handoff":', '"estimate": {"weeks": 6, "calendar": "2027-W05–2027-W10"}, "handoff":', 1)
        p.write_text(good)
        self.assertEqual(self.codes(plan_lint.lint(p)), [])
        p.write_text(good.replace('{"weeks": 2}', '{"weeks": 0}').replace("2027-W05–2027-W10", "W05–W10"))
        errs = [e for e in plan_lint.lint(p) if e.startswith("malformed-weeks")]
        self.assertEqual(len(errs), 2, errs)

    def test_nothing_open_reaches_build(self):
        """A3: the plan gate refuses an open entry of any signed paper's register, a code fact handed to plan that
        the plan's register does not close, and a plan question nobody answered (a default too)."""
        self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        gate = lambda: self.codes(plan_gate.gate(ID, "initiative", self.design, "plan"))
        asm = {"id": "ASM-02", "assumption": "tst-web ships after tst-api", "kind": "code", "evidence": "assumed",
               "kills_shape": False, "confirm_by": {"who": "tech-lead", "stage": "plan"}, "status": "open"}
        (self.root / "tst-web" / "docs" / "spec" / ID / "manifest.yaml").write_text(json.dumps(
            {"work": [{"wave": 1, "needs": ["CTR-01@v2"], "tasks": []}], "assumptions": [asm]}))
        self.assertIn("assumption-open-at-gate", gate())
        (self.root / "tst-web" / "docs" / "spec" / ID / "manifest.yaml").write_text(json.dumps(
            {"work": [{"wave": 1, "needs": ["CTR-01@v2"], "tasks": []}], "assumptions": [
                dict(asm, status="carried", status_note="the plan orders it", if_false="tst-web waits a wave")]}))
        self.assertIn("assumption-open-at-gate", gate(), "handed to plan, closed nowhere")
        log = self.design / "docs" / "plan" / f"{ID}-questions.md"
        log.write_text("## Q1 which repo first?\n\n- raiser: tech-lead\n- kind: plan-order\n- blocks: false\n"
                       "- answer: \n")
        self.assertIn("unanswered-question", gate())

    def test_the_plan_builds_only_on_published_contracts(self):
        """#219: a contract whose provider the plan covers is published first: its file is on the provider's
        integration branch (its contract gate merged it). The same file only in the provider's working tree is
        not published."""
        self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        for repo, _, _ in self.PROVIDED:
            git(self.root / repo, "reset", "-q", "--soft", "HEAD~1")    # unmerged; the file stays on disk
        refused = plan_gate.gate(ID, "initiative", self.design, "plan")
        self.assertEqual(sorted(e.split(":")[1].split()[0] for e in refused if e.startswith("unpublished")),
                         ["CTR-01", "CTR-07"])
        self.plan([("tst-common", 1)], covers=("tst-common",), waiting=("tst-api", "tst-web"))
        self.assertEqual([e for e in plan_gate.gate(ID, "initiative", self.design, "plan")
                          if e.startswith("unpublished") and "CTR-01" in e], [])   # tst-api still waiting

    def test_the_plan_refuses_a_map_the_catalogue_has_moved_past(self):
        """#218: the plan gate reads the impact map's catalogue record too."""
        self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        (self.meta / ".prayog" / "service-catalog-tst.yaml").write_text("services:\n  tst-api: {type: service}\n")
        self.assertIn("catalog-drift", self.codes(plan_gate.gate(ID, "initiative", self.design, "plan")))

    def test_an_api_need_does_not_order_but_a_library_does(self):
        # web before api is fine (stub); api before common is not (library release)
        p = self.plan([("tst-web", 1), ("tst-api", 1), ("tst-common", 1)])
        self.assertEqual(self.codes(plan_lint.lint(p)), ["release-order"])

    def test_unplanned_wave_and_unmet_need(self):
        self.spec("tst-web", [{"wave": 1, "needs": ["CTR-01@v2", "CTR-09@v1"]}, {"wave": 2}])
        p = self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        self.assertEqual(self.codes(plan_lint.lint(p)), ["unmet-need", "unplanned-wave"])

    def test_a_library_cycle_is_refused(self):
        self.spec("tst-common", [{"wave": 1, "provides": ["CTR-07@v3"], "needs": ["CTR-01@v2"]}])
        sol = self.design / "docs" / "solution" / f"{ID}.md"
        sol.write_text(sol.read_text().replace('"type": "api"', '"type": "library"'))
        p = self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        self.assertIn("cycle", self.codes(plan_lint.lint(p)))

    def test_incremental_plan_names_the_repos_still_specifying(self):
        p = self.plan([("tst-common", 1), ("tst-api", 1)], covers=("tst-common", "tst-api"), waiting=("tst-web",))
        self.assertEqual(self.codes(plan_lint.lint(p)), [])
        self.plan([("tst-common", 1), ("tst-api", 1)], covers=("tst-common", "tst-api"))
        self.assertEqual(self.codes(plan_gate.gate(ID, "initiative", self.design, "plan")), ["uncovered-repo"])


    def test_a_wave_switched_on_before_its_provider_is_live_is_refused(self):
        self.spec("tst-web", [{"wave": 1, "needs": ["CTR-01@v2"]}])
        p = self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        self.assertNotIn("early-enable", self.codes(plan_lint.lint(p)))
        import json as _j
        text = p.read_text()
        m = _j.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])
        m["order"] = [{"repo": "tst-common", "wave": 1}, {"repo": "tst-web", "wave": 1, "enables": ["cancel"]},
                      {"repo": "tst-api", "wave": 1}]
        p.write_text(text.split("## manifest", 1)[0] + "## manifest\n\n```json\n" + _j.dumps(m) + "\n```\n")
        self.assertIn("early-enable", self.codes(plan_lint.lint(p)))

    def test_a_reader_named_first_is_live_before_the_writer_switches_on(self):
        """The dependency may run either way: a wave that switches on sending (a writer, the provider) names the
        waves that must accept first (after); switching on before them is refused, in the team's own order."""
        import json as _j
        p = self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        text = p.read_text()
        m = _j.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])
        put = lambda order: p.write_text(text.split("## manifest", 1)[0] + "## manifest\n\n```json\n"
                                         + _j.dumps(dict(m, order=order)) + "\n```\n")
        writer = {"repo": "tst-api", "wave": 1, "enables": ["send v2 frames"], "after": [{"repo": "tst-web", "wave": 1}]}
        put([{"repo": "tst-common", "wave": 1}, {"repo": "tst-web", "wave": 1}, writer])
        self.assertNotIn("early-enable", self.codes(plan_lint.lint(p)))
        put([{"repo": "tst-common", "wave": 1}, writer, {"repo": "tst-web", "wave": 1}])
        self.assertIn("early-enable", self.codes(plan_lint.lint(p)))
        put([{"repo": "tst-common", "wave": 1}, {"repo": "tst-web", "wave": 1},
             dict(writer, after=[{"repo": "tst-gone", "wave": 3}])])
        self.assertIn("bad-manifest", self.codes(plan_lint.lint(p)))

    def test_the_plan_gate_needs_a_passing_review(self):
        self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        (self.design / "docs" / "plan" / f"{ID}-review.md").unlink()
        self.assertIn("review-not-pass", self.codes(plan_gate.gate(ID, "initiative", self.design, "plan")))


ESCALATION = """## Q1 — The order keeps failing P4 · round 5, 1 of 1

- question: Five rounds and P4 still fails; how does this loop end?
- scenario: tst-api W1 waits on tst-common W1 in every order the plan tries.
- example: docs/plan/INIT-TST-001.md puts tst-web W1 after tst-api W1.
- recommendation: C — upstream: the signed solution makes tst-common a library.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | accept | ships | P4 open |
| **C** | upstream | fixes the cause | a new revision |

- raiser: tech-lead
- blocks: true
- kind: plan-escalation
- answer: C — upstream
- answered-by: {by}
- round: 5
- applies-to: 1
"""


class PlanReviewLoop(PlanFixture):
    """#247 U7: the plan review's declared loop (contract steps.review-plan.loop) is enforced."""

    def review(self, action, loop, fail=()):
        self.plan([("tst-common", 1), ("tst-api", 1), ("tst-web", 1)])
        r = self.design / "docs" / "plan" / f"{ID}-review.md"
        rows = [{"id": f"P{i}", "verdict": "FAIL" if f"P{i}" in fail else "PASS", "quote": "x"} for i in range(1, 7)]
        r.write_text(doc("review-plan", "judge", "plan", {
            "item": ID, "rows": rows, "critical_path": ["tst-common W1"], **loop,
            "sources": [{"artifact": "plan", "path": f"docs/plan/{ID}.md"}], "judge": {"mode": "new-chat"},
            "recommend": {"action": action, "reasons": [{"id": "1", "text": "x", "rows": ["P4"]}]},
            "handoff": {"stage": "review-plan", "outcome": action}}))
        return self.codes(plan_review.lint(r))

    def test_a_round_keeps_its_history(self):
        self.assertIn("lost-history", self.review("findings", {"round": 2}, fail=("P4",)))
        self.assertIn("dropped-finding", self.review("findings", {"round": 2, "history": [
            {"round": 1, "action": "findings", "failed": ["P4"]}]}, fail=("P4",)))
        self.assertEqual(self.review("findings", {"round": 2, "history": [
            {"round": 1, "action": "findings", "failed": ["P4"]}],
            "carried": [{"row": "P4", "status": "still-open"}]}, fail=("P4",)), [])

    def test_at_the_cap_the_owner_decides_and_upstream_stops_the_lane(self):
        loop = {"round": 5, "history": [{"round": r, "action": "findings", "failed": ["P4"]} for r in range(1, 5)],
                "carried": [{"row": "P4", "status": "still-open"}]}
        self.assertIn("unescalated-exhaustion", self.review("findings", loop, fail=("P4",)))
        log = self.design / "docs" / "plan" / f"{ID}-questions.md"
        log.write_text(ESCALATION.format(by="acting"))
        esc = dict(loop, escalation={"q": "Q1", "choice": "upstream", "why": "the solution makes it a library"})
        self.assertIn("policy-answered-escalation", self.review("failed", esc, fail=("P4",)))
        log.write_text(ESCALATION.format(by="owner"))
        self.assertIn("wrong-next-step", self.review("findings", esc, fail=("P4",)))
        self.assertEqual(self.review("failed", esc, fail=("P4",)), [])


if __name__ == "__main__":
    unittest.main()
