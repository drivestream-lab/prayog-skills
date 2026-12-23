"""Validate a wave review: the judge's record of a wave's closeout.

Usage: prayog lint wave-review docs/spec/{id}/closeout/reviews/W{wave}.md

The judge (a fresh chat or a sub-agent given only the files) checks that what the closeout claims is
true and evidenced, and derives the outcome.

Rows: W1 every requirement the wave claims is implemented by its merged tasks · W2 every claim has a test
that proves it — including its numbers (a time, a limit, a count) · W3 the wave's acceptance cases ran
and pass · W4 the contracts the wave provides hold against the real implementation, not only the stub ·
W5 nothing is left open (blocking review findings resolved, stops answered).

Manifest (```json under ## manifest):
  {item, wave, round, rows: [{id: W1..W5, verdict: PASS | FAIL | ACCEPTED, quote, question?, reason?}],
   claims: [{req: REQ-nn, verdict: evidenced | unevidenced, evidence: "<test or case that proves it>"}],
   history, carried, escalation?,
   recommend: {action: pass | findings | failed}, handoff: {stage: review-wave, outcome}}

Findings:
  leaked-brief        no judge {mode: new-chat | sub-agent}, or a sub-agent brief carrying more than the fixed one
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as the other judges)
  unjudged-claim   a requirement the closeout claims is not judged, or is "evidenced" with no evidence
  lost-history / dropped-finding / unescalated-exhaustion   the loop (references/escalation.md; its questions in
                   docs/spec/{id}/closeout/questions/W{wave}.md): at the cap the owner's choice decides —
                   accept → pass, upstream (the cause is in a signed paper) → failed, stop → failed
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

SKILL = "review-wave"
ROWS = ("W1", "W2", "W3", "W4", "W5")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    verdicts, problems = pm.judge_rows(m, ROWS, path, "closeout", SKILL)
    errs += problems
    closeout = path.resolve().parents[1] / f"W{m.get('wave')}.md"
    log = path.resolve().parents[1] / "questions" / f"W{m.get('wave')}.md"
    claimed = {str(r.get("req")) for r in (pm.manifest(closeout.read_text(encoding="utf-8"))[0] or {}).get("reqs")
               or [] if isinstance(r, dict)} if closeout.is_file() else set()
    judged = {str(c.get("req")): c for c in m.get("claims") or [] if isinstance(c, dict)}
    for req in sorted(claimed, key=pm.id_key):
        c = judged.get(req)
        if not c or c.get("verdict") not in ("evidenced", "unevidenced") or \
                (c["verdict"] == "evidenced" and not str(c.get("evidence") or "").strip()):
            errs.append(f"unjudged-claim: {req} is claimed met by the closeout; judge it (evidenced with the test "
                        f"that proves it, or unevidenced)")
    want = "findings" if "FAIL" in verdicts.values() or \
        any(c.get("verdict") == "unevidenced" for c in judged.values()) else "pass"
    failing = [r for r, v in verdicts.items() if v == "FAIL"] + \
        sorted(q for q, c in judged.items() if c.get("verdict") == "unevidenced")
    lerrs, want = pm.judge_loop(m, SKILL, want, log, failing, "failed", closeout)
    errs += lerrs
    errs += pm.judge_context(m, SKILL, f"{m.get('item')} --wave {m.get('wave')}")
    errs += pm.judge_close(m, ROWS, SKILL, want, "the rows and claims")
    return errs
