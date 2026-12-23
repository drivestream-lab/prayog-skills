"""Validate a plan review: the judge's record of a cross-repo build plan.

Usage: prayog lint plan-review docs/plan/{id}-review.md

The judge (a fresh chat or a sub-agent given only the files) scores six rows and derives the outcome.

Rows: P1 every covered repo's waves are planned and every impacted repo is covered or waiting ·
P2 a library is released before a wave that needs it · P3 nothing is switched on for users before every
provider it needs is live · P4 the critical path has no avoidable wait and no repo is a bottleneck it need
not be · P5 each wave can be tested on its own (its needs are met by stubs or released providers) ·
P6 the repos still specifying are honestly waiting, and what they will change is said.

Manifest (```json under ## manifest):
  {item, round, rows: [{id: P1..P6, verdict: PASS | FAIL | ACCEPTED, quote, question?, reason?}],
   critical_path: ["<repo> W<n>", ...], history, carried, escalation?,
   recommend: {action: pass | findings | failed}, handoff: {stage: review-plan, outcome, forge?}}

Findings:
  leaked-brief        no judge {mode: new-chat | sub-agent}, or a sub-agent brief carrying more than the fixed one
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as the other judges)
  no-critical-path   the critical path is not named (P4 rests on it)
  lost-history / dropped-finding / unescalated-exhaustion   the loop (references/escalation.md; its questions in
                     docs/plan/{id}-questions.md): at the cap the owner's choice decides — accept → pass,
                     upstream (the cause is in a signed paper) → failed, stop → failed
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

SKILL = "review-plan"
ROWS = ("P1", "P2", "P3", "P4", "P5", "P6")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    verdicts, problems = pm.judge_rows(m, ROWS, path, "plan", SKILL)
    errs += problems
    if not m.get("critical_path"):
        errs.append("no-critical-path: name the critical path (the chain of waves the item's finish waits on)")
    want = "findings" if "FAIL" in verdicts.values() else "pass"
    item = str(m.get("item") or path.stem.replace("-review", ""))
    plans = path.resolve().parent
    lerrs, want = pm.judge_loop(m, SKILL, want, plans / f"{item}-questions.md",
                                [r for r, v in verdicts.items() if v == "FAIL"], "failed", plans / f"{item}.md")
    errs += lerrs
    errs += pm.judge_context(m, SKILL, item)
    errs += pm.judge_close(m, ROWS, SKILL, want)
    return errs
