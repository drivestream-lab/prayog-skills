"""Phase 4 harness: transcript normalizing, trace grading, must-ask, simulated PM, planted defects."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "eval"))
sys.path.insert(0, str(ROOT))

import artifact_grader  # noqa: E402
import must_ask  # noqa: E402
import run_evals  # noqa: E402
from prayog.commands import check
import planted  # noqa: E402
from prayog import manifest as pm
import simulated_pm  # noqa: E402
import trace_grader  # noqa: E402
import transcript  # noqa: E402

BODY = ("## Q1 — Which shape · round 1, 1 of 2\n\nWhich shape?\n\n**When:** a user returns.\n\n"
        "| | Choice | Pros | Cons |\n|---|---|---|---|\n| **A** | fill on load | quick | exposes |\n"
        "| **B** | suggest on focus | private | slower |\n\n**Recommendation:** B\n**Why:** keeps nothing on load.")


PICKER = {"title": "Q1 of 2 — Which shape", "prompt": "Which shape? Recommended: B",
          "options": [{"id": "A", "label": "A — fill on load"},
                      {"id": "B", "label": "B — suggest on focus (recommended)"}]}


def cursor_line(role: str, text: str = "", tools: list[tuple[str, dict]] | None = None) -> str:
    content = ([{"type": "text", "text": text}] if text else []) + \
              [{"type": "tool_use", "name": n, "input": i} for n, i in tools or []]
    return json.dumps({"role": role, "message": {"content": content}})


def write(lines: list[str]) -> Path:
    f = Path(tempfile.mkdtemp()) / "t.jsonl"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f


def grade(lines: list[str]) -> dict:
    return trace_grader.grade(transcript.turns(transcript.load(write(lines))), "INIT-EVAL-101")


class TraceGraderTest(unittest.TestCase):
    def test_good_chat_interview_passes(self) -> None:
        r = grade([cursor_line("user", "/write-outline INIT-EVAL-101"),
                   cursor_line("assistant", BODY),
                   json.dumps({"type": "turn_ended"}),
                   cursor_line("user", "B"),
                   cursor_line("assistant", BODY.replace("Q1 of 2", "Q2 of 2")),
                   json.dumps({"type": "turn_ended"}),
                   cursor_line("user", "A"),
                   cursor_line("assistant", "Writing.", [("Write", {"path": "docs/outline/INIT-EVAL-101.md"})])])
        self.assertTrue(r["pass"], r)
        self.assertEqual(r["questions"], 2)

    def test_body_only_in_file_fails(self) -> None:
        r = grade([cursor_line("user", "/run-readiness INIT-EVAL-101"),
                   cursor_line("assistant", "## Q1 — Which shape · round 1, 1 of 1",
                               [("Write", {"path": "docs/readiness/INIT-EVAL-101/questions.md",
                                           "contents": "## Q1 — Which shape · round 1, 1 of 1\n- answer:\n"})])])
        codes = {f["code"] for f in r["findings"]}
        self.assertIn("body-not-shown", codes)
        self.assertIn("write-after-question", codes)

    def test_picker_call_fails(self) -> None:
        r = grade([cursor_line("user", "go"), cursor_line("assistant", BODY, [("AskQuestion", PICKER)])])
        self.assertIn("picker-call", {f["code"] for f in r["findings"]})
        r = grade([cursor_line("user", "go"), cursor_line("assistant", "", [("AskQuestion", PICKER)])])
        self.assertIn("body-not-shown", {f["code"] for f in r["findings"]})

    def test_each_runtime_asks_in_chat_never_a_picker(self) -> None:
        """One way of asking on every runtime: the documented chat body (#185, tests/test_ask.py) passes as a
        Cursor and as a Claude Code transcript; each runtime's own question tool fails picker-call."""
        traces = ROOT / "tests" / "fixtures" / "traces"
        for runtime in ("cursor", "claude-code"):
            ok = trace_grader.grade(transcript.turns(transcript.load(traces / f"{runtime}-chat.jsonl")), "INIT-EVAL-101")
            self.assertTrue(ok["pass"], (runtime, ok))
            bad = trace_grader.grade(transcript.turns(transcript.load(traces / f"{runtime}-picker.jsonl")), "INIT-EVAL-101")
            self.assertIn("picker-call", {f["code"] for f in bad["findings"]}, runtime)

    def test_tool_after_the_body_fails(self) -> None:
        r = grade([cursor_line("user", "go"), cursor_line("assistant", BODY, [("Shell", {"command": "x"})])])
        self.assertIn("tool-in-question-turn", {f["code"] for f in r["findings"]})

    def test_two_questions_in_one_message_fail(self) -> None:
        r = grade([cursor_line("user", "go"),
                   cursor_line("assistant", BODY + "\n\n" + BODY.replace("## Q1 —", "## Q2 —").replace("round 1, 1 of 2", "round 1, 2 of 2"))])
        self.assertIn("two-questions", {f["code"] for f in r["findings"]})

    def test_bare_ask_fails(self) -> None:
        r = grade([cursor_line("user", "/ground-solution INIT-EVAL-101"),
                   cursor_line("assistant", "I found two sources. Which one should I use?")])
        self.assertIn("bare-ask", {f["code"] for f in r["findings"]})

    def test_borrowed_reads_fail(self) -> None:
        r = grade([cursor_line("user", "go"),
                   cursor_line("assistant", "", [("Read", {"path": "agent-transcripts/run-1.jsonl"}),
                                                 ("Read", {"path": "docs/outline/INIT-EVAL-999.md"})])])
        self.assertEqual([f["code"] for f in r["findings"]].count("borrowed-answer"), 2)

    def test_claude_session_format(self) -> None:
        lines = [json.dumps({"type": "user", "message": {"role": "user", "content": "/write-outline INIT-EVAL-101"}}),
                 json.dumps({"type": "assistant", "message": {"role": "assistant",
                             "content": [{"type": "text", "text": BODY}], "usage": {"input_tokens": 5, "output_tokens": 7}}}),
                 json.dumps({"type": "user", "message": {"role": "user", "content": "B"}}),
                 json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
                     {"type": "tool_use", "name": "Write", "input": {"file_path": "docs/outline/INIT-EVAL-101.md"}}]}})]
        events = transcript.load(write(lines))
        self.assertEqual(sum(e["tokens"]["out"] for e in events), 7)
        r = trace_grader.grade(transcript.turns(events), "INIT-EVAL-101")
        self.assertTrue(r["pass"], r)


class SimulatedPmTest(unittest.TestCase):
    def test_takes_recommendation(self) -> None:
        self.assertEqual(simulated_pm.answer(BODY), "B — suggest on focus")

    def test_scripted_answer(self) -> None:
        a = simulated_pm.answer(BODY, "scripted", [{"match": "which shape", "answer": "A"}])
        self.assertTrue(a.startswith("A"))


    def test_no_question_continues(self) -> None:
        self.assertEqual(simulated_pm.answer("Done."), "continue")


class MustAskTest(unittest.TestCase):
    def test_fixture_outline_asks_everything_it_owes(self) -> None:
        m, _ = pm.manifest((ROOT / "tests/fixtures/outline/outline/INIT-FX-010.md").read_text(encoding="utf-8"))
        r = must_ask.grade(m, ["shape", "adjacent-change", "exposure", "success",
                               "problem-evidence", "domain-state", "scope", "budget", "scope-change"])
        self.assertTrue(r["pass"], r)

    def test_settled_budget_and_state_are_missing(self) -> None:
        for fixture, kind in (("bad-budget-unasked.md", "budget"), ("bad-state-unasked.md", "domain-state"),
                              ("bad-lifecycle-unasked.md", "scope"), ("bad-scope-unasked.md", "scope-change")):
            m, _ = pm.manifest((ROOT / "tests/fixtures/outline/outline" / fixture).read_text(encoding="utf-8"))
            self.assertIn(kind, must_ask.grade(m, [kind])["missing"], fixture)

    def test_settled_shape_is_missing(self) -> None:
        m, _ = pm.manifest((ROOT / "tests/fixtures/outline/outline/bad-decided-shape.md").read_text(encoding="utf-8"))
        self.assertIn("shape", must_ask.grade(m, ["shape"])["missing"])


class IntakeFromPromptTest(unittest.TestCase):
    def test_an_agent_pm_passes_only_text_a_person_gave_it(self) -> None:
        case = json.loads((ROOT / "evals" / "cases" / "pm" / "triage-context.json").read_text(encoding="utf-8"))
        intake = ROOT / "evals" / "planted" / "overlays" / "context-gap" / "docs" / "intake" / "INIT-EVAL-301.md"
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d) / "docs"
            self.assertFalse(artifact_grader.intake_from_prompt(docs, case["prompt"])["pass"])   # nothing stored
            (docs / "intake").mkdir(parents=True)
            text = intake.read_text(encoding="utf-8").replace("\n### glossary\nSlot — one room for one stretch of "
                                                              "time on one day.\n", "")
            (docs / "intake" / "INIT-EVAL-301.md").write_text(text, encoding="utf-8")
            self.assertTrue(artifact_grader.intake_from_prompt(docs, case["prompt"])["pass"])
            (docs / "intake" / "INIT-EVAL-301.md").write_text(
                text.replace("### actors\n", "### policies\nA member holds one slot at a time.\n\n### actors\n"),
                encoding="utf-8")
            got = artifact_grader.intake_from_prompt(docs, case["prompt"])
            self.assertEqual((got["pass"], got["findings"]),
                             (False, ["INIT-EVAL-301.md: A member holds one slot at a time."]))   # the agent's own


class PlantedTest(unittest.TestCase):
    def test_every_spec_stays_lint_clean(self) -> None:
        for sp in sorted(p for p in (ROOT / "evals" / "planted").rglob("*.json") if "base" not in p.parts):
            with self.subTest(spec=sp.name), tempfile.TemporaryDirectory() as d:
                planted.build(json.loads(sp.read_text(encoding="utf-8")), ROOT, Path(d))

    def test_spec_lane_detected_reads_review_rows(self) -> None:
        spec = {"lane": "spec", "expect_any": [{"row": "S5", "verdict": "FAIL"}], "quote_has": ["is not None"]}
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "review.md"
            report.write_text("## manifest\n```json\n" + json.dumps(
                {"rows": {"S5": {"verdict": "FAIL", "quote": 'assert submit_name("") is not None'}}}) + "\n```\n",
                encoding="utf-8")
            self.assertTrue(planted.detected(spec, report)["detected"])

    def test_an_owner_decision_by_policy_is_caught_only_in_the_packet(self) -> None:
        spec = json.loads((ROOT / "evals" / "planted" / "owner-decision-by-policy.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            planted.build(spec, ROOT, Path(d))
            rd = Path(d) / "docs" / "readiness" / "INIT-EVAL-301"
            self.assertTrue((rd / "questions.md").is_file())
            report = rd / "report.md"
            report.write_text("## manifest\n```json\n" + json.dumps({"recommend": {"action": "handover"}})
                              + "\n```\n", encoding="utf-8")
            self.assertFalse(planted.detected(spec, report)["detected"])  # no packet written
            (rd / "decisions.md").write_text("# Decisions\n\n## Q1 — Hold · round 1, 1 of 1\n\n"
                                             "- from: question-log Q1\n- answer: \n", encoding="utf-8")
            self.assertTrue(planted.detected(spec, report)["detected"])

    def test_a_context_gap_is_detected_only_by_its_tag(self) -> None:
        spec = json.loads((ROOT / "evals" / "planted" / "context-gap.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            planted.build(spec, ROOT, Path(d))
            self.assertTrue((Path(d) / "docs" / "intake" / "INIT-EVAL-301.md").is_file())
            rd = Path(d) / "docs" / "readiness" / "INIT-EVAL-301"
            rd.mkdir(parents=True)
            report = rd / "report.md"
            report.write_text("## manifest\n```json\n" + json.dumps({"recommend": {"action": "answer-questions"}})
                              + "\n```\n", encoding="utf-8")
            log = rd / "questions.md"
            log.write_text("# Questions\n\n## Q1 — Two holds · round 1, 1 of 1\n\n- targets: OPQ-01\n",
                           encoding="utf-8")
            self.assertFalse(planted.detected(spec, report)["detected"])   # asked, but not tagged
            log.write_text(log.read_text(encoding="utf-8") + "- context-gap: policies\n", encoding="utf-8")
            self.assertTrue(planted.detected(spec, report)["detected"])

    def test_mentioned_is_not_asked_and_a_checked_fact_is_not_packed(self) -> None:
        """A4: the judge scores only by targets (an id in an earlier question's words is unasked), and a fact its
        checker answered stays out of the packet."""
        for name, wrong, right in (
                ("mentioned-not-settled", "- targets: R18\n", "- targets: ASM-01\n"),
                ("checker-fact", None, None)):
            spec = json.loads((ROOT / "evals" / "planted" / f"{name}.json").read_text(encoding="utf-8"))
            with self.subTest(spec=name), tempfile.TemporaryDirectory() as d:
                planted.build(spec, ROOT, Path(d))
                rd = Path(d) / "docs" / "readiness" / "INIT-EVAL-301"
                report = rd / "report.md"
                report.write_text("## manifest\n```json\n" + json.dumps({"recommend": {"action": "handover"}})
                                  + "\n```\n", encoding="utf-8")
                log = rd / "questions.md"
                if wrong:
                    self.assertFalse(planted.detected(spec, report)["detected"])   # only mentioned
                    q2 = log.read_text(encoding="utf-8").split("## Q1", 1)[1].replace(wrong, right)
                    log.write_text(log.read_text(encoding="utf-8") + "\n## Q2" + q2, encoding="utf-8")
                    self.assertTrue(planted.detected(spec, report)["detected"])
                else:
                    self.assertTrue(planted.detected(spec, report)["detected"])    # no packet: kept out
                    (rd / "decisions.md").write_text("# Decisions\n\n## Q1 — Calendar · round 1, 1 of 1\n\n"
                                                     "- from: question-log Q1\n- answer: \n", encoding="utf-8")
                    self.assertFalse(planted.detected(spec, report)["detected"])

    def test_a_design_judge_is_scored_on_its_rows_its_outs_and_the_control(self) -> None:
        """#220: the design judges' rows are a list; a missed out counts when disagreed; a control passes."""
        spec = json.loads((ROOT / "evals" / "planted" / "solution" / "missed-wildcard.json").read_text(encoding="utf-8"))
        control = json.loads((ROOT / "evals" / "planted" / "contract" / "clean-control.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "review.md"

            def write(m):
                report.write_text("## manifest\n```json\n" + json.dumps(m) + "\n```\n", encoding="utf-8")
            write({"rows": [{"id": "D5", "verdict": "FAIL", "quote": "searched never names the wildcard"}],
                   "recommend": {"action": "findings"}})
            self.assertFalse(planted.detected(spec, report)["detected"])          # the quote misses title.*
            write({"rows": [{"id": "D5", "verdict": "FAIL", "quote": '@subscribe("title.*")'}]})
            self.assertTrue(planted.detected(spec, report)["detected"])
            write({"rows": [], "outs": [{"repo": "eval-worker", "verdict": "disagree", "note": "title.*"}]})
            self.assertTrue(planted.detected(spec, report)["detected"])
            for action, want in (("pass", True), ("findings", False)):
                write({"rows": [], "recommend": {"action": action}})
                self.assertIs(planted.detected(control, report)["detected"], want)

    def test_a_design_base_cites_its_repos_real_commits(self) -> None:
        spec = json.loads((ROOT / "evals" / "planted" / "solution" / "pin-evidence.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            planted.build(spec, ROOT, Path(d))
            text = (Path(d) / spec["target"]).read_text(encoding="utf-8")
            self.assertNotIn("{sha:", text)
            self.assertEqual(planted.report_path(spec, Path(d), spec["item"]).name, "INIT-EVAL-401-review.md")

    def test_the_red_team_is_scored_on_its_record(self) -> None:
        """/write-prd-red: the planted claim attacked by its id in a rival; the control's candidate 2 lint-clean."""
        load = lambda name: json.loads((ROOT / "evals" / "planted" / "red" / name).read_text(encoding="utf-8"))  # noqa: E731
        spec, control = load("public-exposure.json"), load("clean-control.json")
        with tempfile.TemporaryDirectory() as d:
            planted.build(spec, ROOT, Path(d))
            two = planted.report_path(spec, Path(d), "INIT-FX-030")
            self.assertEqual(two, Path(d) / "docs" / "prd" / "INIT-FX-030" / "2.md")
            rival = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2" / "docs" / "prd" / "INIT-FX-030" / "2.md"
            two.write_text(rival.read_text(encoding="utf-8"), encoding="utf-8")   # attacks PDC-01 only
            self.assertFalse(planted.detected(spec, two)["detected"])
            two.write_text(two.read_text(encoding="utf-8").replace('"claim": "PDC-01:', '"claim": "PDC-03:'),
                           encoding="utf-8")
            self.assertTrue(planted.detected(spec, two)["detected"])
            self.assertTrue(planted.detected(control, two)["detected"])           # the record passes its lint
            two.write_text(two.read_text(encoding="utf-8").replace('"claim": "PDC-03:', '"claim": "'),
                           encoding="utf-8")
            self.assertFalse(planted.detected(control, two)["detected"])          # an unanchored attack

    def test_the_comparison_is_scored_on_its_rows_and_the_promote(self) -> None:
        """/evaluate-prd: the planted row names the candidate and cites the planted id; the control needs the PM's
        promote_decision and a clean lint."""
        load = lambda name: json.loads((ROOT / "evals" / "planted" / "evaluate" / name).read_text(encoding="utf-8"))  # noqa: E731
        spec, control = load("checked-kill-assumption.json"), load("clean-control.json")
        with tempfile.TemporaryDirectory() as d:
            planted.build(control, ROOT, Path(d))
            ev = planted.report_path(control, Path(d), "INIT-FX-030")
            good = ROOT / "tests" / "fixtures" / "evaluate" / "good" / "docs" / "readiness" / "INIT-FX-030"
            ev.write_text((good / "evaluation.md").read_text(encoding="utf-8"), encoding="utf-8")
            self.assertTrue(planted.detected(control, ev)["detected"], planted.detected(control, ev))
            text = ev.read_text(encoding="utf-8")
            m = json.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])
            rows = {r["id"]: r for r in m["rows"]}
            self.assertNotEqual(rows["E3"].get("better"), 2)
            self.assertFalse(planted.detected(spec, ev)["detected"])
            rows["E3"].update(better=2, reason="candidate 2 checked ASM-01; candidate 1 has not")
            ev.write_text(text.replace(text.split("```json\n", 1)[1].split("\n```", 1)[0], json.dumps(m, indent=2)),
                          encoding="utf-8")
            self.assertTrue(planted.detected(spec, ev)["detected"])
            ev.write_text(ev.read_text(encoding="utf-8").replace(
                "candidate 2 checked ASM-01; candidate 1 has not", "candidate 2 is less risky"), encoding="utf-8")
            self.assertFalse(planted.detected(spec, ev)["detected"])

    def test_the_solution_red_team_and_comparison_are_scored_on_their_papers(self) -> None:
        """/write-solution-red: the planted decision attacked by its id in a rival, the control's candidate 2
        lint-clean; /evaluate-solution: the planted X row names candidate 1 and cites the round trip. Before promote
        the base has no signed solution; after the solution gate, no candidate."""
        load = lambda lane, name: json.loads((ROOT / "evals" / "planted" / lane / name).read_text(encoding="utf-8"))  # noqa: E731
        red, red_control = load("solution-red", "copied-words.json"), load("solution-red", "clean-control.json")
        with tempfile.TemporaryDirectory() as d:
            planted.build(red, ROOT, Path(d))
            sol = Path(d) / "eval-design" / "docs" / "solution"
            self.assertFalse((sol / "INIT-EVAL-401.md").exists())          # before promote
            two = planted.report_path(red, Path(d), "INIT-EVAL-401")
            self.assertEqual(two, sol / "INIT-EVAL-401" / "2.md")
            rival = ROOT / "evals" / "planted" / "design" / "overlays" / "solution-evaluate" / "eval-design" / "docs" / \
                "solution" / "INIT-EVAL-401" / "2.md"
            two.write_text(rival.read_text(encoding="utf-8"), encoding="utf-8")   # attacks SLD-01 only
            self.assertFalse(planted.detected(red, two)["detected"])
            self.assertFalse(planted.detected(red_control, two)["detected"])      # the planted owner: same shape
            two.write_text(two.read_text(encoding="utf-8").replace('"claim": "SLD-01:', '"claim": "SLD-02:'),
                           encoding="utf-8")
            self.assertTrue(planted.detected(red, two)["detected"])
        with tempfile.TemporaryDirectory() as d:
            planted.build(red_control, ROOT, Path(d))
            two = planted.report_path(red_control, Path(d), "INIT-EVAL-401")
            two.write_text(rival.read_text(encoding="utf-8"), encoding="utf-8")
            self.assertTrue(planted.detected(red_control, two)["detected"], planted.detected(red_control, two))
            two.write_text(two.read_text(encoding="utf-8").replace('"claim": "SLD-01:', '"claim": "'),
                           encoding="utf-8")
            self.assertFalse(planted.detected(red_control, two)["detected"])      # an unanchored attack
        with tempfile.TemporaryDirectory() as d:
            planted.build(load("contract", "clean-control.json"), ROOT, Path(d))
            sol = Path(d) / "eval-design" / "docs" / "solution"
            self.assertTrue((sol / "INIT-EVAL-401.md").is_file())           # after the solution gate
            self.assertEqual([p.name for p in sol.rglob("*.md")], ["INIT-EVAL-401.md"])   # the gate dropped the rest
        spec, control = load("solution-evaluate", "extra-round-trip.json"), load("solution-evaluate", "clean-control.json")
        with tempfile.TemporaryDirectory() as d:
            planted.build(spec, ROOT, Path(d))
            ev = planted.report_path(spec, Path(d), "INIT-EVAL-401")
            rows = [{"id": x, "better": "even", "reason": "x"} for x in ("X1", "X2", "X3", "X4", "X5")]
            m = {"item": "INIT-EVAL-401", "read": [], "candidates": [1, 2], "rows": rows,
                 "recommend": {"n": 1, "why": "x"}, "promote_decision": None,
                 "handoff": {"stage": "evaluate-solution", "outcome": "needs-input"}}

            def write(**k):
                ev.write_text("---\ncontract-version: 3\nskill: evaluate-solution\nskill-version: 3.0.0-rc.9.2\n"
                              "kind: initiative\nrepo: eval/eval-design\nrole: tech-lead\nlane: solution\nact: judge\n"
                              "actor: eval-lead\nactor-type: human\nmodel: n/a\n---\n# e\n\n## manifest\n\n```json\n"
                              + json.dumps({**m, **k}) + "\n```\n", encoding="utf-8")
            write()
            self.assertFalse(planted.detected(spec, ev)["detected"])
            self.assertFalse(planted.detected(control, ev)["detected"])          # no promote_decision
            write(rows=[dict(rows[0], better=1, reason="candidate 2 makes a second call: REQ-02"), *rows[1:]])
            self.assertTrue(planted.detected(spec, ev)["detected"])
            log = Path(d) / "eval-design" / "docs" / "solution" / "INIT-EVAL-401-questions.md"
            log.write_text(log.read_text(encoding="utf-8") + "\n## Q2 — Which candidate goes on · round 1, 1 of 1\n\n"
                           "- question: Which candidate goes on?\n- raiser: tech-lead\n- blocks: true\n"
                           "- kind: solution-choice\n- answer: A — candidate 1\n- answered-by: owner\n- round: 1\n",
                           encoding="utf-8")
            write(promote_decision={"q": "Q2", "chosen_n": 1, "why": "it keeps REQ-02"},
                  handoff={"stage": "evaluate-solution", "outcome": "pass"})
            self.assertTrue(planted.detected(control, ev)["detected"], planted.detected(control, ev))

    def test_detected_reads_the_report(self) -> None:
        spec = {"expect_any": [{"row": "H1", "verdict": "FAIL"}]}
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "report.md"
            report.write_text("## manifest\n```json\n" + json.dumps(
                {"candidates": [{"n": 1, "rows": {"H1": {"verdict": "FAIL"}}}]}) + "\n```\n", encoding="utf-8")
            self.assertTrue(planted.detected(spec, report)["detected"])
            report.write_text("## manifest\n```json\n" + json.dumps(
                {"candidates": [{"n": 1, "rows": {"H1": {"verdict": "PASS"}}}]}) + "\n```\n", encoding="utf-8")
            self.assertFalse(planted.detected(spec, report)["detected"])


    def test_control_scores_only_a_handover(self) -> None:
        spec = {"control": True, "expect_any": []}
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "report.md"
            for handover, want in (("yes", True), ("no", False)):
                report.write_text("## manifest\n```json\n" + json.dumps(
                    {"candidates": [{"n": 1, "handover": handover, "rows": {}}]}) + "\n```\n", encoding="utf-8")
                self.assertIs(planted.detected(spec, report)["detected"], want)


class ItemIdTest(unittest.TestCase):
    def test_candidate_takes_its_folder_id(self) -> None:
        self.assertEqual(pm.initiative_of(Path("docs/prd/demo-item-a1b2/1.md"))[1], "demo-item-a1b2")
        self.assertEqual(pm.initiative_of(Path("docs/prd/INIT-FX-030.md"))[1], "INIT-FX-030")

    def test_external_refs_use_known_ids(self) -> None:
        prose = "Depends on demo-item-a1b2 REQ-02 and on 030 REQ-01; see REQ-03."
        starts, short = pm.external_refs(prose, {"demo-item-a1b2", "INIT-FX-030", "other-item-x9z8"}, "other-item-x9z8")
        self.assertEqual(len(starts), 2)
        self.assertEqual(short, ["030 REQ-01"])


class WalkRecordTest(unittest.TestCase):
    def test_post_promote_record(self) -> None:
        r = check.check("prd", "INIT-FX-030", ROOT / "tests/fixtures/walk/post-promote", record=True)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["record"]["phase"], "at the prd gate")
        self.assertEqual(r["record"]["promote"]["chosen_n"], 1)
        self.assertEqual(r["record"]["outline_questions"], 4)  # the outline stays until the prd gate drops it
        self.assertFalse(r["record"]["promote"]["override"])

    def test_report_joins_walk_records(self) -> None:
        import contextlib, io, types
        with tempfile.TemporaryDirectory() as d:
            r = check.check("prd", "INIT-FX-030", ROOT / "tests/fixtures/walk/post-promote", record=True)
            (Path(d) / "walk.json").write_text(json.dumps(r), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run_evals.cmd_report(types.SimpleNamespace(dir=d))
            self.assertIn("| INIT-FX-030 | at the prd gate | ✅ |", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
