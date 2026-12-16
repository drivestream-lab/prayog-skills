"""Validate a solution review: the judge's record, checked for what must not rest on its word.

Usage: prayog lint solution-review docs/solution/{id}-review.md

The judge (a fresh chat or a sub-agent given only the files) scores five rows and
challenges every `out` row of the impact map; the next step is derived from them.

Manifest (```json under ## manifest):
  {item, round, rows: [{id: D1..D8, verdict: PASS | FAIL | ACCEPTED, quote, question?, reason?}],
   outs: [{repo, verdict: agree | disagree, note}],
   recommend: {action: pass | findings | impact},
   handoff: {stage: review-solution, outcome: pass | findings | impact, next}}

Rows: D1 every PRD requirement lands in an impacted repo · D2 one provider per contract ·
D3 no cycle in the order · D4 in/maybe evidence is a use site that reads back · D5 every out challenged ·
D6 every PRD contract adopted by its CTR id · D7 compatibility and rollout fit the change ·
D8 risks and sensitivity points (each risk names the requirement it threatens).

Findings:
  bad-manifest      missing / invalid manifest or vocabulary
  bad-stamp-lane    the stamp does not name review-solution and its lane
  missing-row       a row D1–D5 without a PASS / FAIL verdict and a quote
  unchallenged-out  an out row of the impact map is not in `outs`
  bad-risk          a risk names no requirement it threatens (REQ-nn), or no decision/contract it comes from
  wrong-next-step   recommend.action differs from what the rows require (a disagreed out → impact;
                    any FAIL → findings; else pass)
  bad-handoff       handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

SKILL = "review-solution"
ROWS = ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or path.stem.replace("-review", ""))
    verdicts, problems = pm.judge_rows(m, ROWS, path, "solution", SKILL)
    errs += problems
    impact = path.resolve().parents[1] / "impact" / f"{item}.md"
    outs = set()
    if impact.is_file():
        im = pm.manifest(impact.read_text(encoding="utf-8"))[0] or {}
        outs = {str(r.get("repo")).split("/")[-1] for r in im.get("repos") or []
                if isinstance(r, dict) and r.get("verdict") == "out"}
    judged = {str(o.get("repo")).split("/")[-1]: o for o in m.get("outs") or [] if isinstance(o, dict)}
    for r in sorted(outs - set(judged)):
        errs.append(f"unchallenged-out: {r} is out in the impact map; challenge it (agree | disagree, why)")
    if any(o.get("verdict") == "disagree" for o in judged.values()):
        want = "impact"
    elif "FAIL" in verdicts.values():
        want = "findings"
    else:
        want = "pass"
    for r in m.get("risks") or []:
        if not isinstance(r, dict) or not pm.id_regex("REQ").match(str(r.get("threatens"))) or not r.get("from") \
                or not r.get("why"):
            errs.append(f"bad-risk: a risk is {{from: <SLD-nn | CTR-nn>, threatens: REQ-nn, why}}: {r}")
    errs += pm.judge_close(m, ROWS, SKILL, want)
    return errs
