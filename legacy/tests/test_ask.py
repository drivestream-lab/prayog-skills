"""prayog ask record checks an answered question's body and writes the log."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRAYOG = ROOT / "bin" / "prayog"
BODY = """## Q1 — How the save skips sign-in · round 1, 1 of 2

How should the service accept a save with no account?

**When:** contract CTR-01 is a public save; the middleware signs every path.

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | Add the prefix to the public list | one app | the prefix is public |
| **B** | A second app | middleware untouched | two deploys |

**Example to paste:** The save prefix is on the public list.

**Recommendation:** A
**Why:** one app keeps a single deploy and the rest stays signed
**Rests on:** the middleware signs every path [observed: contract CTR-01]; one deploy is cheaper to run [assumed: ASM-01]
**Decision:** scope — the product manager's

Reply **A**, **B**, or your own words. I'll wait.
"""
META = """
<!-- meta
raiser: tech-lead
blocks: true
round: 1
applies-to: 1
targets: R18
answer: {answer}
-->
"""


def run(*args: str, text: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(PRAYOG), "ask", *args], input=text, capture_output=True, text=True)


class AskTest(unittest.TestCase):
    def test_record_refuses_a_short_body(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            short = BODY.replace("| **A** | Add the prefix to the public list | one app | the prefix is public |",
                                 "| **A** | Add the prefix to the public list |  |  |")
            r = run("record", str(log), text=short.replace(
                "**Why:** one app keeps a single deploy and the rest stays signed", "") + META.format(answer="A"))
            self.assertEqual(r.returncode, 1)
            for code in ("thin-option", "missing: why"):
                self.assertIn(code, r.stdout)
            self.assertIn("unnamed-id", run("record", str(log), text=BODY.replace("contract CTR-01", "CTR-01")
                                            + META.format(answer="A")).stdout)
            both = run("record", str(log), text=BODY.replace("contract CTR-01", "CTR-01 and REQ-02")
                       + META.format(answer="A")).stdout
            self.assertIn("unnamed-id: CTR-01, REQ-02", both)
            self.assertIn("'contract CTR-01', 'requirement REQ-02'", both)
            self.assertIn("missing: answer", run("record", str(log), text=BODY).stdout)
            self.assertFalse(log.exists())

    def test_a_recommendation_names_what_it_rests_on(self) -> None:
        line = ("**Rests on:** the middleware signs every path [observed: contract CTR-01]; "
                "one deploy is cheaper to run [assumed: ASM-01]")
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            gone = run("record", str(log), text=BODY.replace(line + "\n", "") + META.format(answer="A"))
            self.assertEqual(gone.returncode, 1)
            self.assertIn("missing: rests-on", gone.stdout)
            for bad, code in ((line.replace(" [assumed: ASM-01]", ""), "bad-rests-on"),
                              (line.replace("[assumed: ASM-01]", "[guessed]"), "bad-rests-on"),
                              (line.replace("[observed: contract CTR-01]", "[observed]"), "say where")):
                r = run("record", str(log), text=BODY.replace(line, bad) + META.format(answer="A"))
                self.assertEqual(r.returncode, 1, bad)
                self.assertIn(code, r.stdout, bad)
            self.assertFalse(log.exists())
            ok = run("record", str(log), text=BODY + META.format(answer="A"))
            self.assertEqual(ok.returncode, 0, ok.stdout)
            self.assertIn("- rests-on: the middleware signs every path [observed: contract CTR-01]; "
                          "one deploy is cheaper to run [assumed: ASM-01]", log.read_text(encoding="utf-8"))

    def test_a_quoted_source_with_a_semicolon_stays_one_fact(self) -> None:
        """walk 1 (F79): a quoted source phrase holding `;` was split into fragments and refused bad-rests-on."""
        sys.path.insert(0, str(ROOT))
        from prayog import manifest as pm
        items, errs = pm.rests_on('CTR-03 carries "the state; who moved it; when" [observed: the PRD, CTR-03]; '
                                  "one deploy is cheaper [assumed: ASM-01]")
        self.assertEqual(errs, [])
        self.assertEqual([i["fact"] for i in items], ['CTR-03 carries "the state; who moved it; when"',
                                                      "one deploy is cheaper"])
        items, errs = pm.rests_on("a fact [observed: notes; page 2]; another [assumed]")
        self.assertEqual((len(items), errs), (2, []))

    def test_an_ids_name_stands_right_before_it(self) -> None:
        """walk 1 (F26): bare SCP-02..04 were refused but a bare SCP-01 passed, because "item" stood somewhere in
        the 40 characters before it."""
        sys.path.insert(0, str(ROOT))
        from prayog import manifest as pm
        self.assertEqual(pm.unnamed_ids("The first release must carry this item and SCP-01; scope item SCP-02 "
                                        "may flex, and item SCP-03 too; SCP-04 (offline and cancel) waits."), ["SCP-01"])
        self.assertEqual(pm.unnamed_ids("Requirements REQ-07, REQ-09 and REQ-10 rest on it; requirement REQ-01 "
                                        "(offered), REQ-05 (no penalty) and REQ-11 too"), [])
        self.assertEqual(pm.unnamed_ids("see REQ-12 and REQ-13"), ["REQ-12", "REQ-13"])

    def test_a_pause_records_open_and_the_next_run_fills_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            unanswered = META.replace("answer: {answer}\n", "")
            r = run("record", str(log), "--open", text=BODY + unanswered)
            self.assertIn("PASS  recorded open Q1", r.stdout)
            self.assertIn("- answer: \n", log.read_text(encoding="utf-8"))
            self.assertIn("bad-field", run("record", str(log), "--open", text=BODY + META.format(answer="A")).stdout)
            r = run("record", str(log), text=BODY + META.format(answer="A — one app"))
            self.assertIn("PASS  answered open Q1", r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertEqual(text.count("## Q"), 1)
            self.assertIn("- answer: A — one app", text)

    def test_an_open_question_answered_in_place_keeps_its_place_in_the_round(self) -> None:
        """walk 5b: answering Q1 while Q2 was still open renumbered it '2 of 2'."""
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            unanswered = META.replace("answer: {answer}\n", "")
            second = BODY.replace("## Q1 — How the save skips sign-in · round 1, 1 of 2",
                                  "## Q2 — Second · round 1, 2 of 2").replace(
                "How should the service accept a save with no account?", "Which deploy carries the save?")
            self.assertEqual(run("record", str(log), "--open", text=BODY + unanswered).returncode, 0)
            self.assertEqual(run("record", str(log), "--open", text=second + unanswered).returncode, 0)
            r = run("record", str(log), text=BODY + META.format(answer="A — one app"))
            self.assertIn("PASS  answered open Q1", r.stdout)
            self.assertIn("## Q1 — How the save skips sign-in · round 1, 1 of 2", log.read_text(encoding="utf-8"))

    def test_help_prints_usage(self) -> None:
        r = run("record", "--help", text="")
        self.assertEqual(r.returncode, 2)
        self.assertIn("prayog ask record LOG", r.stdout)

    def test_record_writes_a_lint_clean_log_and_numbers_on(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            second = BODY.replace("## Q1 — How the save skips sign-in · round 1, 1 of 2", "## Q2 — Second · round 1, 2 of 2")
            self.assertIn("bad-numbering", run("record", str(log), text=BODY + META.format(answer="A")).stdout)
            r = run("record", str(log), text=second + META.format(answer="B"))
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertIn("## Q2 — Second · round 1, 2 of 2", text)  # rc.9: i of k within the round
            self.assertIn("| **A** | Add the prefix to the public list | one app | the prefix is public |", text)

    def test_a_checkable_fact_is_routed_and_can_be_refuted(self) -> None:
        """A fact nobody checked (evidence none) goes to whoever can check it, with confirmed and refuted options."""
        asm = BODY.replace("**Decision:** scope", "**Decision:** assumption")
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            r = run("record", str(log), text=asm + META.format(answer="A").replace(
                "answer: A", "evidence: none\ncloses: A=confirmed, B=accepted-risk\nanswer: A"))
            self.assertIn("no-confirm-option: Q1", r.stdout)
            self.assertIn("unrouted-check: Q1", r.stdout)
            log.unlink(missing_ok=True)
            r = run("record", str(log), text=asm + META.format(answer="A").replace(
                "answer: A", "evidence: none\nasked-to: tech-lead\ncloses: A=confirmed, B=refuted\nchecked-by: tech-lead, src/app/form.py\nanswer: A"))
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_an_assumption_question_offers_closes_never_keep_it_open(self) -> None:
        """Each option decides how the assumption closes, with its impact; "keep it open" is not a decision."""
        asm = BODY.replace("**Decision:** scope", "**Decision:** assumption")
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            r = run("record", str(log), text=asm + META.format(answer="A"))
            self.assertIn("not-a-close", r.stdout)
            log.unlink(missing_ok=True)
            r = run("record", str(log), text=asm + META.format(answer="A").replace(
                "answer: A", "evidence: assumed\ncloses: A=confirmed, B=keep-open\nanswer: A"))
            self.assertIn("not-a-close: Q1 option B", r.stdout)
            log.unlink(missing_ok=True)
            r = run("record", str(log), text=asm + META.format(answer="A").replace(
                "answer: A", "evidence: assumed\ncloses: A=confirmed, B=accepted-risk\nchecked-by: tech-lead, src/app/form.py\nanswer: A"))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("| the prefix is public | confirmed |", log.read_text(encoding="utf-8"))

    def test_the_headings_targets_are_the_questions_unless_the_meta_names_them(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            body = BODY.replace("round 1, 1 of 2", "round 1, 1 of 2   (targets: R18)", 1)
            self.assertIn("(targets: R18)", body)
            r = run("record", str(log), text=body + META.replace("targets: R18\n", "").format(answer="A"))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("- targets: R18", log.read_text(encoding="utf-8"))
            log.unlink()
            r = run("record", str(log), text=BODY + META.replace("targets: R18\n", "").format(answer="A"))
            self.assertIn("untargeted", r.stdout)   # no heading targets and no meta targets

    def test_kind_must_be_one_the_lane_asks(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            log.write_text("---\nlane: pm\n---\n\n# Questions\n\n", encoding="utf-8")
            bad = BODY.replace("**Decision:** scope", "**Decision:** interface")
            self.assertIn("bad-kind", run("record", str(log), text=bad + META.format(answer="A")).stdout)
            self.assertIn("bad-kind", run("record", str(log), text=BODY.replace("**Decision:** scope", "**Decision:** nonsense")
                                          + META.format(answer="A")).stdout)
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            self.assertIn("- kind: scope", log.read_text(encoding="utf-8"))

    def test_bare_heading_fails_the_lint(self) -> None:
        sys.path.insert(0, str(ROOT))
        from prayog.rules.papers import questions as questions_lint
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            run("record", str(log), text=BODY + META.format(answer="A"))
            log.write_text(log.read_text(encoding="utf-8").replace(
                "## Q1 — How the save skips sign-in · round 1, 1 of 2", "## Q1"),
                           encoding="utf-8")
            self.assertTrue(any(e.startswith("bad-numbering") for e in questions_lint.lint(log)))


class RoundNumbering(unittest.TestCase):
    """a log that recorded Q6–Q8 as round 4 after Q5's round 5 is refused."""

    def test_rounds_only_go_up(self) -> None:
        sys.path.insert(0, str(ROOT))
        from prayog.rules.papers import questions as questions_lint
        blocks = [{"id": f"Q{i}", "fields": {"round": r}} for i, r in enumerate(["1", "2", "5", "4"], 1)]
        errs = questions_lint.rounds_go_up(blocks)
        self.assertEqual(len(errs), 1)
        self.assertIn("Q4 is round 4 after round 5", errs[0])

    def test_i_of_k_counts_within_the_round(self) -> None:
        sys.path.insert(0, str(ROOT))
        from prayog.rules.papers import questions as questions_lint
        text = ("## Q1 — a · round 1, 1 of 1\n\n## Q2 — b · round 2, 1 of 2\n\n## Q3 — c · round 2, 2 of 2\n\n"
                "## Q4 — d · round 2, 1 of 1\n")
        blocks = [{"id": f"Q{i}", "fields": {"round": r}} for i, r in enumerate(["1", "2", "2", "2"], 1)]
        errs = questions_lint.round_numbering(text, blocks)
        self.assertTrue(any("Q4 is 1 of round 2; it should be 3" in e for e in errs), errs)
        self.assertTrue(any("never below i or shrinking" in e for e in errs), errs)


    def test_a_refused_record_leaves_the_log_unchanged(self) -> None:
        """walk 216 (L5): record wrote, then failed, and the runner hand-edited the log five times."""
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            before = log.read_text(encoding="utf-8")
            second = BODY.replace("## Q1 — How the save skips sign-in · round 1, 1 of 2",
                                  "## Q2 — Second · round 1, 2 of 2")
            r = run("record", str(log), text=second + META.format(answer="A").replace("applies-to: 1", "applies-to: x"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("not recorded", r.stdout)
            self.assertEqual(log.read_text(encoding="utf-8"), before)

    def test_a_finding_elsewhere_in_the_log_does_not_stop_the_record(self) -> None:
        """walk 1 (F103): the help said "on any finding nothing is written", but a finding the log already had
        elsewhere never stopped a record; the help now says so, and the exit stays 1 until the log is clean."""
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            log.write_text(log.read_text(encoding="utf-8").replace("- targets: R18\n", ""), encoding="utf-8")
            second = BODY.replace("## Q1 — How the save skips sign-in · round 1, 1 of 2",
                                  "## Q2 — Second · round 1, 2 of 2")
            r = run("record", str(log), text=second + META.format(answer="B"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("the log still has findings", r.stdout)
            self.assertIn("## Q2 — Second", log.read_text(encoding="utf-8"))
            self.assertIn("already had elsewhere does not stop the record", run("record", "--help", text="").stdout)

    def test_a_when_over_several_lines_is_kept_whole(self) -> None:
        """walk 216 (L5): a When with bullets was cut to its first line while record printed PASS."""
        body = BODY.replace("**When:** contract CTR-01 is a public save; the middleware signs every path.",
                            "**When:** contract CTR-01 is a public save:\n- the middleware signs every path\n"
                            "- the wording rule: say save, never upload")
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=body + META.format(answer="A")).returncode, 0)
            self.assertIn("the wording rule: say save, never upload", log.read_text(encoding="utf-8"))

    def test_check_runs_the_body_checks_before_asking_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("check", str(log), text=BODY).returncode, 0)
            bad = run("check", str(log), text=BODY.replace("contract CTR-01", "CTR-01"))
            self.assertEqual(bad.returncode, 1)
            self.assertIn("unnamed-id", bad.stdout)
            self.assertFalse(log.exists())

    def test_amend_replaces_a_recorded_question_in_place(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            self.assertEqual(run("record", str(log), text=BODY + META.format(answer="A")).returncode, 0)
            fixed = BODY.replace("one app keeps a single deploy", "one app keeps one deploy to run")
            r = run("amend", str(log), "Q1", text=fixed + META.format(answer="A"))
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertIn("one deploy to run", text)
            self.assertEqual(text.count("## Q1 "), 1)
            self.assertNotIn("## Q2", text)
            self.assertIn("has no Q9", run("amend", str(log), "Q9", text=fixed + META.format(answer="A")).stdout)

    def test_amend_open_corrects_an_open_entry_and_keeps_it_open(self) -> None:
        """walk 1 (F87): an open packet entry could not be corrected — `amend --open` said "has no Q1 to amend"
        and `amend` without it wanted an answer."""
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            meta = META.replace("answer: {answer}\n", "")
            self.assertEqual(run("record", str(log), "--open", text=BODY + meta).returncode, 0)
            fixed = BODY.replace("one app keeps a single deploy", "one app keeps one deploy to run")
            r = run("amend", str(log), "Q1", "--open", text=fixed + meta)
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertIn("one deploy to run", text)
            self.assertEqual(text.count("## Q1 "), 1)
            self.assertNotIn("## Q2", text)
            self.assertRegex(text, r"- answer: *\n")

    def test_a_decision_never_rests_on_an_unchecked_fact(self) -> None:
        """walk 216 (L1): five decisions rested on code facts nobody checked; three were false."""
        line = "one deploy is cheaper to run [assumed: ASM-01]"
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            r = run("check", str(log), text=BODY.replace(line, "events carry a timestamp [none]"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("unchecked-rests-on", r.stdout)
            asm = BODY.replace(line, "events carry a timestamp [none]").replace("**Decision:** scope",
                                                                                 "**Decision:** assumption")
            self.assertNotIn("unchecked-rests-on", run("check", str(log), text=asm).stdout)

    def test_a_grouped_assumption_question_closes_each_item(self) -> None:
        """walk 216 (L9): "1 confirmed + 3 open" was logged as all confirmed; three open items nearly vanished."""
        grouped = BODY.replace("**Decision:** scope", "**Decision:** assumption").replace(
            "How should the service accept a save with no account?",
            "Are assumption ASM-01 and assumption ASM-02 true?")
        meta = META.format(answer="A").replace("targets: R18", "targets: ASM-01, ASM-02").replace(
            "answer: A", "evidence: ASM-01=observed, ASM-02=declared\ncloses: A=confirmed, B=overridden\n"
            "checked-by: tech-lead, src/app/form.py\nanswer: A")
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "INIT-X-001" / "questions.md"
            log.parent.mkdir()
            r = run("record", str(log), text=grouped + meta)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("grouped-close: Q1", r.stdout)
            self.assertFalse(log.exists())
            r = run("record", str(log), text=grouped + meta.replace("answer: A",
                                                                     "item-closes: ASM-01=confirmed, ASM-02=open\nanswer: A"))
            self.assertEqual(r.returncode, 0, r.stdout)
            sys.path.insert(0, str(ROOT))
            from prayog import manifest as pm
            block = pm.question_blocks(log.read_text(encoding="utf-8"))[0]
            self.assertEqual(pm.item_closes(block), {"ASM-01": "confirmed", "ASM-02": "open"})

    def test_the_documented_chat_body_records(self) -> None:
        """#185: the one example of a question (question-message.md § Body), filled, is what prayog ask records — the
        same chat body on every runtime (the trace tests run it as Cursor and as Claude Code)."""
        sys.path.insert(0, str(ROOT / "tests"))
        sys.path.insert(0, str(ROOT))
        from prayog.rules.papers import questions as questions_lint
        from support import documented_body
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            log.write_text("---\nlane: pm\n---\n\n# Questions\n\n", encoding="utf-8")
            r = run("record", str(log), text=documented_body() + META.format(answer="A"))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertEqual(questions_lint.lint(log), [])
            logged = log.read_text(encoding="utf-8")
            self.assertIn("## Q1 — How a refusal is worded · round 1, 1 of 1", logged)
            self.assertIn("| **A** | the notice names the reason and the next step |", logged)


if __name__ == "__main__":
    unittest.main()
