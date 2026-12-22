"""Context gaps (references/question-message.md § Context gaps): a question the intake's context would have answered
carries `context-gap: <part>`, counted per round in the outline and the readiness report. A gap is a warning shown
at the gate, never a stop; only a malformed tag or count, or a cited intake line the intake does not hold, is
refused."""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm  # noqa: E402
from prayog.commands import check  # noqa: E402
from prayog.rules.papers import outline as outline_lint  # noqa: E402
from prayog.rules.papers import readiness as readiness_lint  # noqa: E402

FX = ROOT / "tests" / "fixtures"
OUTLINE, INTAKE = FX / "outline" / "outline" / "INIT-FX-010.md", FX / "outline" / "intake" / "INIT-FX-010.md"
WALK = FX / "walk" / "post-promote"   # meta: intake, outline, live PRD, readiness report and log for INIT-FX-030
GIVEN = "About a third of checks repeat a name checked in the last 30 days"   # a line of INIT-FX-010's facts


def edit(path: Path, change, front: str = "") -> None:
    text = path.read_text(encoding="utf-8")
    if front:
        text = text.replace("---\n", "---\n" + front, 1)
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")


def codes(errs: list[str], code: str) -> list[str]:
    return [e for e in errs if e.startswith(code)]


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.d)


class Outline(Base):
    def lint(self, change=lambda m: None, front: str = "") -> list[str]:
        (self.d / "docs" / "outline").mkdir(parents=True, exist_ok=True)
        (self.d / "docs" / "intake").mkdir(exist_ok=True)
        p = self.d / "docs" / "outline" / "INIT-FX-010.md"
        shutil.copy(OUTLINE, p)
        shutil.copy(INTAKE, self.d / "docs" / "intake" / "INIT-FX-010.md")
        edit(p, change, front)
        return outline_lint.lint(p)

    @staticmethod
    def tag(part="actors", rnd=1, counts=None, rests=None):
        def change(m):
            q = m["questions"][0]
            q.update(context_gap=part, round=rnd)
            if rests:
                q["rests_on"] = rests
            if counts is not None:
                m["context_gaps"] = counts
        return change

    def test_a_tagged_question_counted_in_its_round_is_clean(self) -> None:
        self.assertEqual(self.lint(self.tag(counts={"1": 1})), [])

    def test_an_unknown_part_is_refused(self) -> None:
        self.assertTrue(codes(self.lint(self.tag(part="budget", counts={"1": 1})), "bad-context-gap: Q1's context gap"))

    def test_counts_that_do_not_match_the_tags_are_refused(self) -> None:
        self.assertTrue(codes(self.lint(self.tag()), "bad-context-gap: the outline's context_gaps"))
        self.assertTrue(codes(self.lint(self.tag(counts={"1": 2})), "bad-context-gap: the outline's context_gaps"))
        self.assertTrue(codes(self.lint(lambda m: m.update(context_gaps={"2": 1})), "bad-context-gap"))

    def test_a_tag_with_no_round_is_refused(self) -> None:
        self.assertTrue(codes(self.lint(self.tag(rnd=None, counts={})), "bad-context-gap: Q1 is tagged"))

    def test_a_tag_on_a_question_the_context_answered_is_refused(self) -> None:
        errs = self.lint(self.tag(counts={"1": 1}, rests=f"repeats are common [observed: intake § Context, {GIVEN}]"))
        self.assertTrue(codes(errs, "bad-context-gap: Q1 rests on the intake's context"), errs)

    def test_a_cited_intake_line_must_be_in_the_intake(self) -> None:
        cite = lambda line: lambda m: m["questions"][0].update(  # noqa: E731
            rests_on=f"repeats are common [observed: intake § Context, {line}]")
        self.assertEqual(self.lint(cite(f'"{GIVEN}"')), [])
        self.assertTrue(codes(self.lint(cite("Most checks repeat")), "bad-intake-cite: Q1 cites"))

    def test_a_kind_that_brings_no_context_carries_no_tag(self) -> None:
        errs = self.lint(self.tag(counts={"1": 1}), front="kind: bug\n")
        self.assertTrue(codes(errs, "bad-context-gap: the outline tags Q1"), errs)

    def test_an_objective_that_serves_no_stated_programme_objective_is_a_warning(self) -> None:
        pm.warnings()
        errs = self.lint(lambda m: m["objective"]["serves"].update(programme=pm.NOT_STATED))
        self.assertEqual(errs, [])
        self.assertTrue([w for w in pm.warnings() if w.startswith("context-gap: objective")])


class Readiness(Base):
    def setUp(self) -> None:
        super().setUp()
        shutil.copytree(WALK, self.d / "meta")
        self.report = self.d / "meta" / "docs" / "readiness" / "INIT-FX-030" / "report.md"
        self.log = self.report.parent / "questions.md"
        self.base = readiness_lint.lint(self.report)

    def tag(self, part: str = "actors", rests: str | None = None) -> None:
        text = self.log.read_text(encoding="utf-8")
        text = text.replace("- applies-to: 1\n- targets: R18", f"- applies-to: 1\n- targets: R18\n- context-gap: {part}", 1)
        if rests:
            text = re.sub(r"(## Q1 .*?- rests-on: ).*?\n", lambda m: m.group(1) + rests + "\n", text, count=1, flags=re.S)
        self.log.write_text(text, encoding="utf-8")

    def new(self) -> list[str]:
        return [e for e in readiness_lint.lint(self.report) if e not in self.base]

    def test_the_report_counts_the_logs_tags_per_round(self) -> None:
        self.tag()
        self.assertTrue(codes(self.new(), "bad-context-gap: the readiness report's context_gaps"))
        edit(self.report, lambda m: m.update(context_gaps={"1": 1}))
        self.assertEqual(self.new(), [])

    def test_an_unknown_part_and_a_tag_on_a_cited_context_fact_are_refused(self) -> None:
        edit(self.report, lambda m: m.update(context_gaps={"1": 1}))
        self.tag("budget", rests="the bound is ten seconds [observed: intake § Context, no such line]")
        new = self.new()
        self.assertTrue(codes(new, "bad-context-gap: Q1's context gap 'budget'"), new)
        self.assertTrue(codes(new, "bad-context-gap: Q1 rests on the intake's context"), new)
        self.assertTrue(codes(new, "bad-intake-cite: Q1 cites intake § Context 'no such line'"), new)


class Gate(Base):
    def test_the_prd_gate_calls_out_the_facts_to_supply_next_time_and_every_gate_shows_the_context(self) -> None:
        shutil.copytree(WALK, self.d / "meta")
        meta = self.d / "meta"
        log = meta / "docs" / "readiness" / "INIT-FX-030" / "questions.md"
        log.write_text(log.read_text(encoding="utf-8").replace("- targets: R18", "- targets: R18\n- context-gap: facts",
                                                               1), encoding="utf-8")
        s = check.gate_summary("prd", "INIT-FX-030", meta, None, [], "initiative")
        self.assertIn("facts to supply next time: facts (readiness Q1)", s["callouts"])
        self.assertIn("facts to supply next time: objective (PRD objective.serves.programme not stated)", s["callouts"])
        self.assertEqual(len(s["context"]), 1)
        self.assertTrue(s["context"][0].startswith("context supplied · 2 context gap(s): "), s["context"])
        later = check.gate_summary("solution", "INIT-FX-030", meta, None, [], "initiative")
        self.assertFalse([c for c in later["callouts"] if c.startswith("facts to supply")])   # only the PM lane's gate
        self.assertEqual(check.gate_summary("prd", "INIT-FX-030", meta, None, [], "bug")["context"], [])

    def test_the_context_state_is_supplied_partial_or_missing(self) -> None:
        text = INTAKE.read_text(encoding="utf-8")
        self.assertEqual(pm.context_state(text, "initiative"), "supplied")
        self.assertEqual(pm.context_state(re.sub(r"### actors\n.*?\n\n", "", text, flags=re.S), "initiative"),
                         "partial")
        self.assertEqual(pm.context_state(re.sub(r"## context\n.*?(?=## context-check)", "## context\n\n", text,
                                                 flags=re.S), "initiative"), "missing")
        self.assertIsNone(pm.context_state(text, "bug"))


if __name__ == "__main__":
    unittest.main()
