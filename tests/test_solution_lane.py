"""The solution lane: solution and review checks, the solution gate, the interface's version line. The fixture is
the lane at its gate: candidate 1, the red team's no-rival record, the evaluation, the promoted (folded) solution
with the owner's review, and the judgement of the promoted solution."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm
from prayog.rules.gates import solution as solution_gate
from prayog.rules.papers import solution as solution_lint
from prayog.rules.papers import solution_review as solution_review_lint

ID = "INIT-TST-001"
ENTRY = """## Q1 — Which store · round 1, 1 of 1

- question: Which store keeps the bought items?
- scenario: The api writes each purchase; billing reads them later.
- example: A purchase at 10:00 is invoiced at 10:05.
- recommendation: A — the existing store keeps one place to back up.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | The existing store | one backup | shared load |
| **B** | A new store | isolated | a second backup |

- raiser: tech-lead
- blocks: false
- kind: solution-design
- targets: D2
- answer: {answer}
- answered-by: {by}
- round: 1
- applies-to: 1
"""
ROLLOUT = """## Q9 — How does CTR-01 reach its consumers · round 1, 1 of 1

- question: How does CTR-01 reach tst-web?
- raiser: tech-lead
- blocks: true
- kind: rollout
- targets: D4
- answer: A — on the published stub
- answered-by: owner
- round: 1
- applies-to: 1
"""
CHOICE = """
## Q10 — Which candidate goes on · round 1, 1 of 1

- question: Which design goes on, candidate 1 or nothing else (the red team found no rival)?
- raiser: tech-lead
- blocks: true
- kind: solution-choice
- targets: X1
- answer: A — candidate 1
- answered-by: owner
- round: 1
- applies-to: 1
"""
ROLLOUT += CHOICE
PACKET = """# Decisions — INIT-TST-001

- status: {status}
- cycle: 1
- checked-at: 2026-12-18T10:00:00Z

""" + ENTRY.replace("- answered-by: {by}\n", "") + "- from: solution-questions Q1\n- provisional: A — the existing store\n"
QLOG = "## Q1 which store?\n\n- raiser: tech-lead\n- blocks: true\n- answer: {answer}\n"


def stamp(skill, act):
    return (f"---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.9\nkind: initiative\n"
            f"repo: o/tst-design\nrole: tech-lead\nlane: solution\nact: {act}\nactor: nikd10x\n"
            f"actor-type: human\nmodel: n/a\n---\n")


def doc(skill, act, m, body=""):
    return stamp(skill, act) + f"# {skill}\n\n{body}\n## manifest\n\n```json\n" + json.dumps(m) + "\n```\n"


def published(item, version):
    """A contract file as the provider's contract gate merges it (contracts/<item>-<CTR>/v<n>/contract.md)."""
    return "# c\n\n## manifest\n\n```json\n" + json.dumps({"item": item, "api": "tst-items-api",
                                                              "version": version}) + "\n```\n"


from support import git  # noqa: E402
class LaneFixture(unittest.TestCase):
    """The lane at its gate in a programme of meta, design, api, web and billing repos (no tests of its own)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta = root / "tst-meta"
        self.design = root / "tst-design"
        for name, files in (("tst-api", {"src/items.py": "bus.emit(\"item.bought\")\n",
                                         "contracts/INIT-TST-000-CTR-04/v1/contract.md": published("INIT-TST-000", 1)}),
                            ("tst-web", {"src/b.ts": "fetch('/bought')\n"}),
                            ("tst-billing", {"src/inv.py": "def invoice(): pass\n"}),
                            ("tst-meta", {"README.md": "m"}), ("tst-design", {"README.md": "d"})):
            r = root / name
            r.mkdir()
            git(r, "init", "-q", "-b", "develop")
            for rel, text in files.items():
                (r / rel).parent.mkdir(parents=True, exist_ok=True)
                (r / rel).write_text(text)
            git(r, "add", "-A")
            git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed")
        api = git(root / "tst-api", "rev-parse", "HEAD")
        web = git(root / "tst-web", "rev-parse", "HEAD")
        (self.meta / ".prayog").mkdir()
        (self.meta / ".prayog" / "service-catalog-tst.yaml").write_text(
            "services:\n  tst-api: {type: service, providesApis: [tst-items-api]}\n"
            "  tst-web: {type: service, consumesApis: [tst-items-api]}\n  tst-billing: {type: service, consumesApis: [tst-items-api]}\n")
        roles = {"tst-meta": "meta", "tst-design": "solution-design"}
        (self.meta / ".prayog" / "programme.json").write_text(json.dumps({"repos": {
            n: {"role": roles.get(n, "service"), "status": "live"}
            for n in ("tst-meta", "tst-design", "tst-api", "tst-web", "tst-billing")}}))
        self.impact_rows = [
            {"repo": "tst-api", "verdict": "in", "why": "REQ-03", "link": "event", "evidence": [
                {"source": "workspace", "at": f"tst-api@{api}", "path": "src/items.py", "line": 1,
                 "quote": "bus.emit(\"item.bought\")"}]},
            {"repo": "tst-web", "verdict": "in", "why": "REQ-03", "link": "call", "evidence": [
                {"source": "workspace", "at": f"tst-web@{web}", "path": "src/b.ts", "line": 1, "quote": "/bought"}]},
            {"repo": "tst-billing", "verdict": "out", "why": "invoices", "searched": ["item.bought"]}]
        self.write_impact()
        self.decisions = []
        self.design_extra = {}
        self.contracts = [{"id": "CTR-01", "api": "tst-items-api", "compatibility": "extension", "rollout": "stub",
                           "asked": {"rollout": "Q9"}, "type": "api", "provider": "tst-api", "consumers": ["tst-web"],
                           "version": 2, "breaking": False}]
        self.write_solution()
        self.write_review()

    def tearDown(self):
        self.tmp.cleanup()

    def write_impact(self, **extra):
        d = self.design / "docs" / "impact"
        d.mkdir(parents=True, exist_ok=True)
        now = pm.catalog_fingerprints(self.meta) or {}
        (d / f"{ID}.md").write_text(doc("map-impact", "author", {
            "item": ID, "code_access": ["workspace"], "read": [], "repos": self.impact_rows,
            "catalog": {r["repo"]: now.get(r["repo"], "none") for r in self.impact_rows},
            "handoff": {"stage": "map-impact", "outcome": "pass"}, **extra}))

    def write_solution(self):
        """Candidate 1 and the promoted solution (the same design), the red team's no-rival record and the
        evaluation the promote rests on."""
        d = self.design / "docs" / "solution"
        (d / ID).mkdir(parents=True, exist_ok=True)
        body = "".join(f"## {s}\n\nx\n\n" for s in ("summary", "context", "contracts", "decisions", "order",
                                                     "callouts"))
        design = {"item": ID, "code_access": ["workspace"], "read": [], "contracts": self.contracts,
                  "decisions": self.decisions, "order": ["tst-api", "tst-web"], "spikes": [], **self.design_extra}
        (d / ID / "1.md").write_text(doc("write-solution", "author", {
            **design, "candidate": 1, "handoff": {"stage": "write-solution", "outcome": "pass"}}, body))
        (d / f"{ID}.md").write_text(doc("write-solution", "author", {
            **design, "promote": {"q": "Q10", "chosen_n": 1, "why": "the red team found nothing stronger"},
            "review": {"cycle": 1, "status": "resolved", "entries": [], "comments": []},
            "handoff": {"stage": "write-solution", "outcome": "folded",
                        "forge": {"title": f"solution: {ID}", "body-from": f"docs/solution/{ID}.md",
                                  "comment-from": f"docs/solution/{ID}-review.md",
                                  "includable": ["docs/impact/", "docs/solution/"]}}}, body))
        log = d / f"{ID}-questions.md"
        if not log.is_file():
            log.write_text(ROLLOUT)
        attacks = [{"claim": "CTR-01 extends tst-items-api", "attack": "a second api would isolate the change",
                    "holds": "tst-web already calls tst-items-api"},
                   {"claim": "CTR-01 rolls out on the stub", "attack": "a flag ships it dark",
                    "holds": "the field is optional: nothing to switch"}]
        (d / ID / "2.md").write_text(doc("write-solution-red", "author", {
            "item": ID, "candidate": 2, "read": [],
            "red_team": {"verdict": "no-rival", "attacks": attacks, "why": "every attack held"},
            "handoff": {"stage": "write-solution-red", "outcome": "no-rival"}}))
        (d / ID / "evaluation.md").write_text(doc("evaluate-solution", "judge", {
            "item": ID, "read": [], "candidates": [1], "rows": [], "recommend": {"n": 1, "why": "the only one"},
            "promote_decision": {"q": "Q10", "chosen_n": 1, "why": "the red team found nothing stronger"},
            "handoff": {"stage": "evaluate-solution", "outcome": "pass"}}))

    def write_review(self, outs=None, action="pass", fail=(), loop=None, stage="promoted"):
        rows = [{"id": f"D{i}", "verdict": "FAIL" if f"D{i}" in fail else "PASS", "quote": "x"} for i in range(1, 9)]
        ledger = {"round": 2, "history": [{"round": 1, "stage": "candidate-1", "outcome": "pass", "failed": []}]} \
            if stage == "promoted" else {"round": 1}
        paper = f"docs/solution/{ID}.md" if stage == "promoted" else f"docs/solution/{ID}/1.md"
        if stage == "candidate-1":     # the walk at candidate 1: no candidate 2 yet
            (self.design / "docs" / "solution" / ID / "2.md").unlink(missing_ok=True)
        (self.design / "docs" / "solution" / f"{ID}-review.md").write_text(doc("review-solution", "judge", {
            "item": ID, "stage": stage, **ledger, "code_access": ["workspace"], "read": [], **(loop or {}),
            "rows": rows,
            "sources": [{"artifact": "solution" if stage == "promoted" else "solution-candidate", "path": paper}],
            "judge": {"mode": "new-chat"},
            "outs": outs if outs is not None else [{"repo": "tst-billing", "verdict": "agree", "note": "invoices",
                                                    "searched": ["item.bought", "tst-items-api"]}],
            "recommend": {"action": action, "reasons": [{"id": "1", "text": "x", "rows": ["D1"]}]},
            "handoff": {"stage": "review-solution", "outcome": action}}))

    def codes(self, errs):
        return [e.split(":")[0] for e in errs if not e.startswith("bad-stamp")]

    def sol(self):
        return self.design / "docs" / "solution" / f"{ID}.md"


class Lane(LaneFixture):

    def test_the_solution_gate_run_on_the_meta_repo_is_the_wrong_repo(self):
        """The design papers belong to the solution-design repo: the solution gate run against the meta repo is
        refused as the wrong repo; in the design repo it is not."""
        from prayog.commands import check
        (self.meta / "docs" / "prd").mkdir(parents=True)
        (self.meta / "docs" / "solution").mkdir()
        self.assertEqual(pm.repo_role(self.meta), None)          # the folders of two roles: neither
        (self.meta / "docs" / "solution").rmdir()
        self.assertEqual(pm.repo_role(self.meta), "meta")
        self.assertEqual(pm.repo_role(self.design), "solution-design")
        refused = check.gate_refusals("solution", ID, "initiative", self.meta, steps=[])[0]
        self.assertTrue(any(r.startswith("wrong-repo: the solution gate runs in a solution-design repo; tst-meta "
                                         "is a meta repo") for r in refused), refused)
        refused = check.gate_refusals("solution", ID, "initiative", self.design, steps=[])[0]
        self.assertFalse(any(r.startswith("wrong-repo") for r in refused), refused)

    def test_a_design_paper_names_its_code_access(self):
        """#245: the solution and its review name the source that read the code (references/code-access.md)."""
        review = self.design / "docs" / "solution" / f"{ID}-review.md"
        for p, lint in ((self.sol(), solution_lint.lint), (review, solution_review_lint.lint)):
            p.write_text(p.read_text().replace('"code_access": ["workspace"], "read": [], ', ""))
            self.assertIn("no-code-access", self.codes(lint(p)), p.name)

    def test_a_good_package_passes_the_gate(self):
        self.assertEqual(self.codes(solution_lint.lint(self.sol())), [])
        self.assertEqual(self.codes(solution_gate.gate(ID, "initiative", self.design, "solution")),
                         ["unasked-consumer"])  # billing: the catalog says it consumes tst-items-api

    def test_an_open_design_question_holds_the_gate(self):
        log = self.design / "docs" / "solution" / f"{ID}-questions.md"
        log.write_text(QLOG.format(answer=""))
        errs = solution_gate.gate(ID, "initiative", self.design, "solution")
        self.assertIn(f"unanswered-blocking-question: docs/solution/{ID}-questions.md Q1", errs)
        log.write_text(QLOG.format(answer="A"))
        self.assertNotIn("unanswered-blocking-question", self.codes(solution_gate.gate(ID, "initiative", self.design,
                                                                                         "solution")))

    def test_an_owner_decision_answered_for_the_owner_waits_in_the_packet(self):
        """A candidate passes with every answer given for the owner in the packet (awaiting the owner): the packet
        never holds the loop; the owner resolves it after promote, and the gate refuses until then."""
        d = self.design / "docs" / "solution"
        (d / f"{ID}-questions.md").write_text(ENTRY.format(answer="A — the existing store", by="acting") + ROLLOUT)
        self.write_review(stage="candidate-1")
        review = d / f"{ID}-review.md"
        self.assertIn("owner-decisions-unpacked", self.codes(solution_review_lint.lint(review)))
        gate = solution_gate.gate(ID, "initiative", self.design, "solution")
        self.assertTrue(any("solution-questions Q1 answered for the owner" in r for r in gate), gate)
        packet = d / f"{ID}-decisions.md"
        packet.write_text(PACKET.format(status="awaiting-owner", answer=""))
        self.assertEqual([c for c in self.codes(solution_review_lint.lint(review)) if c != "bad-risk"], [])
        gate = solution_gate.gate(ID, "initiative", self.design, "solution")
        self.assertTrue(any("decision packet is awaiting-owner" in r for r in gate), gate)
        self.write_review()    # the promoted solution is judged only once the owner resolved
        self.assertIn("judged-before-resolved", self.codes(solution_review_lint.lint(review)))
        packet.write_text(PACKET.format(status="resolved", answer="A — the existing store").replace(
            "- round: 1\n- applies-to: 1\n- from", "- answered-by: owner\n- round: 1\n- applies-to: 1\n- from"))
        self.assertNotIn("judged-before-resolved", self.codes(solution_review_lint.lint(review)))
        self.assertNotIn("owner-decisions-unresolved", self.codes(solution_gate.gate(ID, "initiative", self.design,
                                                                                       "solution")))

    def test_an_owners_changed_answer_is_folded_by_the_fold(self):
        """On the promoted solution an owner's changed answer is minor: the judge passes and /write-solution fold
        folds it (`folded`), refused until it does."""
        d = self.design / "docs" / "solution"
        (d / f"{ID}-questions.md").write_text(ENTRY.format(answer="A — the existing store", by="acting") + CHOICE)
        (d / f"{ID}-decisions.md").write_text(PACKET.format(status="resolved", answer="B — a new store").replace(
            "- round: 1\n- applies-to: 1\n- from", "- answered-by: owner\n- round: 1\n- applies-to: 1\n- from"))
        review = d / f"{ID}-review.md"
        self.assertNotIn("wrong-next-step", self.codes(solution_review_lint.lint(review)))   # minor: pass
        self.assertIn("owner-unfolded", self.codes(solution_lint.lint(self.sol())))
        self.sol().write_text(self.sol().read_text().replace('"spikes": []', '"spikes": [], "folded": ["Q1"]'))
        self.assertNotIn("owner-unfolded", self.codes(solution_lint.lint(self.sol())))

    def review(self):
        return self.codes(solution_review_lint.lint(self.design / "docs" / "solution" / f"{ID}-review.md"))

    def test_the_loop_keeps_its_history_and_carries_last_rounds_failures(self):
        c1 = {"stage": "candidate-1", "outcome": "findings"}
        self.write_review(action="findings", fail=("D3",), loop={"round": 2}, stage="candidate-1")
        self.assertIn("lost-history", self.review())
        self.write_review(action="findings", fail=("D3",), stage="candidate-1", loop={"round": 2, "history": [
            {"round": 1, **c1, "failed": ["D2"]}]})
        self.assertIn("dropped-finding", self.review())
        self.write_review(action="findings", fail=("D3",), stage="candidate-1", loop={"round": 2, "history": [
            {"round": 1, **c1, "failed": ["D2"]}], "carried": [
            {"row": "D2", "status": "resolved", "quote": "one provider"}]})
        self.assertEqual(self.review(), [])
        self.write_review(action="findings", fail=("D3",), stage="candidate-1", loop={"round": 2, "history": [
            {"round": 1, "action": "findings", "failed": ["D2"]}], "carried": [
            {"row": "D2", "status": "resolved", "quote": "one provider"}]})
        self.assertIn("bad-manifest", self.review())    # a staged ledger names each round's stage and outcome

    def test_at_the_cap_the_owner_chooses_upstream_and_the_lane_rejects_the_prd(self):
        hist = [{"round": r, "stage": "candidate-1", "outcome": "findings", "failed": ["D3"]} for r in range(1, 5)]
        carried = [{"row": "D3", "status": "still-open"}]
        self.write_review(action="findings", fail=("D3",), stage="candidate-1",
                          loop={"round": 5, "history": hist, "carried": carried})
        self.assertIn("unescalated-exhaustion", self.review())
        esc = ENTRY.replace("solution-design", "solution-escalation").replace("blocks: false", "blocks: true")
        (self.design / "docs" / "solution" / f"{ID}-questions.md").write_text(
            esc.format(answer="C — upstream: the PRD splits the order", by="owner"))
        loop = {"round": 5, "history": hist, "carried": carried,
                "escalation": {"q": "Q1", "choice": "upstream", "why": "REQ-03 asks for two orders at once"}}
        self.write_review(action="findings", fail=("D3",), loop=loop, stage="candidate-1")
        self.assertIn("wrong-next-step", self.review())   # the owner chose upstream: the PRD, not another round
        self.write_review(action="failed", fail=("D3",), loop=loop, stage="candidate-1")   # "PRD rejected: re-triage"
        self.assertEqual(self.review(), [])

    def test_a_round_asks_at_most_the_question_cap(self):
        many = "".join(ENTRY.replace("## Q1", f"## Q{n}").format(answer="A", by="owner") for n in range(1, 12))
        (self.design / "docs" / "solution" / f"{ID}-questions.md").write_text(many)
        self.assertIn("over-question-cap", self.review())

    def test_a_declared_consumer_must_be_considered(self):
        self.impact_rows[2] = {"repo": "tst-billing", "verdict": "maybe", "why": "consumes tst-items-api", "q": "Q1", "link": "library",
                               "evidence": self.impact_rows[1]["evidence"]}
        self.write_impact()
        errs = solution_gate.gate(ID, "initiative", self.design, "solution")
        self.assertNotIn("unasked-consumer", self.codes(errs))

    def test_two_providers(self):
        self.contracts.append(dict(self.contracts[0], provider="tst-web", consumers=["tst-api"], version=3))
        self.write_solution()
        self.assertIn("two-providers", self.codes(solution_lint.lint(self.sol())))

    def test_a_consumer_outside_the_impact_is_refused(self):
        self.contracts[0]["consumers"] = ["tst-billing"]
        self.write_solution()
        self.assertIn("not-impacted", self.codes(solution_lint.lint(self.sol())))

    def test_a_prd_that_passes_prd_lint_traces_its_contracts(self):
        """The solution reads the contract ids where prd_lint keeps them, so a signed PRD's contracts trace."""
        from prayog.rules.papers import prd as prd_lint
        src = ROOT / "tests" / "fixtures" / "prd" / "INIT-FX-010.md"
        self.assertEqual(prd_lint.lint(src), [])
        ids = [c["id"] for c in pm.prd_contracts(pm.artifact_doc(src))]
        self.assertTrue(ids)
        prd = self.meta / "docs" / "prd" / f"{ID}.md"
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text(src.read_text(encoding="utf-8"))
        self.contracts[0]["id"] = ids[0]
        self.write_solution()
        self.assertNotIn("untraced-contract", self.codes(solution_lint.lint(self.sol())))

    def test_the_solution_adopts_the_prds_contract_ids(self):
        prd = self.meta / "docs" / "prd" / f"{ID}.md"
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text('# p\n\n## manifest\n\n```json\n{"ids": {"contracts": [{"id": "CTR-01"}]}}\n```\n')
        self.assertNotIn("untraced-contract", self.codes(solution_lint.lint(self.sol())))
        self.contracts[0]["id"] = "CTR-03"
        self.write_solution()
        self.assertIn("untraced-contract", self.codes(solution_lint.lint(self.sol())))
        self.contracts[0]["q"] = "Q1"  # raised to the PRD: the trace gap is on record
        self.write_solution()
        self.assertNotIn("untraced-contract", self.codes(solution_lint.lint(self.sol())))

    def test_compatibility_rollout_and_decisions_are_stated(self):
        self.contracts[0]["breaking"] = True  # breaking, yet called an extension
        self.decisions = [{"id": "SLD-01", "question": "event or call?", "drivers": ["REQ-04"],
                           "options": [{"name": "event"}], "chosen": "event", "consequences": "x"}]
        self.write_solution()
        self.assertEqual(sorted({c for c in self.codes(solution_lint.lint(self.sol()))
                                 if c in ("bad-contract", "bad-decision")}), ["bad-contract", "bad-decision"])
        self.contracts[0].update(breaking=False)
        self.decisions[0]["options"].append({"name": "call"})
        self.write_solution()
        self.assertFalse({"bad-contract", "bad-decision"} & set(self.codes(solution_lint.lint(self.sol()))))

    def test_the_rollout_is_in_the_teams_own_words(self):
        """A rollout is how the change reaches consumers and users, as the team does it (no fixed list); it is
        still stated, and still its owner's answer."""
        self.contracts[0]["rollout"] = "OTA to the pilot cohort, then 10% a week; ingest accepts v2 first"
        self.write_solution()
        self.assertNotIn("bad-contract", self.codes(solution_lint.lint(self.sol())))
        self.contracts[0]["rollout"] = " "
        self.write_solution()
        self.assertIn("bad-contract", self.codes(solution_lint.lint(self.sol())))

    def other_solution(self, item, version, owner="dana"):
        """Another item's solution in the design repo, naming tst-items-api at `version`."""
        p = self.design / "docs" / "solution" / f"{item}.md"
        p.write_text(doc("write-solution", "author", {
            "item": item, "contracts": [dict(self.contracts[0], id="CTR-07", version=version)]}).replace(
            "actor: nikd10x\nactor-type: human\nmodel: n/a",
            f"actor: bot\nactor-type: agent\nmodel: m\non-behalf-of: {owner}"))
        return p

    def test_two_solutions_naming_one_version_are_refused_naming_both(self):
        """contract-conflict: another standing solution names the same (api, version); both items and owners."""
        self.other_solution("INIT-TST-002", 2)
        refused = [e for e in solution_gate.gate(ID, "initiative", self.design, "solution")
                   if e.startswith("contract-conflict")]
        self.assertEqual(len(refused), 1, refused)
        for who in ("INIT-TST-002 CTR-07 (owner dana)", f"{ID} CTR-01 (owner nikd10x)"):   # #219: they agree an order
            self.assertIn(who, refused[0])
        self.assertIn("stale-version", self.codes(solution_lint.lint(self.sol())))     # v2 is held: v3 is next
        self.other_solution("INIT-TST-002", 3)
        self.assertFalse([e for e in solution_gate.gate(ID, "initiative", self.design, "solution")
                          if e.startswith("contract-conflict")])

    def test_a_superseded_solution_is_excluded(self):
        """A solution another standing solution supersedes (its revision) holds no version and conflicts with
        nothing; the revision itself does."""
        self.other_solution("INIT-TST-002", 2)
        self.other_solution("INIT-TST-002-001", 1)
        errs = solution_gate.gate(ID, "initiative", self.design, "solution")
        self.assertFalse([e for e in errs if e.startswith("contract-conflict")], errs)
        self.assertNotIn("stale-version", self.codes(solution_lint.lint(self.sol())))
        self.assertEqual(sorted(solution_lint.standing_solutions(self.design, ID, "initiative")), ["INIT-TST-002-001"])

    def test_a_stopped_items_version_is_skipped_not_blocking(self):
        """An item that stopped after its contract merged left no solution, but its version stays taken on the
        provider's integration branch: the next item takes the version after it, and nothing blocks. A contract
        file only in the working tree (never merged) holds nothing."""
        api = self.design.parent / "tst-api"
        rel = Path("contracts/INIT-TST-005-CTR-01/v2/contract.md")
        (api / rel).parent.mkdir(parents=True)
        (api / rel).write_text(published("INIT-TST-005", 2))
        self.assertNotIn("stale-version", self.codes(solution_lint.lint(self.sol())))   # not merged: not held
        git(api, "add", "-A")
        git(api, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "INIT-TST-005 contract")
        errs = [e for e in solution_lint.lint(self.sol()) if e.startswith("stale-version")]
        self.assertEqual(len(errs), 1)
        self.assertIn("so this version is v3", errs[0])
        self.assertFalse([e for e in solution_gate.gate(ID, "initiative", self.design, "solution")
                          if e.startswith("contract-conflict")])
        self.contracts[0]["version"] = 3
        self.write_solution()
        self.assertNotIn("stale-version", self.codes(solution_lint.lint(self.sol())))

    def test_a_changed_catalogue_entry_is_drift_until_the_map_is_amended(self):
        """#218: the map records what the catalogue said; a later change refuses until the map is amended."""
        from prayog.rules.papers import impact as impact_lint
        impact = self.design / "docs" / "impact" / f"{ID}.md"
        drift = lambda: [e for e in impact_lint.lint(impact) if e.startswith("catalog-drift")]
        self.assertEqual(drift(), [])
        cat = self.meta / ".prayog" / "service-catalog-tst.yaml"
        cat.write_text(cat.read_text().replace("tst-billing: {type: service, consumesApis: [tst-items-api]}",
                                               "tst-billing: {type: service, consumesApis: [tst-items-api, tst-orders-api]}"))
        self.assertTrue(any("tst-billing" in e for e in drift()), drift())
        self.assertTrue(any("catalog-drift" in e for e in solution_gate.gate(ID, "initiative", self.design, "solution")))
        self.write_impact(amendments=[{"n": 1, "repos": ["tst-billing"], "why": "its catalogue entry changed"}])
        self.assertEqual(drift(), [])                                   # re-recorded with the amendment
        self.write_impact(amendments=[{"n": 2, "repos": ["tst-nowhere"], "why": ""}])
        self.assertIn("bad-amendment", self.codes(impact_lint.lint(impact)))
        m = pm.manifest(impact.read_text())[0]
        m.pop("catalog")
        impact.write_text(doc("map-impact", "author", m))
        self.assertTrue(any('"catalog": {' in e for e in drift()))     # names the record to write

    def test_every_out_is_challenged(self):
        self.write_review(outs=[])
        rev = self.design / "docs" / "solution" / f"{ID}-review.md"
        self.assertIn("unchallenged-out", self.codes(solution_review_lint.lint(rev)))

    def test_a_disagreed_out_sends_it_back_to_impact(self):
        billing = git(self.meta.parent / "tst-billing", "rev-parse", "HEAD")
        cite = [{"at": f"tst-billing@{billing}", "path": "src/inv.py", "line": 1, "quote": "def invoice()"}]
        self.write_review(outs=[{"repo": "tst-billing", "verdict": "disagree", "note": "it invoices", "evidence": cite}])
        rev = self.design / "docs" / "solution" / f"{ID}-review.md"
        self.assertIn("wrong-next-step", self.codes(solution_review_lint.lint(rev)))
        self.write_review(outs=[{"repo": "tst-billing", "verdict": "disagree", "note": "x", "evidence": cite}],
                          action="impact")
        self.assertEqual(self.codes(solution_review_lint.lint(rev)), [])

    def test_the_judge_runs_in_another_context_and_declares_its_reads(self):
        """#246 D14, D16: a fresh-context judge with the fixed brief; every paper declares a read scope."""
        rev = self.design / "docs" / "solution" / f"{ID}-review.md"
        lint = lambda: self.codes(solution_review_lint.lint(rev))
        text = rev.read_text()
        rev.write_text(text.replace('"judge": {"mode": "new-chat"}', '"judge": {"mode": "same-chat"}'))
        self.assertIn("leaked-brief", lint())
        brief = f"Run /review-solution {ID}. Read only the files your read scope allows; you have no other context."
        rev.write_text(text.replace('"judge": {"mode": "new-chat"}',
                                    '"judge": ' + json.dumps({"mode": "sub-agent", "brief": brief})))
        self.assertEqual(lint(), [])
        rev.write_text(text.replace('"judge": {"mode": "new-chat"}', '"judge": ' + json.dumps(
            {"mode": "sub-agent", "brief": brief + " The author chose an event for SLD-01."})))
        self.assertIn("leaked-brief", lint())
        for read, ok in (("../tst-api/src/items.py", True), ("docs/prd/" + ID + ".md", True),
                         (f"docs/solution/{ID}/2.md", True), (f"docs/solution/{ID}-questions.md", True),
                         ("docs/solution/INIT-TST-009/2.md", False),
                         ("../tst-api/docs/spec/INIT-TST-009/spec.md", False), ("docs/solution/INIT-TST-009.md", False),
                         (".claude/projects/x.jsonl", False), ("../tst-api/prayog-skills/tests/x.py", False)):
            rev.write_text(text.replace('"read": []', '"read": ' + json.dumps([read])))
            self.assertEqual("borrowed-answer" in lint(), not ok, read)

    def test_one_way_doors_are_the_owners_and_the_interface_is_the_catalogs(self):
        """#246 D5, D10: rollout and a breaking change are asked of their owner; api and version are checked."""
        lint = lambda: self.codes(solution_lint.lint(self.sol()))
        self.assertEqual(lint(), [])
        (self.design / "docs" / "solution" / f"{ID}-questions.md").write_text(ROLLOUT.replace("kind: rollout",
                                                                                         "kind: solution-design"))
        self.assertIn("unasked-owner-decision", lint())
        (self.design / "docs" / "solution" / f"{ID}-questions.md").write_text(ROLLOUT)
        self.contracts[0].update(breaking=True, compatibility="new-version")
        self.write_solution()
        self.assertIn("unasked-owner-decision", lint())
        self.contracts[0].update(breaking=False, compatibility="extension", api="tst-orders-api")
        self.write_solution()
        self.assertIn("unknown-api", lint())
        self.contracts[0].update(api="tst-items-api", version=3)
        self.write_solution()
        self.assertIn("stale-version", lint())

    def test_nothing_open_crosses_the_solution_gate(self):
        """A3: an open register entry and a spike not closed while its entry is open refuse the gate, blocking or
        not; a spike whose entry is handed on passes. The owner's review (solution-gaps) asks each, and every
        `[assumed]` fact a question rests on that the register does not hold."""
        from prayog.rules.papers import solution_gaps
        asm = {"id": "ASM-01", "assumption": "tst-web reads the bought list", "kind": "code", "evidence": "assumed",
               "kills_shape": False, "confirm_by": {"who": "tech-lead", "stage": "solution"}, "status": "open"}
        spike = {"id": "SPK-1", "question": "does the store keep order?", "blocking": False, "status": "open",
                 "closes": ["ASM-01"]}
        self.design_extra = {"assumptions": [asm], "spikes": [spike]}
        self.write_solution()
        gate = lambda: self.codes(solution_gate.gate(ID, "initiative", self.design, "solution"))
        self.assertIn("assumption-open-at-gate", gate())
        self.assertIn("open-spike", gate(), "a non-blocking spike is open too")
        self.assertEqual({solution_gaps.entry_from(e) for e in solution_gaps.sweep(self.sol())["entries"]},
                         {"review open-assumption ASM-01", "review open-spike SPK-1"})
        self.design_extra = {"assumptions": [dict(asm, status="carried", confirm_by={"who": "tech-lead",
                                                                                     "stage": "spec"},
                                                  if_false="tst-web adds the list",
                                                  status_note="the spec lane reads tst-web")], "spikes": [spike]}
        self.write_solution()
        self.assertEqual(gate(), ["unasked-consumer"], "handed to a later lane: the spike's entry is not open here")
        log = self.design / "docs" / "solution" / f"{ID}-questions.md"
        log.write_text(ROLLOUT.replace("- raiser: tech-lead\n", "- rests-on: tst-web pages by date [assumed]\n"
                                                                  "- raiser: tech-lead\n", 1))
        self.assertIn(f"review assumed-rests-on {ID}-questions-Q9",
                      {solution_gaps.entry_from(e) for e in solution_gaps.sweep(self.sol())["entries"]})
        self.assertIn("review-unresolved", gate())

    def test_a_fact_carried_to_impact_is_settled_there(self):
        """#246 D11: the PRD may carry a code fact to the first step that reads the code."""
        from prayog.rules.papers import impact as impact_lint
        prd = self.meta / "docs" / "prd" / f"{ID}.md"
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text("# PRD\n\n## manifest\n\n```json\n" + json.dumps({"assumptions": [
            {"id": "ASM-03", "status": "carried", "kind": "code", "confirm_by": {"stage": "impact", "who": "tech-lead"}}]}) + "\n```\n")
        impact = self.design / "docs" / "impact" / f"{ID}.md"
        self.assertIn("assumption-unclosed", self.codes(impact_lint.lint(impact)))
        impact.write_text(impact.read_text().replace("# map-impact", "# map-impact\n\nASM-03 holds: tst-api emits it."))
        self.assertIn("assumption-unclosed", self.codes(impact_lint.lint(impact)), "naming it is not closing it")
        closed = {"id": "ASM-03", "assumption": "tst-api emits the event", "kind": "code", "evidence": "observed",
                  "kills_shape": False, "confirm_by": {"stage": "impact", "who": "tech-lead"}, "status": "confirmed",
                  "status_note": "tech-lead read tst-api src/events.py:12"}
        text = impact.read_text()
        block = re.search(r"```json\n(.*?)\n```", text, re.S)
        m = json.loads(block.group(1))
        m["assumptions"] = [closed]
        impact.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])
        self.assertNotIn("assumption-unclosed", self.codes(impact_lint.lint(impact)))
        m["assumptions"] = [dict(closed, status="open")]
        impact.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])
        self.assertIn("assumption-unclosed", self.codes(impact_lint.lint(impact)))

    def test_a_change_over_the_appetite_is_the_pms_call(self):
        """#246 D9, walk 216 (L8): the PM's budget is appetite (waves, by); the map names the waves the change needs,
        and an overrun is the PM's — bring in (called out for the gate) or cut / later (the PRD is rejected)."""
        from prayog.rules.papers import impact as impact_lint
        prd = self.meta / "docs" / "prd" / f"{ID}.md"
        prd.parent.mkdir(parents=True, exist_ok=True)
        prd.write_text("# PRD\n\n## manifest\n\n```json\n" + json.dumps({"budget": {"waves": 1, "by": "Q3"}})
                       + "\n```\n")
        impact = self.design / "docs" / "impact" / f"{ID}.md"
        lint = lambda: self.codes(impact_lint.lint(impact))
        self.assertIn("over-appetite", lint())          # no waves named against the appetite
        (self.design / "docs" / "impact" / f"{ID}-questions.md").write_text(
            "## Q1 — Two waves against one · round 1, 1 of 1\n\n- question: Bring the second wave in?\n"
            "- raiser: tech-lead\n- kind: scope-change\n- blocks: true\n- answer: A — bring in\n"
            "- answered-by: owner\n")

        def write(waves, choice=None, outcome="pass", called=False):
            text = impact.read_text()
            head, body = text.split("```json\n", 1)
            m = json.loads(body.split("\n```", 1)[0])
            m["waves"] = waves
            m.pop("over_appetite", None)
            if choice:
                m["over_appetite"] = {"q": "Q1", "choice": choice, "cost": {"waves": 1}}
            m["callouts"] = [{"source": "prd", "what": "a second wave beyond the appetite",
                              "effect": "ships a wave later"}] if called else []
            m["handoff"] = {"stage": "map-impact", "outcome": outcome}
            impact.write_text(head + "```json\n" + json.dumps(m) + "\n```\n")
        write(1)
        self.assertNotIn("over-appetite", lint())       # fits
        write(2)
        self.assertIn("over-appetite", lint())          # the PM is not asked
        write(2, "bring-in")
        self.assertIn("over-appetite", lint())          # not called out
        write(2, "bring-in", called=True)
        self.assertNotIn("over-appetite", lint())
        write(2, "cut")
        self.assertIn("over-appetite", lint())          # a cut changes the signed PRD: the lane stops
        write(2, "cut", outcome="failed")
        self.assertNotIn("over-appetite", lint())

    def test_the_judges_evidence_is_read_back(self):
        """#246 D12: quotes, out challenges and citations are read back, never taken on the judge's word."""
        rev = self.design / "docs" / "solution" / f"{ID}-review.md"
        lint = lambda: self.codes(solution_review_lint.lint(rev))
        self.write_review(outs=[{"repo": "tst-billing", "verdict": "agree", "note": "x"}])
        self.assertIn("unchallenged-out", lint())
        self.write_review(outs=[{"repo": "tst-billing", "verdict": "agree", "note": "x", "searched": ["invoice"]}])
        self.assertIn("out-contradicted", lint())
        self.write_review(outs=[{"repo": "tst-billing", "verdict": "disagree", "note": "x", "evidence": [
            {"at": "tst-billing@" + "0" * 40, "path": "src/inv.py", "line": 1, "quote": "def invoice()"}]}],
            action="impact")
        self.assertIn("unverified-evidence", lint())
        self.write_review()
        rev.write_text(rev.read_text().replace('"quote": "x"', '"quote": "every requirement is covered"', 1))
        self.assertIn("unquoted-verdict", lint())


if __name__ == "__main__":
    unittest.main()


class ArtifactAt(unittest.TestCase):
    def test_a_path_is_its_most_specific_artifact(self):
        # {id} matches `INIT-TST-001-review` too: the review, questions and packet are never the solution
        for rel, art in ((f"docs/solution/{ID}.md", "solution"), (f"docs/solution/{ID}-review.md", "solution-review"),
                         (f"docs/solution/{ID}-decisions.md", "solution-decisions"),
                         (f"docs/impact/{ID}-questions.md", "impact-questions"),
                         (f"docs/plan/{ID}-review.md", "plan-review")):
            self.assertEqual(pm.artifact_at(Path("/m") / rel), art, rel)


class SpecLaneReads(unittest.TestCase):
    def test_the_spec_lane_may_read_what_it_is_told_to_ground_on(self):
        from prayog import manifest as pm
        reads = ["../tst-design/docs/solution/INIT-TST-001.md", "../tst-design/docs/impact/INIT-TST-001.md",
                 "contracts/INIT-TST-001-CTR-01/v1/contract.md", "../tst-api/contracts/CTR-02/v1/openapi.yaml"]
        self.assertEqual(pm.read_scope(reads, pm.DESIGN_READS, "INIT-TST-001", design="tst-design"), [])

    def test_the_design_read_is_the_programmes_design_repo_not_a_name_pattern(self):
        """`../{design}/` is the repo programme.json gives the role solution-design; the meta repo, another
        `*-design` folder, or no design repo, is out."""
        from prayog import manifest as pm
        read = ["../hub/docs/solution/INIT-TST-001.md"]
        self.assertEqual(pm.read_scope(read, pm.DESIGN_READS, "INIT-TST-001", design="hub"), [])
        for other in ("other-design", "meta"):
            self.assertTrue(pm.read_scope([f"../{other}/docs/solution/INIT-TST-001.md"], pm.DESIGN_READS,
                                          "INIT-TST-001", meta="meta", design="hub"))
        self.assertTrue(pm.read_scope(read, pm.DESIGN_READS, "INIT-TST-001", meta="hub"))
        self.assertTrue(pm.read_scope(read, pm.DESIGN_READS, "INIT-TST-001"))


class RepoLayout(unittest.TestCase):
    def test_the_layout_is_the_stacks_and_names_no_source_roots(self):
        """Code is read anywhere in the repo (pm.read_scope): no stack names where a repo keeps its code."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / ".harness").mkdir()
            (Path(d) / ".harness" / "profile.yaml").write_text("profile: python-backend\n")
            got = pm.layout(Path(d))
            self.assertIn("adr_dir", got)
            self.assertNotIn("source_roots", got)

    def test_a_repos_own_code_is_readable_at_any_depth_but_not_another_items_papers(self):
        self.assertEqual(pm.read_scope(["notify/mail.py", "app/orders/[id]/page.tsx", "docs/grounding/INIT-TST-001/solution.md"],
                                       [], "INIT-TST-001", repo_wide=True), [])
        for r in ("docs/spec/INIT-TST-002/spec.md", "prayog-skills/bin/prayog check", ".claude/projects/x.jsonl"):
            self.assertTrue(pm.read_scope([r], [], "INIT-TST-001", repo_wide=True), r)


class NoLaneWritesIntoASignedPrd(unittest.TestCase):
    """#248: a later lane rejects a signed PRD, it never writes into it — no grounding or spec-review decision,
    and write-prd reads no service repo."""

    def test_a_later_lanes_decision_in_a_prd_is_refused(self):
        from prayog.rules.papers import prd as prd_lint
        from prayog import manifest as pm
        self.assertNotIn("grounding", pm.source_stages())
        self.assertNotIn("spec-review", pm.source_stages())
        self.assertTrue(pm.read_scope(["../x-web/docs/spec/INIT-TST-001/review.md"], prd_lint.READ_SCOPE,
                                      "INIT-TST-001"))
        self.assertTrue(pm.read_scope(["../x-api/docs/grounding/INIT-TST-001/questions.md"], prd_lint.READ_SCOPE,
                                      "INIT-TST-001"))
