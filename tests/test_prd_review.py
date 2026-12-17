"""The owner's review of the promoted PRD (gap closure, /resolve-decisions): the sweep finds what the chosen shape
leaves open; the gate refuses until the PRD records a resolved review that asked every gap; the packet's review
entries are real questions; a role the registry lacks is a warning, never a refusal."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "eval"))
sys.path.insert(0, str(ROOT / "tests"))
from prayog.commands import frontier
import planted  # noqa: E402
from prayog import manifest as pm
from prayog.rules.gates import prd as prd_gate
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import prd_review
from prayog.rules.papers import questions as questions_lint

ID = "INIT-FX-030"
WALK = ROOT / "evals" / "planted" / "review" / "base"   # a promoted walk, not yet reviewed


def manifest_edit(path: Path, change) -> None:
    text = path.read_text()
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    m = json.loads(block.group(1))
    change(m)
    path.write_text(text[:block.start(1)] + json.dumps(m, indent=2) + text[block.end(1):])


from support import git  # noqa: E402
class Base(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.ws = self.d / "fx-meta"
        shutil.copytree(WALK, self.ws)
        self.prd = self.ws / "docs" / "prd" / f"{ID}.md"
        self.packet = self.ws / "docs" / "readiness" / ID / "decisions.md"

    def tearDown(self):
        shutil.rmtree(self.d)

    def checks(self):
        return [f"{e['check']} {e['ref']}" for e in prd_review.sweep(self.prd)["entries"]]

    def record(self, entries=None, status="resolved"):
        found = prd_review.sweep(self.prd)["entries"] if entries is None else entries
        rv = {"cycle": 1, "status": status, "entries": [
            {"q": f"Q{i + 1}", "from": prd_review.entry_from(e), "answer": "A"} for i, e in enumerate(found)],
            "comments": []}
        manifest_edit(self.prd, lambda m: m.__setitem__("review", rv))


class Sweep(Base):
    def test_a_con_of_the_chosen_option_not_carried_is_an_entry(self):
        manifest_edit(self.prd, lambda m: m.__setitem__("callouts", []))
        self.assertIn("unowned-con Q2-A", self.checks())

    def test_a_con_carried_as_a_promote_callout_is_not(self):
        self.assertNotIn("unowned-con Q2-A", self.checks())

    def test_an_option_letter_is_not_a_reason(self):
        manifest_edit(self.prd, lambda m: m["promote"].__setitem__("why", "A"))
        self.assertIn("reason-not-given Q2", self.checks())

    def test_the_owners_reason_passes(self):
        self.assertNotIn("reason-not-given Q2", self.checks())

    def test_a_guardrail_is_always_judged_against_the_shape(self):
        self.assertIn("guardrail-fit success", self.checks())

    def rival(self, flow: dict | None = None, kill: bool = False) -> None:
        """Candidate 2, not chosen: the PRD plus a flow the chosen shape dropped, ASM-01 its kill assumption or not."""
        cdir = self.prd.parent / ID
        cdir.mkdir(exist_ok=True)
        (cdir / "2.md").write_text(self.prd.read_text())
        manifest_edit(cdir / "2.md", lambda m: (m.__setitem__("data_flows", [flow] if flow else []),
                                                m["assumptions"][0].__setitem__("kills_shape", kill)))
        manifest_edit(self.prd, lambda m: m["assumptions"][0].__setitem__("kills_shape", False))

    FLOW = {"data": "the visitor fingerprint", "from": "client", "to": "server-store", "who_can_see": "nobody",
            "retention": "a day", "basis": "consent", "decision": "PDC-01"}

    def test_an_assumption_a_dropped_item_names_by_id_is_moot(self):
        self.rival({**self.FLOW, "basis": "consent (ASM-01)"})
        self.assertIn("moot-assumption ASM-01", self.checks())

    def test_another_candidates_kill_assumption_is_moot(self):
        self.rival(kill=True)
        self.assertIn("moot-assumption ASM-01", self.checks())

    def test_shared_words_alone_are_not_moot(self):
        """Walk 5b D3: four live assumptions flagged for sharing one word with the dropped rival."""
        manifest_edit(self.prd, lambda m: m["assumptions"][0].__setitem__(
            "from_outline", "storing the visitor fingerprint is acceptable"))
        self.rival(self.FLOW)
        self.assertNotIn("moot-assumption ASM-01", self.checks())

    def test_a_rival_whose_bet_is_not_an_assumption(self):
        manifest_edit(self.prd, lambda m: m["promote"].__setitem__("chosen_n", 2))
        manifest_edit(self.ws / "docs" / "readiness" / ID / "report.md", lambda m: m.__setitem__("red_team", {
            "verdict": "RIVAL", "rival_shape": "x", "same_job": True, "removes_cost": "y",
            "assumption": "visitors accept a slower lookup"}))
        self.assertIn("rival-bet-missing red-team", self.checks())


class Gate(Base):
    def refusals(self):
        return [r for r in prd_gate.gate(ID, "initiative", self.ws, "prd") if r.startswith("review-unresolved")]

    def test_no_review_is_refused_naming_the_human_skill(self):
        r = self.refusals()
        self.assertEqual(len(r), 1, r)
        self.assertIn("/resolve-decisions INIT-FX-030, a human skill", r[0])
        self.assertIn("guardrail-fit success", r[0])

    def test_a_resolved_review_that_asked_every_gap_passes(self):
        self.record()
        self.assertEqual(self.refusals(), [])

    def test_a_review_that_missed_a_gap_is_refused(self):
        self.record([e for e in prd_review.sweep(self.prd)["entries"] if e["check"] != "guardrail-fit"])
        r = self.refusals()
        self.assertTrue(r and "review guardrail-fit success" in r[0], r)

    def test_an_open_review_is_refused(self):
        self.record(status="awaiting-owner")
        self.assertTrue(self.refusals())

    def test_a_malformed_review_record_is_refused(self):
        manifest_edit(self.prd, lambda m: m.__setitem__("review", {"status": "resolved"}))
        self.assertTrue(any(e.startswith("bad-review") for e in prd_lint.lint(self.prd)))


class NextSteps(Base):
    def test_after_promote_the_next_step_is_the_owners_review(self):
        from test_frontier import git as fgit, repo
        (self.d / "w").mkdir()
        meta = repo(self.d / "w", "fx-meta", {".prayog/programme.json": "{}\n"})
        fgit(meta, "switch", "-q", "-c", "initiative/INIT-FX-030")
        shutil.copytree(self.ws / "docs", meta / "docs", dirs_exist_ok=True)
        fgit(meta, "add", "-A")
        fgit(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "promoted")
        box = frontier.render(frontier.Frontier(meta, ID, "initiative").run())
        self.assertIn("Run /resolve-decisions INIT-FX-030", box)
        self.assertIn("in person — a human skill", box)
        return meta

    def test_an_uncommitted_review_names_resolve_decisions_and_its_papers(self):
        """The commit line names the step that changed the papers, not the step that owns the PRD; once the
        PRD records the review, /resolve-decisions is done in the lane."""
        meta = self.test_after_promote_the_next_step_is_the_owners_review()
        self.packet.write_text("---\ncontract-version: 3\nskill: resolve-decisions\n---\n# Decisions\n\n"
                               "- status: resolved\n- cycle: 1\n- checked-at: 2026-12-15T00:00:00Z\n"
                               + ENTRY.replace("ROLE", "legal"))
        self.record()
        shutil.copytree(self.ws / "docs", meta / "docs", dirs_exist_ok=True)
        box = frontier.render(frontier.Frontier(meta, ID, "initiative").run())
        self.assertIn(f"- Commit first: /resolve-decisions changed docs/prd/{ID}.md, "
                      f"docs/readiness/{ID}/decisions.md", box)
        self.assertNotIn("Run /resolve-decisions", box)
        self.assertIn("/resolve-decisions.", box.split("- Done in the pm lane: ")[1])
        self.assertIn("- Then run /open-pr INIT-FX-030 in fx-meta", box)

    def test_a_packet_left_untracked_after_the_prd_is_committed_is_still_a_commit(self):
        """No step's check owns the packet: whatever paper of the item is uncommitted is a commit first, named
        by the step that wrote it."""
        meta = self.test_after_promote_the_next_step_is_the_owners_review()
        self.packet.write_text("---\ncontract-version: 3\nskill: resolve-decisions\n---\n# Decisions\n\n"
                               "- status: resolved\n- cycle: 1\n- checked-at: 2026-12-15T00:00:00Z\n"
                               + ENTRY.replace("ROLE", "legal"))
        self.record()
        shutil.copytree(self.ws / "docs", meta / "docs", dirs_exist_ok=True)
        from test_frontier import git as fgit
        fgit(meta, "add", f"docs/prd/{ID}.md")
        fgit(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "the reviewed PRD only")
        box = frontier.render(frontier.Frontier(meta, ID, "initiative").run())
        self.assertIn(f"- Commit first: /resolve-decisions changed docs/readiness/{ID}/decisions.md in fx-meta", box)
        self.assertNotIn("- Run /open-pr", box)  # the commit comes first


ENTRY = """
## Q1 — The reason for the choice · review 1, 1 of 1

- question: Why did you promote candidate 1?
- scenario: The PRD records the option letter as the reason.
- example: candidate 1, because the shared screen must stay clean
- recommendation: A — the gate signer reads the reason; a letter tells them nothing.
- rests-on: promote.why is the letter [observed: docs/prd/INIT-FX-030.md]
- options:

| option | text | edit | pros | cons |
|---|---|---|---|---|
| **A** | Write the reason | change: promote.why to the owner's words; targets: promote | the signer sees why | none |
| **B** | Keep the letter | none | quick | the reason is lost |

- raiser: resolve-decisions
- from: review reason-not-given Q2
- blocks: true
- kind: promote
- answer: A — candidate 1, because the shared screen must stay clean
- answered-by: owner
- declared-by: ROLE
- round: 1
- applies-to: 1
"""


CHAT_ENTRY = """## Q1 — The reason for the choice · round 1, 1 of 1

Why did you promote candidate 1?

**When:** The PRD records the option letter as the reason.

| | Choice | Pros | Cons | Edit |
|---|---|---|---|---|
| **A** | Write the reason | the signer sees why | none | change: promote.why to the owner's words; targets: promote |
| **B** | Keep the letter | quick | the reason is lost | none |

**Example to paste:** candidate 1, because the shared screen must stay clean

**Recommendation:** A
**Why:** the gate signer reads the reason and a letter tells them nothing
**Rests on:** promote.why is the letter [observed: docs/prd/INIT-FX-030.md]
**Decision:** promote — the product manager's

Reply **A**, **B**, or your own words. I'll wait.
"""


class Packet(Base):
    def write(self, entry: str):
        self.packet.write_text("---\ncontract-version: 3\nskill: run-readiness\n---\n# Decisions\n\n"
                               "- status: resolved\n- cycle: 1\n- checked-at: 2026-12-15T00:00:00Z\n" + entry)

    def lint(self):
        pm.warnings()
        errs = questions_lint.lint(self.packet)
        return errs, pm.warnings()

    def test_a_gap_with_no_review_question_is_refused(self):
        manifest_edit(self.prd, lambda m: m["promote"].__setitem__("why", "A"))
        self.write(ENTRY.replace("from: review reason-not-given Q2", "from: review guardrail-fit success")
                   .replace("ROLE", "legal"))
        errs, _ = self.lint()
        self.assertTrue(any(e.startswith("unreviewed-gap: reason-not-given Q2") for e in errs), errs)

    def test_a_review_option_without_its_edit_is_refused(self):
        self.write(ENTRY.replace("| none | quick |", "|  | quick |").replace("ROLE", "legal"))
        errs, _ = self.lint()
        self.assertTrue(any(e.startswith("bad-review-entry: Q1 options need an edit") for e in errs), errs)

    def test_a_review_question_recorded_through_ask_keeps_its_edit_column(self):
        """walk 5: prayog ask, the packet's only writer, folded the edit into cons, so no review could pass."""
        body = (CHAT_ENTRY + "\n<!-- meta\nraiser: resolve-decisions\nblocks: true\nround: 1\napplies-to: 1\n"
                "from: review reason-not-given Q2\n-->\n")
        self.write("")  # the packet's header; the entry goes in through prayog ask, as /resolve-decisions writes it
        r = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ask", "record", str(self.packet), "--open"],
                           input=body, capture_output=True, text=True)
        q = pm.question_blocks(self.packet.read_text(encoding="utf-8"))[0]
        self.assertEqual(q["option_parts"]["A"]["edit"], "change: promote.why to the owner's words; targets: promote")
        self.assertEqual(q["option_parts"]["B"]["cons"], "the reason is lost")
        self.assertFalse([e for e in r.stdout.splitlines() if "bad-review-entry" in e], r.stdout)

    def test_a_resolved_review_the_prd_does_not_record_is_refused(self):
        self.write(ENTRY.replace("ROLE", "legal"))
        errs, _ = self.lint()
        self.assertTrue(any(e.startswith("review-unrecorded") for e in errs), errs)

    def test_a_role_the_registry_lacks_warns_and_never_refuses(self):
        self.write(ENTRY.replace("ROLE", "securty-engineer"))
        errs, warns = self.lint()
        self.assertFalse([e for e in errs if "securty" in e], errs)
        self.assertTrue(any("unknown-role" in w and "did you mean security-engineer" in w for w in warns), warns)

    def test_legal_is_a_registry_role(self):
        self.write(ENTRY.replace("ROLE", "legal"))
        _, warns = self.lint()
        self.assertFalse([w for w in warns if "unknown-role" in w], warns)


class SharedPacket(Base):
    """The review lives in the readiness packet; readiness never routes its entries as its own owner decisions."""

    def test_a_review_entry_of_kind_promote_is_not_the_promote_answer(self):
        self.packet.write_text("---\ncontract-version: 3\nskill: resolve-decisions\n---\n# Decisions\n\n"
                               "- status: resolved\n- cycle: 1\n- checked-at: 2026-12-15T00:00:00Z\n"
                               + ENTRY.replace("ROLE", "legal"))
        self.record()
        out = prd_gate.gate(ID, "initiative", self.ws, "prd")
        self.assertFalse([r for r in out if "promote-unasked" in r or "wrong-next-step" in r], out)

    def test_the_reviewed_reason_replaces_the_letter(self):
        manifest_edit(self.prd, lambda m: m["promote"].__setitem__("why", "A"))
        self.assertIn("reason-not-given Q2", self.checks())
        manifest_edit(self.prd, lambda m: m["promote"].__setitem__("why", "the shared screen must stay clean"))
        self.record([{"check": "reason-not-given", "ref": "Q2"}])
        self.assertNotIn("reason-not-given Q2", self.checks())
        self.assertFalse([e for e in prd_lint.lint(self.prd) if "promote-mismatch: promote.why" in e])


class Declared(Base):
    def test_a_declared_close_needs_its_role(self):
        manifest_edit(self.prd, lambda m: m["assumptions"][0].update(evidence="declared"))
        self.assertTrue(any(e.startswith("declared-without-role: ASM-01") for e in prd_lint.lint(self.prd)))

    def test_a_declared_close_with_its_role_is_evidence(self):
        manifest_edit(self.prd, lambda m: m["assumptions"][0].update(evidence="declared", declared_by="legal"))
        errs = prd_lint.lint(self.prd)
        self.assertFalse([e for e in errs if "declared" in e or "unevidenced-close" in e], errs)


class PlantedReview(unittest.TestCase):
    def test_the_planted_gap_is_found_by_the_sweep_and_scored_from_the_packet(self):
        spec = json.loads((ROOT / "evals" / "planted" / "review" / "unowned-con.json").read_text())
        with tempfile.TemporaryDirectory() as d:
            target = planted.build(spec, ROOT, Path(d))
            self.assertIn("unowned-con", [e["check"] for e in prd_review.sweep(target)["entries"]])
            packet = planted.report_path(spec, Path(d), ID)
            self.assertFalse(planted.detected(spec, packet)["detected"])
            packet.write_text(ENTRY.replace("ROLE", "legal").replace("review reason-not-given Q2", "review unowned-con Q2-A"))
            self.assertTrue(planted.detected(spec, packet)["detected"])


if __name__ == "__main__":
    unittest.main()
