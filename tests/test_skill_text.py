"""What a skill tells the person running it at the points the contract cannot check by itself."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class TextTest(unittest.TestCase):
    def test_a_role_profile_mounts_the_skills_that_run_on_its_repo_only(self) -> None:
        """meta-pm mounts the PM lane, solution-design the design lanes (by each node's profile), both the shared ops
        skills; a design skill on meta, or a design repo missing one, is refused."""
        import json
        from unittest import mock
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
        errors: list[str] = []
        prove_skills.prove_role_profiles(lock, errors)
        self.assertEqual(errors, [])
        real = prove_skills.profile_skills
        moved = lambda name: ([*real(name), "map-impact"] if name == "meta-pm"  # noqa: E731
                              else [s for s in real(name) if s != "plan-build"])
        with mock.patch.object(prove_skills, "profile_skills", moved):
            prove_skills.prove_role_profiles(lock, errors)
        self.assertIn("profiles/meta-pm.yaml mounts map-impact, which runs on the solution-design repo", errors)
        self.assertIn("profiles/solution-design.yaml missing plan-build, a skill that runs on the solution-design "
                      "repo", errors)

    def test_the_solution_lane_skills_carry_their_stages_and_nothing_of_the_pm_lane(self) -> None:
        """The solution lane by stage: each skill carries its rules; the judge never scores a rival or asks the
        promote question; no solution skill names the rival flag or a PM-lane step, paper or id."""
        import tempfile
        from unittest import mock
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        texts = {n: (ROOT / "skills" / n / "SKILL.md").read_text(encoding="utf-8") for n in prove_skills.SOLUTION_SKILLS}
        errors: list[str] = []
        prove_skills.prove_solution_lane(texts, errors)
        self.assertEqual(errors, [])
        for name, old, new, code in (
                ("write-solution-red", "unanchored-attack", "unanchored", "'unanchored-attack'"),
                ("evaluate-solution", "X4 reversibility", "X4 reversal", "'X4 reversibility'"),
                ("review-solution", "judged-before-resolved", "judged", "'judged-before-resolved'"),
                ("review-solution", "## Rows", "Score the rival on the rows.\n\n## Rows", "'rival'"),
                ("review-solution", "## Rows", "Ask solution-choice.\n\n## Rows", "'solution-choice'")):
            with self.subTest(name=name, code=code):
                errors = []
                prove_skills.prove_solution_lane({**texts, name: texts[name].replace(old, new)}, errors)
                self.assertTrue(any(code in e for e in errors), errors)
        with tempfile.TemporaryDirectory() as d:
            for n in prove_skills.SOLUTION_SKILLS:
                (Path(d) / "skills" / n).mkdir(parents=True)
            for rel, text in (("write-solution/SKILL.md", "launch /write-solution {id} --rival"),
                              ("evaluate-solution/SKILL.md", "as docs/readiness/{id}/evaluation.md"),
                              ("review-solution/references/x.md", "the PM decides")):
                (Path(d) / "skills" / rel).parent.mkdir(parents=True, exist_ok=True)
                (Path(d) / "skills" / rel).write_text(text)
            errors = []
            with mock.patch.object(prove_skills, "ROOT", Path(d)):
                prove_skills.prove_solution_lane(texts, errors)
            for rel in ("write-solution/SKILL.md", "evaluate-solution/SKILL.md", "review-solution/references/x.md"):
                self.assertTrue(any(f"skills/{rel}: line 1 names" in e for e in errors), (rel, errors))

    def test_no_design_skill_places_a_design_paper_in_the_meta_repo(self) -> None:
        """The impact map, solution and plan live in the solution-design repo: no design-lane skill (nor a skill that
        reads them, nor references/sources.md) places one in the meta repo; the PRD and programme.json stay meta's."""
        import tempfile
        from unittest import mock
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errors: list[str] = []
        prove_skills.prove_design_home(errors)
        self.assertEqual(errors, [])
        names = {f.relative_to(ROOT).parts[1] for f in prove_skills.design_home_files()
                 if f.relative_to(ROOT).parts[0] == "skills"}
        self.assertTrue({"map-impact", "plan-build", "review-plan", "write-contract", "review-contract",
                         "ground-solution", "write-spec", "review-spec"} <= names, names)
        for line, refused in (("| the solution (`docs/solution/{id}.md`) | yes | the meta repo |", True),
                              ("Writes docs/plan/{id}.md in the meta clone.", True),
                              ("When the item has a signed solution at meta, ground on it.", True),
                              ('{"artifact": "impact", "repo": "<meta-repo>", "path": "docs/impact/X.md"}', True),
                              ("| the impact map | context | the solution-design repo |", False),
                              ("| the PRD (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |", False),
                              ("| `.prayog/programme.json` | context | the meta repo |", False)):
            with self.subTest(line=line), tempfile.TemporaryDirectory() as d:
                f = Path(d) / "skills" / "map-impact" / "SKILL.md"
                f.parent.mkdir(parents=True)
                f.write_text(f"# x\n\n{line}\n")
                errors = []
                with mock.patch.object(prove_skills, "ROOT", Path(d)):
                    prove_skills.prove_design_home(errors)
                self.assertEqual(any("skills/map-impact/SKILL.md: line 3 places a design paper" in e for e in errors),
                                 refused, errors)

    def test_no_skill_carries_the_removed_governance(self) -> None:
        """Signing is the decider approving the pull request: no /sign-gate, attestation, repair, gate label or
        shortcut in a skill or a reference."""
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        for word, text in (("/sign-gate", "Then run /sign-gate prd."), ("attest", "the attestation block"),
                           ("--repair", "prayog x --repair"), ("{gate}/approved", "add spec/approved"),
                           ("{gate}/approved", "the {gate}/approved label"), ("shortcut", "on the Shortcut flow"),
                           ("LEARN", "one LEARN row"), ("LEARN", "docs/records/x/learnings.yaml")):
            with self.subTest(word=word, text=text):
                errors: list[str] = []
                prove_skills.prove_minimal_governance("x", text, errors)
                self.assertTrue(any(repr(word) in e for e in errors), errors)
        errors = []
        prove_skills.prove_minimal_governance("x", "the latest head; wave/accepted; task/verified", errors)
        self.assertEqual(errors, [])
        self.assertFalse((ROOT / "skills" / "sign-gate").exists())
        self.assertFalse((ROOT / "skills" / "check-stale").exists())

    def test_no_design_skill_names_a_ledger(self) -> None:
        """The signed solution claims an interface's version and the provider's integration branch publishes it:
        a design-lane skill (or its references) naming a ledger is refused; the review loops' round ledger, and a
        skill of another lane, are not."""
        import json
        import tempfile
        from unittest import mock
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
        errors: list[str] = []
        prove_skills.prove_no_contract_ledger(lock, errors)
        self.assertEqual(errors, [])
        with tempfile.TemporaryDirectory() as d:
            for rel, text in (("write-solution/references/s.md", "Claim each version in the Ledger."),
                              ("review-plan/SKILL.md", "the round ledger (escalation.md)"),
                              ("review-spec/SKILL.md", "4. **Ledger** — one round across the package")):
                (Path(d) / "skills" / rel).parent.mkdir(parents=True, exist_ok=True)
                (Path(d) / "skills" / rel).write_text(text)
            with mock.patch.object(prove_skills, "ROOT", Path(d)):
                prove_skills.prove_no_contract_ledger(lock, errors)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("skills/write-solution/references/s.md: line 1 names a ledger", errors[0])
            errors = []
            with mock.patch.object(prove_skills, "ROOT", Path(d)), \
                    mock.patch.object(prove_skills, "DESIGN_LANES", ("solution", "design")):
                prove_skills.prove_no_contract_ledger(lock, errors)
            self.assertIn("DESIGN_LANES: 'design' is not a lane of the contract", errors)

    def test_build_task_learns_the_harness_from_grounding_not_a_layout(self) -> None:
        """#27: no web-stack harness words, no fixed tests/ folder."""
        text = (ROOT / "skills" / "build-task" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Learn the test harness from the grounding report's `harness`", text)
        self.assertNotIn("app factory", text)

    def test_no_text_tells_a_skill_to_write_handoff_next(self) -> None:
        """walk 216 (L6): five skills said `{stage, outcome, next}` while the check refuses `next`."""
        import re
        bad = [f"{p.relative_to(ROOT)}:{i}" for p in [*ROOT.glob("skills/**/*.md"), *ROOT.glob("references/*.md")]
               for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
               if "handoff" in line and re.search(r"outcome, next\}|`next` (is|from) the workflow", line)]
        self.assertEqual(bad, [])

    def test_triage_turns_an_ask_given_as_text_into_the_intake(self) -> None:
        """manual rc.9.1 walk: a pasted brief with a forge remote had no step; the agent filed an issue by itself."""
        text = (ROOT / "skills" / "triage-item" / "SKILL.md").read_text(encoding="utf-8")
        sec = text.split("### An ask given as text", 1)[1].split("\n### ", 1)[0]
        self.assertIn("file the intake issue", sec)
        self.assertIn("the number of the issue this run files", sec)
        self.assertIn("§ Local programme", sec)

    def test_triage_takes_an_issue_link_or_intake_text_onto_one_intake(self) -> None:
        """Every delivery kind starts at /triage-item, from an issue link or from intake text; both reach the
        same intake. A triage-item without either entry, or without the convergence, is refused."""
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        text = (ROOT / "skills" / "triage-item" / "SKILL.md").read_text(encoding="utf-8")
        errors: list[str] = []
        prove_skills.prove_triage_item(text, errors)
        self.assertEqual(errors, [])
        for gone in ("**issue link**", "**intake text**", "converge on the same intake"):
            with self.subTest(gone=gone):
                errors = []
                prove_skills.prove_triage_item(text.replace(gone, "an ask"), errors)
                self.assertTrue(any("issue link" in e and "intake text" in e for e in errors), errors)

    def test_every_judge_cites_the_assumptions_reference(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        for name in prove_skills.ASSUMPTION_JUDGES:
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(name=name):
                errors: list[str] = []
                prove_skills.prove_cites_assumptions(name, text, errors)
                self.assertEqual(errors, [])
                prove_skills.prove_cites_assumptions(name, text.replace("references/assumptions.md", "x"), errors)
                self.assertTrue(errors)

    def test_a_pull_request_names_its_tickets_and_never_closes_one(self) -> None:
        """/open-pr writes the item, repo, wave and task lines; no skill or reference writes a closing keyword;
        /build-task cuts its branch linked to the task ticket."""
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        for bad in ("Closes #12", "fixes org/shop-api#3", "Resolves: `owner/repo#N`", "closed {owner}/{repo}#{n}"):
            with self.subTest(bad=bad):
                errors: list[str] = []
                prove_skills.prove_no_closing_keyword("x", f"Write `{bad}` in the description.", errors)
                self.assertTrue(errors and "closing keyword" in errors[0], errors)
        errors = []
        prove_skills.prove_no_closing_keyword("x", "item: owner/repo#N; the closed tickets; fix the #3 finding",
                                              errors)
        self.assertEqual(errors, [])
        text = (ROOT / "skills" / "forge" / "open-pr" / "SKILL.md").read_text(encoding="utf-8")
        for gone in ("`task: owner/repo#N`", "`wave: #N`", "`repo: #N`", "Never `Closes`"):
            with self.subTest(gone=gone):
                errors = []
                prove_skills.prove_open_pr(text.replace(gone, "x"), errors)
                self.assertTrue(errors, gone)
        build = (ROOT / "skills" / "build-task" / "SKILL.md").read_text(encoding="utf-8")
        errors = []
        prove_skills.prove_build_task(build.replace("Cut a task branch linked to its task ticket", "x"), errors)
        self.assertTrue(any("Cut a task branch" in e for e in errors), errors)

    def test_sync_board_writes_the_fields_links_and_close_reasons_and_is_the_only_closer(self) -> None:
        """/sync-board fills Lane, Contract and Order, adds the plan's blocked-by (ORDER-ONLY when refused) and the
        item's pull requests, closes with the plan's reason, and is the only closer; drop one and it is refused."""
        from unittest import mock
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        path = ROOT / "skills" / "forge" / "sync-board" / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        errors: list[str] = []
        prove_skills.prove_sync_board(errors)
        self.assertEqual(errors, [])
        real = Path.read_text
        for gone in ("prayog board-links deps", "ORDER-ONLY", "BODY-ONLY", "`unprovided`", "close_reason", "`Order`", "The only closer",
                     "schema_version: 3"):
            with self.subTest(gone=gone), mock.patch.object(
                    Path, "read_text", lambda self, *a, **k: real(self, *a, **k).replace(gone, "x")
                    if self == path else real(self, *a, **k)):
                errors = []
                prove_skills.prove_sync_board(errors)
                self.assertIn(f"sync-board: must carry {gone!r}", errors)

    def test_every_pm_step_reads_the_brief_as_sources_defines_it(self) -> None:
        """rewalk 216-ctx (G12): a file the person points at is part of the brief at every PM step."""
        self.assertIn("## The brief", (ROOT / "references" / "sources.md").read_text(encoding="utf-8"))
        for skill in ("write-outline", "write-prd", "run-readiness"):
            text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertRegex(text, r"`prayog-skills/references/sources\.md` § The\s+brief")

    def test_open_pr_readies_the_gate_for_its_decider(self) -> None:
        """/open-pr refuses unless the facts pass before the drop and the upstream gate merged, commits the drop,
        writes the upstream line and the decider summary, and requests the decider team."""
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        text = (ROOT / "skills" / "forge" / "open-pr" / "SKILL.md").read_text(encoding="utf-8")
        errors: list[str] = []
        prove_skills.prove_open_pr(text, errors)
        self.assertEqual(errors, [])
        for needle in prove_skills.OPEN_PR_NEEDLES:
            with self.subTest(needle=needle):
                errors = []
                cut = " ".join(text.split()).replace(" ".join(needle.split()), "")
                prove_skills.prove_open_pr(cut, errors)
                self.assertTrue(errors, needle)

    def test_a_skill_starts_by_citing_next_step_start_and_never_restates_it(self) -> None:
        """walk 216 (L15): no skill said to pass --model or to check its upstream; the start steps are next-step.md's."""
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errors: list[str] = []
        prove_skills.prove_start_cites_next_step("x", "## Job\n\nWrite it.\n", errors)
        self.assertTrue(any("does not start its run" in e for e in errors), errors)
        errors = []
        prove_skills.prove_start_cites_next_step(
            "x", "Follow `prayog-skills/references/next-step.md` § Start. Then run prayog session --model x.", errors)
        self.assertTrue(any("restates next-step.md § Start" in e for e in errors), errors)
        errors = []
        prove_skills.prove_start_cites_next_step("x", "Follow `prayog-skills/references/next-step.md` § Start.", errors)
        self.assertEqual(errors, [])
        start = (ROOT / "references" / "next-step.md").read_text(encoding="utf-8")
        self.assertIn("prayog session --model", start)

    def test_a_thin_brief_starts_with_a_discovery_round_one_question_at_a_time(self) -> None:
        """walk 216 (L16 S1): a thin brief asks the need-level checks first — no fixed all-in-one-message step."""
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errors: list[str] = []
        prove_skills.prove_thin_brief_discovery("Ask one question per turn.", errors)
        self.assertTrue(any("discovery round" in e for e in errors), errors)
        errors = []
        text = (ROOT / "skills" / "write-outline" / "SKILL.md").read_text(encoding="utf-8")
        prove_skills.prove_thin_brief_discovery(text, errors)
        self.assertEqual(errors, [])
        self.assertNotRegex(text.lower(), r"all (the )?questions in one message")

    def test_commit_workspace_reads_the_contract_and_rechecks_before_it_commits(self) -> None:
        """walk 216 (C1, C5, C7, C8): stale pin location, an unexplained envelope, a handoff it must not print."""
        skill = ROOT / "skills" / "forge" / "commit-workspace"
        text = " ".join((skill / "SKILL.md").read_text(encoding="utf-8").split())
        template = (skill / "references" / "output-template.md").read_text(encoding="utf-8")
        self.assertIn("steps.<step>.forge.commit_workspace", text)
        self.assertIn("prayog check <step> {id}", text)
        self.assertIn("`steps.<step>.produces`", text)
        self.assertIn("{id}: {the paper and its state} ({step})", text)
        for stale in ("workflow.yaml", "sdd-delivery/v", "emit `handoff:`"):
            self.assertNotIn(stale, text + template)

    def test_an_outcome_the_workflow_does_not_declare_is_refused(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        table = "## Outcome\n\n| Facts | `handoff.outcome` |\n|---|---|\n| a question is unanswered | `needs-input` |\n" \
                "| otherwise | `pass` |\n\n## Checks\n"
        errors: list[str] = []
        prove_skills.prove_outcomes_declared("x", table, {"pass": "y", "findings": "x", "failed": "stop"}, errors)
        self.assertTrue(any("writes `needs-input`, which the workflow does not declare" in e for e in errors), errors)
        self.assertTrue(any("declares `findings`" in e for e in errors), errors)
        errors = []
        prove_skills.prove_outcomes_declared("x", table, {"pass": "y", "needs-input": "x", "failed": "stop"}, errors)
        self.assertEqual(errors, [])
        judged = table.replace("## Outcome\n", "## Outcome (derived, never chosen)\n")
        self.assertEqual(prove_skills.outcome_table(judged), ["needs-input", "pass"])


if __name__ == "__main__":
    unittest.main()


class AskingIsCitedNotCopied(unittest.TestCase):
    """#247 U1/U4: the asking turn is defined once (question-message.md § Asking); every skill cites it."""

    def setUp(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        self.p = prove_skills

    def errors(self, text: str) -> list[str]:
        errs: list[str] = []
        self.p.prove_asks_cite_asking("x", text, errs)
        return errs

    def test_a_cited_ask_passes(self) -> None:
        self.assertEqual(self.errors("3. **Ask** (`prayog-skills/references/question-message.md` § Asking), one per "
                                     "turn; record each with `prayog ask record docs/x/{id}-questions.md`."), [])

    def test_an_ask_that_does_not_cite_the_section_is_refused(self) -> None:
        errs = self.errors("Ask the team, options with a recommendation (`references/question-message.md`).")
        self.assertTrue(any("does not cite `question-message.md` § Asking" in e for e in errs), errs)

    def test_a_copied_procedure_is_refused(self) -> None:
        errs = self.errors("Ask (`question-message.md` § Asking). **Never call a question tool** (no picker); "
                           "Q2 and every later question carry the full body.")
        self.assertEqual(sum("copies the asking procedure" in e for e in errs), 2, errs)

    def test_every_skill_is_under_the_guard(self) -> None:
        names = set(self.p.own_skill_texts())
        self.assertTrue({"correct-course", "setup-required-checks", "open-pr"} <= names, names)
        self.assertFalse(any(n in names for n in ("strategy-red-team", "two-axis-review")))


class RunEndIsCited(unittest.TestCase):
    """#247 U2/U3: every skill ends its run as next-step.md § End defines, and never restates it."""

    def errors(self, text: str) -> list[str]:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errs: list[str] = []
        prove_skills.prove_end_cites_next_step("x", text, errs)
        return errs

    def test_the_citation_passes(self) -> None:
        self.assertEqual(self.errors("## End of run\n\nFollow `prayog-skills/references/next-step.md` § End.\n"), [])

    def test_a_skill_without_it_is_refused(self) -> None:
        self.assertTrue(any("does not end its run" in e for e in self.errors("## Stamp\n")))

    def test_a_paraphrase_is_refused(self) -> None:
        errs = self.errors("Follow `next-step.md` § End: one line saying what this run produced, then the next "
                           "steps, verbatim. Never improvise the next step.")
        self.assertEqual(sum("restates next-step.md" in e for e in errs), 2, errs)


class CapsAreTheContracts(unittest.TestCase):
    """#247 U6: a skill cites its loop's caps (contract `steps.<judge>.loop`), never restates them."""

    def errors(self, text: str) -> list[str]:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errs: list[str] = []
        prove_skills.prove_caps_cited("x", text, errs)
        return errs

    def test_the_citation_passes(self) -> None:
        self.assertEqual(self.errors("At the cap (contract `steps.review-spec.loop`) ask the escalation question as "
                                     "`escalation.md` § The cap and the way out defines."), [])

    def test_a_restated_cap_is_refused(self) -> None:
        for text in ("`round` ≥ the workflow's `loop.max-rounds`, plus one extension if one was granted",
                     "Ask the persona. At most 10 questions.",
                     "round ≥ cap (plus one granted extension)"):
            with self.subTest(text=text):
                self.assertTrue(any("restates a loop cap" in e for e in self.errors(text)), text)


class EscalationKindsAreTheContracts(unittest.TestCase):
    """#247 U8: which kinds are escalations is the contract's; a reference never hand-lists them."""

    def errors(self, text: str) -> list[str]:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errs: list[str] = []
        prove_skills.prove_escalations_not_listed("x", text, errs)
        return errs

    def test_the_contract_rule_passes(self) -> None:
        self.assertEqual(self.errors("An escalation is every kind marked `escalation: true` in the contract's "
                                     "`decision_kinds`; a capped loop raises its own (`plan-escalation`)."), [])

    def test_a_hand_list_is_refused(self) -> None:
        errs = self.errors("An escalation (`prd-escalation`, `spec-escalation`, `spec-change`) waits for its owner.")
        self.assertTrue(any("hand-lists escalation kinds" in e for e in errs), errs)


class CodeAccessIsCited(unittest.TestCase):
    """#246 D18 / #245: forge commands live in forge-reads.md; code is read as code-access.md defines."""

    def errors(self, name: str, text: str) -> list[str]:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errs: list[str] = []
        prove_skills.prove_code_access(name, text, errs)
        return errs

    def test_the_citations_pass(self) -> None:
        self.assertEqual(self.errors("map-impact", "Read the code as `prayog-skills/references/code-access.md` "
                                                   "defines; code search is in `forge-reads.md`."), [])

    def test_a_forge_command_is_refused(self) -> None:
        errs = self.errors("x", "Search (`gh search code --owner <org> …`).")
        self.assertTrue(any("carries a forge command" in e for e in errs), errs)

    def test_a_code_reader_without_the_reference_is_refused(self) -> None:
        errs = self.errors("write-contract", "Read each consumer's call sites in the repos beside this one.")
        self.assertTrue(any("without citing" in e for e in errs), errs)



class ReadinessJudgesOnePaper(unittest.TestCase):
    """The judge scores one paper at its stage: the red team, the second candidate's drafting and the promote
    question are other steps', never in run-readiness; rule 9's table is the validator's lint-to-row map."""

    def setUp(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        self.ps = prove_skills
        self.text = (ROOT / "skills" / "run-readiness" / "SKILL.md").read_text(encoding="utf-8")

    def errors(self, text: str) -> list[str]:
        errs: list[str] = []
        self.ps.prove_run_readiness(text, errs)
        return errs

    def test_the_skill_as_shipped_passes(self) -> None:
        self.assertEqual(self.errors(self.text), [])

    def test_red_team_rival_and_promote_question_are_refused(self) -> None:
        for word in ("Run the red team.", "Name the rival.", "Ask the promote question.", "the red-team step"):
            with self.subTest(word):
                errs = self.errors(self.text + "\n" + word + "\n")
                self.assertTrue(any("must not carry" in e for e in errs), errs)

    def test_a_lint_row_table_that_drifts_from_the_validator_is_refused(self) -> None:
        checks = (ROOT / "skills" / "run-readiness" / "references" / "checks.md").read_text(encoding="utf-8")
        errs: list[str] = []
        self.ps.prove_lint_rows(checks.replace("| V5 | `answer-unfolded`, ", "| V5 | "), errs)
        self.assertTrue(any("answer-unfolded" in e for e in errs), errs)
        errs = []
        self.ps.prove_lint_rows(checks, errs)
        self.assertEqual(errs, [])


class InputsTest(unittest.TestCase):
    """A step's Inputs table is its contract consumes, both ways, and says where each input is read from."""

    def errors(self, name: str, text: str) -> list[str]:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_skills
        errors: list[str] = []
        prove_skills.prove_inputs(name, text, errors)
        return errors

    def test_every_steps_table_matches_its_consumes(self) -> None:
        for d in sorted((ROOT / "skills").glob("*/SKILL.md")):
            self.assertEqual(self.errors(d.parent.name, d.read_text(encoding="utf-8")), [], d.parent.name)

    def test_a_table_that_drifts_from_consumes_is_refused(self) -> None:
        text = (ROOT / "skills" / "write-spec" / "SKILL.md").read_text(encoding="utf-8")
        row = next(ln for ln in text.splitlines() if ln.startswith("| `contract`"))
        dropped = self.errors("write-spec", text.replace(row + "\n", ""))
        self.assertEqual(dropped, ["write-spec: inputs-mismatch: steps.write-spec.consumes has `contract`, which the "
                                   "Inputs table does not list"])
        extra = text.replace(row, row + "\n| `prd` (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |")
        self.assertIn("write-spec: inputs-mismatch: the Inputs table names `prd`, which steps.write-spec.consumes "
                      "does not", self.errors("write-spec", extra))
        said = text.replace(row, row.replace("| no |", "| yes |"))
        self.assertIn("write-spec: inputs-mismatch: `contract` is optional in steps.write-spec.consumes; its row "
                      "says yes", self.errors("write-spec", said))
        wrong = text.replace(row, row.replace("its provider's integration branch", "the provider repo"))
        self.assertIn("write-spec: inputs-mismatch: `contract` is an upstream: read from its repo's integration branch",
                      self.errors("write-spec", wrong))
        own = text.replace("| `grounding-report` (`docs/grounding/{id}/report.md`) | yes | this lane's branch |",
                           "| `grounding-report` (`docs/grounding/{id}/report.md`) | yes | this repo's integration branch |")
        self.assertIn("write-spec: inputs-mismatch: `grounding-report` is the lane's own input: read from the lane's "
                      "branch, not an integration branch", self.errors("write-spec", own))
        prose = text.replace(row, "| the contracts | yes | its provider's integration branch |")
        self.assertIn("names no consumed artifact first", " ".join(self.errors("write-spec", prose)))
