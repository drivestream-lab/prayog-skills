"""Phase 4 harness: transcript normalizing, trace grading, must-ask, simulated PM, planted defects."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "eval"))
sys.path.insert(0, str(ROOT / "scripts"))

import must_ask  # noqa: E402
import run_evals  # noqa: E402
import walk_check  # noqa: E402
import planted  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import simulated_pm  # noqa: E402
import trace_grader  # noqa: E402
import transcript  # noqa: E402

BODY = ("## Q1 of 2 — Which shape\n\nWhich shape?\n\n**When:** a user returns.\n\n"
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


def grade(lines: list[str], picker: bool = True) -> dict:
    return trace_grader.grade(transcript.turns(transcript.load(write(lines))), picker, "INIT-EVAL-101")


class TraceGraderTest(unittest.TestCase):
    def test_good_picker_interview_passes(self) -> None:
        r = grade([cursor_line("user", "/write-outline INIT-EVAL-101"),
                   cursor_line("assistant", BODY, [("AskQuestion", PICKER)]),
                   cursor_line("assistant", BODY.replace("Q1 of 2", "Q2 of 2"),
                               [("AskQuestion", {**PICKER, "title": "Q2 of 2 — Next"})]),
                   cursor_line("assistant", "Writing.", [("Write", {"path": "docs/outline/INIT-EVAL-101.md"})]),
                   json.dumps({"type": "turn_ended"})])
        self.assertTrue(r["pass"], r)
        self.assertEqual(r["questions"], 2)

    def test_body_only_in_file_fails(self) -> None:
        r = grade([cursor_line("user", "/run-readiness INIT-EVAL-101"),
                   cursor_line("assistant", "Logging the first question.",
                               [("Write", {"path": "docs/readiness/INIT-EVAL-101/questions.md",
                                           "contents": "## Q1 of 1 — Which shape\n- answer:\n"}),
                                ("AskQuestion", {"title": "Q1 of 1 — Which shape"})])])
        codes = {f["code"] for f in r["findings"]}
        self.assertIn("body-not-shown", codes)
        self.assertIn("write-after-question", codes)

    def test_clerking_the_previous_answer_is_allowed(self) -> None:
        r = grade([cursor_line("user", "/run-readiness INIT-EVAL-101"),
                   cursor_line("assistant", BODY, [("AskQuestion", {"title": "Q1 of 2 — Which shape"})]),
                   cursor_line("assistant", "Recorded.", [("StrReplace", {"path": "docs/readiness/INIT-EVAL-101/questions.md",
                                                                       "new_string": "- answer: B — suggest on focus"})]),
                   cursor_line("assistant", BODY.replace("Q1 of 2", "Q2 of 2"), [("AskQuestion", {"title": "Q2 of 2 — Next"})])])
        self.assertNotIn("write-after-question", {f["code"] for f in r["findings"]}, r)

    def test_two_questions_in_one_message_fail(self) -> None:
        r = grade([cursor_line("user", "go"),
                   cursor_line("assistant", BODY + "\n\n" + BODY.replace("Q1 of 2", "Q2 of 2"))], picker=False)
        self.assertIn("two-questions", {f["code"] for f in r["findings"]})

    def test_picker_without_the_body_in_chat_fails(self) -> None:
        r = grade([cursor_line("user", "go"), cursor_line("assistant", "", [("AskQuestion", PICKER)])])
        self.assertIn(("body-not-shown", False), {(f["code"], f["warn"]) for f in r["findings"]})
        self.assertFalse(r["pass"], r)

    def test_tool_between_body_and_picker_fails(self) -> None:
        r = grade([cursor_line("user", "go"), cursor_line("assistant", BODY, [("Shell", {"command": "x"})]),
                   cursor_line("assistant", "", [("AskQuestion", PICKER)])])
        self.assertIn("tool-in-question-turn", {f["code"] for f in r["findings"]})

    def test_fat_picker_fails(self) -> None:
        fat = {**PICKER, "options": [{"id": "A", "label": "A — fill on load (pros: quick; cons: exposes)"}]}
        r = grade([cursor_line("user", "go"), cursor_line("assistant", BODY, [("AskQuestion", fat)])])
        self.assertIn("fat-picker", {f["code"] for f in r["findings"]})

    def test_bare_ask_fails(self) -> None:
        r = grade([cursor_line("user", "/ground-prd INIT-EVAL-101"),
                   cursor_line("assistant", "I found two sources. Which one should I use?")], picker=False)
        self.assertIn("bare-ask", {f["code"] for f in r["findings"]})

    def test_thin_picker_fails(self) -> None:
        r = grade([cursor_line("user", "go"), cursor_line("assistant", BODY, [("AskQuestion", {"title": "Q1 of 2 — Which"})])])
        self.assertIn("thin-picker", {f["code"] for f in r["findings"]})

    def test_no_picker_when_expected(self) -> None:
        r = grade([cursor_line("user", "go"), cursor_line("assistant", BODY)], picker=True)
        self.assertIn("no-picker", {f["code"] for f in r["findings"]})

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
        r = trace_grader.grade(transcript.turns(events), False, "INIT-EVAL-101")
        self.assertTrue(r["pass"], r)


class SimulatedPmTest(unittest.TestCase):
    def test_takes_recommendation(self) -> None:
        self.assertEqual(simulated_pm.answer(BODY), "B — suggest on focus")

    def test_scripted_answer(self) -> None:
        a = simulated_pm.answer(BODY, "scripted", [{"match": "which shape", "answer": "A"}])
        self.assertTrue(a.startswith("A"))

    def test_colon_heading_is_a_question(self) -> None:
        text = BODY.replace("## Q1 of 2 — Which shape", "## Q1 of 2: Which shape")
        self.assertEqual(simulated_pm.answer(text), "B — suggest on focus")
        r = grade([cursor_line("user", "go"), cursor_line("assistant", text)], picker=False)
        self.assertEqual(r["questions"], 1)

    def test_no_question_continues(self) -> None:
        self.assertEqual(simulated_pm.answer("Done."), "continue")


class MustAskTest(unittest.TestCase):
    def test_fixture_outline_asks_everything_it_owes(self) -> None:
        m, _ = pm.manifest((ROOT / "tests/fixtures/outline/outline/INIT-FX-010.md").read_text(encoding="utf-8"))
        r = must_ask.grade(m, ["shape", "adjacent-change", "exposure", "success"])
        self.assertTrue(r["pass"], r)

    def test_settled_shape_is_missing(self) -> None:
        m, _ = pm.manifest((ROOT / "tests/fixtures/outline/outline/bad-decided-shape.md").read_text(encoding="utf-8"))
        self.assertIn("shape", must_ask.grade(m, ["shape"])["missing"])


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


class ItemIdTest(unittest.TestCase):
    def test_candidate_takes_its_folder_id(self) -> None:
        self.assertEqual(pm.initiative_of(Path("docs/prd/demo-item-a1b2/1.md"))[1], "demo-item-a1b2")
        self.assertEqual(pm.initiative_of(Path("docs/prd/INIT-FX-030.md"))[1], "INIT-FX-030")

    def test_external_refs_use_known_ids(self) -> None:
        prose = "Depends on demo-item-a1b2 REQ-02 and on 030 REQ-01; see REQ-03."
        starts, short = pm.external_refs(prose, {"demo-item-a1b2", "INIT-FX-030", "other-item-x9z8"}, "other-item-x9z8")
        self.assertEqual(len(starts), 2)
        self.assertEqual(short, ["030 REQ-01"])


class WalkCheckTest(unittest.TestCase):
    def test_post_promote_record(self) -> None:
        w = walk_check.walk(ROOT / "tests/fixtures/walk/post-promote/docs", "INIT-FX-030")
        self.assertTrue(w["pass"], w)
        self.assertEqual(w["phase"], "post-promote")
        self.assertEqual(w["record"]["promote"]["chosen_n"], 1)
        self.assertFalse(w["record"]["promote"]["override"])

    def test_report_joins_walk_records(self) -> None:
        import contextlib, io, types
        with tempfile.TemporaryDirectory() as d:
            w = walk_check.walk(ROOT / "tests/fixtures/walk/post-promote/docs", "INIT-FX-030")
            (Path(d) / "walk.json").write_text(json.dumps(w), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run_evals.cmd_report(types.SimpleNamespace(dir=d))
            self.assertIn("| INIT-FX-030 | post-promote | ✅ |", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
