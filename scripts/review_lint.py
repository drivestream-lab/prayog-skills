#!/usr/bin/env python3
"""Validate a spec review (references/prompt-architecture.md: Validate).

Usage: review_lint.py docs/spec/{id}/review.md

Checks what must not be left to the judge's word: every row S1–S10 is scored
with a quote that occurs verbatim in a package file, severities fit verdicts,
the lint evidence (spec_lint, tests_lint) is respected, and the next step is
derived from the rows. Rules: skills/review-spec/references/spec-checks.md.

Findings:
  bad-manifest      missing / invalid manifest, key, type or vocabulary
  missing-section   a required section is missing
  bad-stamp-lane    the stamp does not name review-spec and its lane
  missing-row       a row S1–S10 without a PASS / FAIL / N/A verdict
  unquoted-verdict  a row whose quote is empty or does not occur in its source
  bad-severity      a FAIL without should-fix / critical, a PASS / N/A with one,
                    or an S1 / S7 / S10 FAIL that is not critical (S1 and S7
                    leave a REQ unprovable; S10 is the product boundary)
  unscored-decision S4 does not cover every spec decision
  round-mismatch    the review, spec and test cases are not on the same round
  lost-history      the ledger does not keep every earlier round
  dropped-finding   a FAIL of the previous round is not carried (resolved with a
                    quote, or still open)
  unescalated-exhaustion / second-extension / uncovered-risk
                    the loop reached its cap without the owner's escalation, was
                    extended twice, or accepts a critical finding without its risk
  leaked-brief      judge mode missing, or a sub-agent brief carrying more than
                    the fixed brief and the repo location (the author's reasoning
                    must not reach the judge)
  lint-overruled    the recommendation is pass while spec_lint or tests_lint fail
  wrong-next-step   recommend.action differs from what the rows require
  unnumbered-reasons / unanchored-reason
                    reasons without id and text, or citing no row
  bad-handoff       handoff does not match the outcome and the workflow
  borrowed-answer   a declared read outside the read scope
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import spec_lint  # noqa: E402
import tests_lint  # noqa: E402

SKILL = "review-spec"
SECTIONS = ("summary", "rows", "recommendation", "manifest")
ROWS = pm.check_rows("S")
BRIEF = "Run /review-spec {id}{at}. Read only the files your read scope allows; you have no other context."
AT = " in the repo at <path>"  # the one variable part: where the repo is (a judge that does not start in it)
CRITICAL_WHY = {"S1": "a REQ is not built or tested as written", "S7": "a wave cannot prove its REQs",
                "S10": "a product decision made by engineering"}
FIXED_READS = ["../*-meta/docs/prd/{own}.md", "docs/spec/{own}/*", "docs/grounding/{own}/*", "tests/*", ".harness/profile.yaml",
               "docs/specification/*", "AGENTS.md", "README.md"]


def brief_ok(brief: str, own: str, at: str | None = None) -> bool:
    """The brief is exactly the fixed sentence, with the repo location the record names in `judge.at` (one path,
    no spaces) — compared as strings, never matched as a pattern."""
    if at is not None and (not str(at).strip() or len(str(at).split()) != 1):
        return False
    want = BRIEF.format(id=own, at=AT.replace("<path>", str(at)) if at else "")
    return " ".join(str(brief or "").split()) == want


def squash(s: str) -> str:
    return " ".join(s.split())


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    repo = path.resolve().parents[3]
    roots = pm.source_scope(repo)
    scope = FIXED_READS + roots + pm.DESIGN_READS + pm.consumer_reads(repo, own)

    lint_errs = spec_lint.lint(repo / "docs" / "spec" / own / "spec.md")
    cases = repo / "docs" / "spec" / own / "test-cases.md"
    lint_errs += tests_lint.lint(cases) if cases.is_file() else [f"unspecified: no docs/spec/{own}/test-cases.md"]

    rows = m.get("rows") if isinstance(m.get("rows"), dict) else {}
    s10_fail = critical = False
    for rid in ROWS:
        row = rows.get(rid)
        if not isinstance(row, dict) or row.get("verdict") not in pm.vocab("row_verdict"):
            errs.append(f"missing-row: {rid} has no PASS / FAIL / N/A verdict")
            continue
        v, sev, quote, src = row["verdict"], row.get("severity"), row.get("quote"), row.get("source")
        if sev not in pm.vocab("severity") or (v == "FAIL") == (sev == "none"):
            errs.append(f"bad-severity: {rid} {v} with severity {sev!r}")
        if rid in ("S1", "S7", "S10") and v == "FAIL" and sev != "critical":
            errs.append(f"bad-severity: an {rid} FAIL is always critical ({CRITICAL_WHY[rid]})")
        s10_fail |= rid == "S10" and v == "FAIL"
        critical |= v == "FAIL" and sev == "critical"
        in_scope = isinstance(src, str) and pm.read_scope([src], scope, own) == []
        body = (repo / src).read_text(encoding="utf-8", errors="replace") \
            if in_scope and ".." not in Path(src).parts and (repo / src).is_file() else None
        if pm.blank(quote) or body is None or squash(quote) not in squash(body):
            errs.append(f"unquoted-verdict: {rid} quote does not occur verbatim in its source {src!r}")

    spec_m = pm.manifest((repo / "docs" / "spec" / own / "spec.md").read_text(encoding="utf-8"))[0] or {} \
        if (repo / "docs" / "spec" / own / "spec.md").is_file() else {}
    decision_ids = {d.get("id") for d in spec_m.get("decisions") or [] if isinstance(d, dict)}
    covers = set((rows.get("S4") or {}).get("covers") or []) if isinstance(rows.get("S4"), dict) else set()
    if decision_ids - covers:
        errs.append(f"unscored-decision: S4 covers {sorted(covers)}; it must score every decision "
                    f"{sorted(decision_ids)}")
    judge = m.get("judge") if isinstance(m.get("judge"), dict) else {}
    if judge.get("mode") not in pm.vocab("judge_mode"):
        errs.append(f"leaked-brief: judge.mode must be one of {pm.vocab('judge_mode')}")
    elif judge["mode"] == "sub-agent" and not brief_ok(judge.get("brief"), own, judge.get("at")):
        errs.append(f"leaked-brief: a sub-agent's brief is exactly {BRIEF.format(id=own, at=AT)!r}, with the "
                    f"repo location named in judge.at (or neither); anything more carries the author's context")
    # ledger: one round across the package, every earlier round kept, every finding carried
    cases_m = pm.manifest(cases.read_text(encoding="utf-8"))[0] or {} if cases.is_file() else {}
    lerrs, rnd, hist = pm.check_ledger(m)
    errs += lerrs
    if not (spec_m.get("round") == cases_m.get("round") == rnd):
        errs.append(f"round-mismatch: review round {rnd}, spec {spec_m.get('round')}, test cases "
                    f"{cases_m.get('round')}; the review judges the current round of the whole package")
    if hist:
        carried = {c.get("row"): c for c in m.get("carried") or [] if isinstance(c, dict)}
        for f in hist[-1].get("failed") or []:
            c = carried.get(f)
            if c is None or c.get("status") not in ("resolved", "still-open"):
                errs.append(f"dropped-finding: {f} failed in round {rnd - 1}; carry it as resolved (with a quote "
                            f"of the fix) or still-open")
            elif c["status"] == "resolved" and pm.blank(c.get("quote")):
                errs.append(f"dropped-finding: {f} is resolved without a quote of the fix")
            elif c["status"] == "still-open" and (rows.get(f) or {}).get("verdict") != "FAIL":
                errs.append(f"dropped-finding: {f} is carried still-open but this round scores it "
                            f"{(rows.get(f) or {}).get('verdict')}")
    need = "back-to-pm" if s10_fail else "findings" if critical or lint_errs else "pass"
    answered = {b["id"]: b["fields"] for b in pm.question_blocks((repo / "docs/spec" / own / "questions.md").read_text(
        encoding="utf-8")) if b["fields"].get("answer")} if (repo / "docs/spec" / own / "questions.md").is_file() else {}
    open_critical = [rid for rid in ROWS if isinstance(rows.get(rid), dict) and rows[rid].get("verdict") == "FAIL"
                     and rows[rid].get("severity") == "critical"]
    eerrs, choice = pm.check_escalation(m, rnd=rnd, hist=hist, cap=pm.loop_cap(SKILL), looping=need == "findings",
                                        answered=answered, open_critical=open_critical, node=SKILL)
    errs += eerrs
    if choice:
        need = {"accept": "pass", "extend": "findings", "upstream": "back-to-pm", "stop": "stop"}[choice]
        if choice == "accept" and lint_errs:
            errs.append(f"lint-overruled: a lint finding cannot be accepted as a risk ({lint_errs[0]})")
        if choice == "accept":  # the accepted rows outlive this review in the spec's callouts
            esc = m.get("escalation") or {}
            errs += pm.acceptance_problems([{**a, "question": esc.get("q")} for a in esc.get("accepted") or []
                                            if isinstance(a, dict)],
                                           repo / "docs" / "spec" / own / "spec.md", SKILL, answered)
    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    action = rec.get("action")
    if action not in pm.vocab("review_action"):
        errs.append(f"bad-manifest: recommend.action {action!r} not in {pm.vocab('review_action')}")
    else:
        if action == "pass" and lint_errs and choice != "accept":
            errs.append(f"lint-overruled: recommend pass while the package fails lint ({lint_errs[0]})")
        elif action != need:
            errs.append(f"wrong-next-step: recommend {action}; the rows require {need} "
                        f"(S10 fail: {s10_fail}, critical fail: {critical}, lint findings: {len(lint_errs)})")
        errs += pm.check_handoff(m, SKILL, pm.handoff_outcome("review_outcome", action))
    reasons = rec.get("reasons")
    if not isinstance(reasons, list) or not reasons or any(
            not isinstance(r, dict) or pm.blank(r.get("id")) or pm.blank(r.get("text")) for r in reasons):
        errs.append("unnumbered-reasons: recommend.reasons needs [{id, text, rows}, ...]")
    else:
        errs += [f"unanchored-reason: reason {r.get('id')} names no rows (rows: [S1, …])"
                 for r in reasons if not (r.get("rows") and set(map(str, r["rows"])) <= set(ROWS)) and not lint_errs]
    errs += pm.read_scope(m.get("read"), scope, own, SKILL)
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    m, own = pm.manifest(text)[0] or {}, path.parent.name
    repo, root = pm.frontmatter(text).get("repo", ""), path.resolve().parents[3]
    action = (m.get("recommend") or {}).get("action", "")
    outcome = pm.handoff_outcome("review_outcome", action) or ""
    notes = [f"{rid} should-fix" for rid, r in sorted((m.get("rows") or {}).items(),
                                                       key=lambda kv: int(kv[0][1:]))
             if isinstance(r, dict) and r.get("severity") == "should-fix"] if action == "pass" else None
    prd_path = pm.grounding_snapshot(root, own)
    prd = (pm.manifest(prd_path.read_text(encoding="utf-8"))[0] or {}) if prd_path else {}
    g = root / "docs" / "grounding" / own / "report.md"
    programme = (pm.manifest(g.read_text(encoding="utf-8"))[0] or {}).get("programme_repos") if g.is_file() else None
    return pm.next_step(SKILL, outcome, own, notes=notes,
                        others=pm.other_repos(prd, repo, programme, root=root, iid=own) if action == "pass" else None) + pm.handoff_line(SKILL, outcome, path)


def main(argv: list[str]) -> int:
    return pm.run_main(argv, lint, __doc__, after_pass)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
