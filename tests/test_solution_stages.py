"""The solution lane by stage, as the pm lane: candidate 1 and the red team's candidate 2, each judged alone; the
evaluation and the tech lead's promote answer; the owner's answers after promote; the judgement of the promoted
solution, minor (fold) or major (return to candidate 1). The fixture is test_solution_lane's: the lane at its gate."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from prayog import manifest as pm  # noqa: E402
from prayog.commands import frontier  # noqa: E402
from prayog.rules.gates import solution as solution_gate  # noqa: E402
from prayog.rules.papers import evaluate_solution  # noqa: E402
from prayog.rules.papers import questions as questions_lint  # noqa: E402
from prayog.rules.papers import solution as solution_lint  # noqa: E402
from prayog.rules.papers import solution_review  # noqa: E402
from test_solution_lane import ENTRY, ID, PACKET, ROLLOUT, LaneFixture, doc  # noqa: E402

BODY = "".join(f"## {s}\n\nx\n\n" for s in ("summary", "context", "contracts", "decisions", "order", "callouts"))
OWNER = "- round: 1\n- applies-to: 1\n- from", "- answered-by: owner\n- round: 1\n- applies-to: 1\n- from"


def edit(path: Path, **changes) -> None:
    """Rewrite a paper's manifest with `changes` (None drops a key)."""
    text = path.read_text()
    head, rest = text.split("```json\n", 1)
    m = json.loads(rest.split("\n```", 1)[0])
    for k, v in changes.items():
        m.pop(k) if v is None else m.__setitem__(k, v)
    path.write_text(head + "```json\n" + json.dumps(m) + "\n```\n")


class Staged(LaneFixture):
    def setUp(self):
        super().setUp()
        self.d = self.design / "docs" / "solution"
        self.c1, self.c2, self.ev = self.d / ID / "1.md", self.d / ID / "2.md", self.d / ID / "evaluation.md"
        self.rev, self.packet = self.d / f"{ID}-review.md", self.d / f"{ID}-decisions.md"

    def lint(self, path: Path) -> list[str]:
        mod = {"evaluation.md": evaluate_solution, f"{ID}-review.md": solution_review}.get(path.name, solution_lint)
        return self.codes(mod.lint(path))

    def rival(self, **design):
        """Candidate 2 as a rival design, the red team's record in its manifest."""
        attacks = [{"claim": "CTR-01 extends tst-items-api", "attack": "a second api isolates the change"}]
        m = {"item": ID, "candidate": 2, "code_access": ["workspace"], "read": [], "contracts": self.contracts,
             "decisions": [], "order": ["tst-api", "tst-web"], "spikes": [],
             "red_team": {"verdict": "rival", "attacks": attacks, "why": "the billing side owns its purchases"},
             "handoff": {"stage": "write-solution-red", "outcome": "pass"}, **design}
        self.c2.write_text(doc("write-solution-red", "author", m, BODY))

    def unpromote(self):
        """The walk before promote: no promoted solution, no packet resolved."""
        self.sol().unlink()


class RedTeam(Staged):
    def test_the_no_rival_record_shows_the_attacks_that_failed(self):
        self.assertEqual(self.lint(self.c2), [])
        rt = json.loads(self.c2.read_text().split("```json\n", 1)[1].split("\n```")[0])["red_team"]
        edit(self.c2, red_team=dict(rt, attacks=rt["attacks"][:1]))
        self.assertIn("thin-no-rival", self.lint(self.c2))           # fewer than no-rival-min-attacks
        edit(self.c2, red_team=dict(rt, attacks=[dict(a, holds="") for a in rt["attacks"]]))
        self.assertIn("thin-no-rival", self.lint(self.c2))           # an attack without why it held
        edit(self.c2, red_team=dict(rt, attacks=[]))
        self.assertIn("red-team-unattacked", self.lint(self.c2))
        edit(self.c2, red_team=rt, contracts=self.contracts)
        self.assertIn("bad-manifest", self.lint(self.c2))            # the record alone

    def test_every_attack_names_a_decision_candidate_one_defines(self):
        rt = json.loads(self.c2.read_text().split("```json\n", 1)[1].split("\n```")[0])["red_team"]
        edit(self.c2, red_team=dict(rt, attacks=[dict(rt["attacks"][0], claim="the api is the right place"),
                                                 rt["attacks"][1]]))
        self.assertIn("unanchored-attack", self.lint(self.c2))
        edit(self.c2, red_team=dict(rt, attacks=[dict(rt["attacks"][0], claim="SLD-09 picks the store"),
                                                 rt["attacks"][1]]))
        self.assertIn("unanchored-attack", self.lint(self.c2))       # an id candidate 1 does not define

    def test_a_rival_differs_in_shape_not_in_words(self):
        self.rival()
        self.assertIn("same-shape", self.lint(self.c2))
        self.rival(contracts=[dict(self.contracts[0], rollout="behind a flag, dark first")])
        self.assertIn("same-shape", self.lint(self.c2))              # rollout is wording, not shape
        self.rival(data=[{"entity": "purchase", "owner": "tst-web"}])
        self.assertNotIn("same-shape", self.lint(self.c2))           # another data owner is another shape
        self.rival(order=["tst-api"], contracts=[dict(self.contracts[0], consumers=[])])
        self.assertEqual(self.lint(self.c2), [])                     # fewer repos: the map is the superset
        edit(self.c1, order=["tst-api"])
        self.assertIn("unordered-repo", self.lint(self.c1))          # candidate 1 orders every impacted repo


class Evaluation(Staged):
    def test_the_tech_lead_answers_the_promote_question(self):
        self.assertEqual(self.lint(self.ev), [])
        log = self.d / f"{ID}-questions.md"
        edit(self.ev, promote_decision=None, handoff={"stage": "evaluate-solution", "outcome": "needs-input"})
        self.assertIn("promote-unasked", self.lint(self.ev))        # Q10 is answered: record its answer
        log.write_text(ROLLOUT.replace("- answer: A — candidate 1", "- answer:"))
        self.assertNotIn("promote-unasked", self.lint(self.ev))     # asked and open: needs-input
        log.write_text(ROLLOUT.split("\n## Q10")[0])
        self.assertIn("promote-unasked", self.lint(self.ev))        # no promote question at all
        log.write_text(ROLLOUT)
        edit(self.ev, promote_decision={"q": "Q9", "chosen_n": 1, "why": "x"},
             handoff={"stage": "evaluate-solution", "outcome": "pass"})
        self.assertIn("promote-unasked", self.lint(self.ev))        # Q9 is a rollout question, not the promote

    def test_only_ready_candidates_are_compared(self):
        self.unpromote()
        self.write_review(stage="candidate-1", action="findings", fail=("D3",))
        self.write_solution()
        self.sol().unlink()
        self.assertIn("unready-candidate", self.lint(self.ev))
        self.write_review(stage="candidate-1")
        self.write_solution()
        self.sol().unlink()
        self.assertNotIn("unready-candidate", self.lint(self.ev))

    def test_an_answer_that_applies_to_a_candidate_is_folded_before_the_comparison(self):
        self.unpromote()
        log = self.d / f"{ID}-questions.md"
        log.write_text(ENTRY.format(answer="B — a new store", by="owner") + ROLLOUT)
        self.assertIn("stale-candidate", self.lint(self.ev))
        edit(self.c1, folded=["Q1"])
        self.assertNotIn("stale-candidate", self.lint(self.ev))

    def test_two_candidates_are_compared_row_by_row(self):
        self.rival(data=[{"entity": "purchase", "owner": "tst-web"}])
        edit(self.ev, candidates=[1, 2])
        self.assertIn("missing-row", self.lint(self.ev))
        rows = [{"id": x, "better": 1, "reason": "x"} for x in pm.check_rows("X")]
        edit(self.ev, rows=rows)
        self.assertNotIn("missing-row", self.lint(self.ev))
        self.assertEqual(pm.check_rows("X"), ["X1", "X2", "X3", "X4", "X5"])


class Promote(Staged):
    def test_the_promote_is_the_evaluations_answer(self):
        self.assertEqual(self.lint(self.sol()), [])
        edit(self.sol(), promote={"q": "Q10", "chosen_n": 2, "why": "x"})
        self.assertIn("promote-mismatch", self.lint(self.sol()))
        edit(self.sol(), promote={"q": "Q10", "chosen_n": 1, "why": ""})
        self.assertIn("promote-mismatch", self.lint(self.sol()))
        edit(self.sol(), promote={"q": "Q10", "chosen_n": 1, "why": "x"})
        self.ev.unlink()
        self.assertIn("promote-unasked", self.lint(self.sol()))

    def test_a_major_judgement_returns_the_solution_never_folds_it(self):
        self.write_review(action="findings", fail=("D3",))
        self.assertEqual(pm.outcome_target("review-solution", "findings", "promoted"), "write-solution")
        self.assertIn("fold-after-major", self.lint(self.sol()))
        edit(self.c1, returned=1)
        self.assertIn("returned-live-left", self.lint(self.c1))     # the return moves the promoted solution
        self.sol().unlink()
        self.assertNotIn("returned-live-left", self.lint(self.c1))
        self.assertIn("superseded-candidate", self.lint(self.c2))   # the earlier pass's: drafted again
        self.assertTrue(solution_lint.stale(self.c2).startswith("returned:"))
        self.assertIn("superseded-evaluation", self.lint(self.ev))
        self.assertTrue(solution_review.stale(self.rev).startswith("returned:"))

    def test_the_fold_folds_the_owners_review(self):
        review = ENTRY.replace("## Q1 — Which store", "## Q1 — The con of the store").replace(
            "| **A** | The existing store | one backup | shared load |",
            "| **A** | The existing store | one backup | shared load | add a callout for the shared load |").replace(
            "| **B** | A new store | isolated | a second backup |",
            "| **B** | A new store | isolated | a second backup | none |").replace(
            "| option | text | pros | cons |\n|---|---|---|---|", "| option | text | pros | cons | edit |\n|---|---|---|---|---|")
        self.packet.write_text(PACKET.split("## Q1")[0].format(status="resolved") + review.format(
            answer="A — the existing store", by="owner") + "- from: review unowned-con Q10-A\n")
        self.assertIn("review-unfolded", self.lint(self.sol()))
        edit(self.sol(), folded=["Q1"])
        self.assertNotIn("review-unfolded", self.lint(self.sol()))


class ResolveAfterPromote(Staged):
    def test_the_owner_resolves_after_promote(self):
        self.packet.write_text(PACKET.format(status="resolved", answer="A — the existing store").replace(*OWNER))
        self.assertNotIn("resolve-before-promote", self.codes(questions_lint.lint(self.packet)))
        self.unpromote()
        self.assertIn("resolve-before-promote", self.codes(questions_lint.lint(self.packet)))
        self.assertEqual(pm.packet_resolver("solution"), "resolve-solution")

    def test_the_gate_reads_the_owners_review_of_the_promoted_solution(self):
        self.assertNotIn("review-unresolved", self.codes(solution_gate.gate(ID, "initiative", self.design, "solution")))
        edit(self.sol(), review=None)
        refused = solution_gate.gate(ID, "initiative", self.design, "solution")
        self.assertTrue(any(r.startswith("review-unresolved") and "/resolve-solution" in r for r in refused), refused)
        self.assertIn("judged-before-resolved", self.lint(self.rev))

    def test_a_new_cycle_after_the_owner_resolved_is_refused_on_the_promoted_solution(self):
        self.packet.write_text(PACKET.format(status="awaiting-owner", answer="").replace("- cycle: 1", "- cycle: 2")
                               .replace("- round: 1\n- applies-to: 1\n- from", "- round: 2\n- applies-to: 1\n- from")
                               .replace("· round 1, 1 of 1", "· round 2, 1 of 1"))
        self.assertIn("promoted-packet-cycle", self.lint(self.rev))


class Judge(Staged):
    def test_the_judge_runs_at_its_stage_on_one_paper(self):
        self.write_review(stage="candidate-2")
        self.assertIn("bad-stage", self.lint(self.rev))             # candidate 2 is the no-rival record
        self.write_review(stage="candidate-3")
        self.assertIn("bad-stage", self.lint(self.rev))
        self.write_review()
        self.unpromote()
        self.assertIn("bad-stage", self.lint(self.rev))             # promoted with no promoted solution

    def test_rounds_count_per_stage(self):
        m = {"stage": "promoted", "round": 4, "history": [
            {"round": 1, "stage": "candidate-1", "outcome": "findings"},
            {"round": 2, "stage": "candidate-1", "outcome": "pass"},
            {"round": 3, "stage": "promoted", "outcome": "findings"}]}
        self.assertEqual(solution_review.stage_round(m), 1)          # after a return the promoted loop restarts
        self.assertEqual(solution_review.stage_round(dict(m, stage="candidate-1")), 1)
        self.assertEqual(solution_review.stage_round(dict(m, history=m["history"][:2])), 1)
        self.assertEqual(solution_review.stage_round(dict(m, stage="candidate-1", history=m["history"][:2])), 3)
        self.assertEqual(solution_review.passed(dict(m, history=m["history"][:2])), {1})
        self.assertEqual(solution_review.passed(m), set())           # the return: nothing passed in this pass


class Walk(Staged):
    def states(self) -> dict:
        f = frontier.Frontier(self.meta, ID, "initiative")
        f._reached = {}
        return {frontier.graph.node_name(b): f.stage_state(b, self.design) for b in f.blocks}

    def test_no_rival_skips_the_rivals_judgement(self):
        self.write_review(stage="candidate-1")
        self.write_solution()
        for p in (self.sol(), self.ev):
            p.unlink()
        st = self.states()
        self.assertEqual(st["review-solution@candidate-2"][0], "skipped")
        self.assertIn("no-rival to /evaluate-solution", st["review-solution@candidate-2"][1])
        self.assertEqual(st["write-solution@candidate-1"], ("done", ""))
        self.assertEqual(st["write-solution@promote"], ("runnable", ""))

    def test_the_lane_plan_runs_both_candidates_through_promote_resolve_fold_and_pull_request(self):
        f = frontier.Frontier(self.meta, ID, "initiative")
        f.graph, f.entries = f.c["kind_graphs"]["initiative"], []
        self.assertEqual(f.lane_plan()["solution"], [
            "/map-impact", "/write-solution", "/review-solution", "/write-solution-red", "/evaluate-solution",
            "/write-solution promote", "/resolve-solution", "/write-solution fold", "/open-pr",
            "solution gate (design-decider approves)"])

    def test_the_loop_says_its_pair_stage_and_round(self):
        self.rival(data=[{"entity": "purchase", "owner": "tst-web"}])
        self.write_review(stage="candidate-2", action="findings", fail=("D3",), loop={"round": 2, "history": [
            {"round": 1, "stage": "candidate-1", "outcome": "pass", "failed": []}]})
        f = frontier.Frontier(self.meta, ID, "initiative")
        f.graph = f.c["kind_graphs"]["initiative"]
        f.entries = [{"type": "step", "step": "review-solution", "repo": "tst-design", "stage": "candidate-2"}]
        lp = f.loops()[0]
        self.assertEqual((lp["stage"], lp["round"], lp["author"]), ("candidate-2", 1, "write-solution-red"))
        fr = {"item": ID, "kind": "initiative", "done": False, "loops": [lp], "entries": [
            {"state": "runnable", "type": "step", "step": "write-solution-red", "lane": "solution",
             "command": "/write-solution-red"}]}
        self.assertIn(f"- Loop: /write-solution-red ↔ /review-solution candidate-2, round 1 of {lp['cap']} → "
                      f"findings.", frontier.render(fr))
        self.write_review()
        lp = frontier.Frontier(self.meta, ID, "initiative")
        lp.graph = lp.c["kind_graphs"]["initiative"]
        lp.entries = [{"type": "step", "step": "review-solution", "repo": "tst-design", "stage": "promoted"}]
        done = lp.loops()[0]
        fr = {"item": ID, "kind": "initiative", "done": False, "loops": [done], "entries": [
            {"state": "done", "type": "step", "step": "review-solution", "lane": "solution"},
            {"state": "runnable", "type": "step", "step": "open-pr", "lane": "solution", "command": "/open-pr"}]}
        self.assertIn("/write-solution ↔ /review-solution promoted (1 round)", frontier.render(fr))

    def test_the_packet_never_holds_the_loop(self):
        self.write_review(stage="candidate-1")
        self.packet.write_text(PACKET.format(status="awaiting-owner", answer=""))
        f = frontier.Frontier(self.meta, ID, "initiative")
        self.assertEqual(f.packet_waiting("review-solution", self.design), [])


if __name__ == "__main__":
    unittest.main()
