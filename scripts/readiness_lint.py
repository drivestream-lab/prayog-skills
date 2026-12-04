#!/usr/bin/env python3
"""Validate a readiness report (references/prompt-architecture.md: Validate).

Usage: readiness_lint.py docs/readiness/{id}/report.md

The report ends with `## manifest` (one json block) declaring the judge's
verdicts, red team and recommendation. This script computes what must not be
left to judgment and checks the declaration against it:
  - it runs prd_lint on every candidate (lint is evidence),
  - it reads questions.md for unanswered blocking questions,
  - it recomputes handover from the rows,
  - it derives the next step from those facts.

Findings:
  bad-manifest         missing / invalid manifest, key, type or vocabulary
  missing-candidate    a declared candidate file does not exist, or a candidate
                       on disk is not scored
  missing-row          a candidate lacks an R / V / H row
  unquoted-verdict     a row without a quote
  bad-severity         a V / H FAIL without should-fix / critical, or a PASS with one
  lint-overruled       prd_lint fails the candidate but its matching row is PASS,
                       or handover is yes
  handover-mismatch    declared handover differs from the rows
  question-log         questions.md fails questions_lint
  wrong-next-step      recommend.action / n differ from what the facts require
  unred-teamed-prd     one handover-yes candidate, no skip, and no RIVAL red team
  strawman-rival       a RIVAL that does not do the same job, or names no shape
                       or assumption
  unnumbered-reasons   recommend has no reasons, or a reason without id and text
  borrowed-answer      a declared read outside the read scope
  unjudged-adjacent    a PRD adjacent entry with no adjacent_checks verdict
  unjudged-exposure    a PRD exposure with no exposure_checks verdict
  unjudged-data        a PRD data_flows entry with no data_checks verdict
  unjudged-input       a PRD untrusted_input entry with no input_checks verdict
  unasked-pm-decision  an exposure, non-stands adjacent line or data flow whose
                       decision is not the PM's (outline / readiness with a q)
                       and that no pending_decisions entry puts to the PM
  honesty-overruled    an item check says holds: false but H1 is not a critical FAIL
  thin-check           an item check or H1 quote without a defined prose id
  weak-rival           a RIVAL that names no cost of the candidate it removes
  red-team-lost        a rival candidate exists but the report has no red_team
  unanchored-reason    a recommend reason that cites no candidate n or row id
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prd_lint  # noqa: E402
import questions_lint  # noqa: E402

R_ROWS = [f"R{i}" for i in range(1, 16)] + ["R7a", "R7b"]
V_ROWS = [f"V{i}" for i in range(1, 7)]
H_ROWS = ["H1"]
MATERIAL = set(R_ROWS) - {"R13", "R7"}          # R7 is material when declared so
ANCHOR = re.compile(r"\b(n\s*=\s*\d|candidate\s+\d|R\d{1,2}[ab]?|V\d|H1|(CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b", re.I)
VERDICTS = {"PASS", "FAIL", "N/A"}
SEVERITY = {"none", "should-fix", "critical"}
ACTIONS = {"answer-questions", "revise", "draft-rival", "promote"}
RT_VERDICTS = {"RIVAL", "SKIP"}
SECTIONS = ["impact", "grounding", "questions", "eval", "manifest"]
# prd_lint finding → the row it is evidence for
LINT_ROW = {
    "manifest-drift": "V5", "dangling-id": "V5", "unqualified-external-id": "V5",
    "decision-without-question": "V5", "outline-answer-lost": "V5",
    "uncovered-cap": "R2", "negative-path-gap": "R4", "exposure-undecided": "R5",
    "bad-destination": "R15", "success-is-output": "R15", "data-flow-undecided": "R7b",
    "input-undecided": "R7a",
    "assumption-without-confirm": "R8", "kill-assumption-after-gate": "R8",
    "assumption-open-at-gate": "R8", "adjacent-undecided": "V2", "missing-supersedes": "V2",
    "cites-superseded-prd": "V2", "missing-challenge": "R1", "borrowed-answer": "V5",
}
READ_ALLOWED = ["docs/prd/{own}/*.md", "docs/prd/INIT-*.md", "docs/prd/INIT-*/*.md",
                "docs/readiness/{own}/*", "config/service-catalog*.yaml"]


def blank(v) -> bool:
    return not isinstance(v, str) or not v.strip()


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = prd_lint.sections(text)
    errs: list[str] = []
    for name in SECTIONS:
        if name not in secs:
            errs.append(f"missing-section: {name}")
    m, why = prd_lint.manifest(secs)
    if m is None:
        return errs + [f"bad-manifest: {why}"]

    own = path.parent.name
    docs = path.resolve().parent.parent.parent          # docs/
    cand_dir = docs / "prd" / own

    cands = m.get("candidates")
    if not isinstance(cands, list) or not cands:
        return errs + ["bad-manifest: candidates must be a non-empty list"]

    qpath = path.parent / "questions.md"
    qtext = qpath.read_text(encoding="utf-8") if qpath.is_file() else ""
    if qpath.is_file():
        errs += [f"question-log: {e}" for e in questions_lint.lint(qpath)]
    blocking_open = []
    for qid, body in questions_lint.blocks(qtext):
        f = {mm.group(1).lower(): mm.group(2).strip()
             for mm in re.finditer(r"^-[ \t]*([a-z_-]+):[ \t]*(.*)$", body, re.M)}
        if f.get("blocks", "").lower() == "true" and not f.get("answer"):
            blocking_open.append(qid)
    qids = {qid for qid, _ in questions_lint.blocks(qtext)}
    on_disk = sorted(int(p.stem) for p in cand_dir.glob("*.md") if p.stem.isdigit()) if cand_dir.is_dir() else []
    scored = []
    handover_yes: list[int] = []
    for c in cands:
        n = c.get("n") if isinstance(c, dict) else None
        if not isinstance(n, int):
            errs.append("bad-manifest: each candidate needs an int n")
            continue
        scored.append(n)
        cfile = cand_dir / f"{n}.md"
        if not cfile.is_file():
            errs.append(f"missing-candidate: docs/prd/{own}/{n}.md does not exist")
            continue
        rows = c.get("rows") if isinstance(c.get("rows"), dict) else {}
        material_fail, critical = 0, 0
        for rid in R_ROWS + V_ROWS + H_ROWS:
            row = rows.get(rid)
            if not isinstance(row, dict) or row.get("verdict") not in VERDICTS:
                errs.append(f"missing-row: candidate {n} {rid} has no PASS / FAIL / N/A verdict")
                continue
            if blank(row.get("quote")):
                errs.append(f"unquoted-verdict: candidate {n} {rid} has no quote")
            v = row["verdict"]
            if rid in V_ROWS + H_ROWS:
                sev = row.get("severity")
                if sev not in SEVERITY or (v == "FAIL" and sev == "none") or (v != "FAIL" and sev != "none"):
                    errs.append(f"bad-severity: candidate {n} {rid} {v} with severity {sev!r}")
                if v == "FAIL" and sev == "critical":
                    critical += 1
            elif v == "FAIL" and (rid in MATERIAL or (rid == "R7" and row.get("material") is True)):
                material_fail += 1
        # J1/J2: the judge declares a verdict per adjacent line, exposure and storage
        pm, _ = prd_lint.manifest(prd_lint.sections(cfile.read_text(encoding="utf-8")))
        pm = pm or {}
        pids = {x.get("id") if isinstance(x, dict) else x
                for k in ("caps", "reqs", "journeys", "contracts", "open_questions")
                for x in (pm.get("ids") or {}).get(k) or []}
        pids |= {x.get("id") for k in ("assumptions", "decisions") for x in pm.get(k) or [] if isinstance(x, dict)}
        any_false = False

        def judged(item: dict, what: str) -> None:
            nonlocal any_false
            if not isinstance(item.get("holds"), bool) or blank(item.get("quote")):
                errs.append(f"thin-check: candidate {n} {what} needs holds true/false and a quote")
            if item.get("prose_id") not in pids:
                errs.append(f"thin-check: candidate {n} {what} prose_id {item.get('prose_id')!r} is not defined in the candidate")
            if item.get("holds") is False:
                any_false = True

        achecks = [a for a in c.get("adjacent_checks") or [] if isinstance(a, dict)]
        for a in pm.get("adjacent") or []:
            hit = next((x for x in achecks if x.get("prd") == a.get("prd") and x.get("line") == a.get("line")), None)
            if hit is None:
                errs.append(f"unjudged-adjacent: candidate {n} {a.get('prd')} {str(a.get('line'))[:50]!r} has no adjacent_checks entry")
            else:
                judged(hit, f"adjacent {a.get('prd')}")
        echecks = [e for e in c.get("exposure_checks") or [] if isinstance(e, dict)]
        for e in pm.get("exposures") or []:
            hit = next((x for x in echecks if x.get("what") == e.get("what")), None)
            if hit is None:
                errs.append(f"unjudged-exposure: candidate {n} {str(e.get('what'))[:50]!r} has no exposure_checks entry")
            else:
                judged(hit, f"exposure {str(e.get('what'))[:30]!r}")
        dchecks = [x for x in c.get("data_checks") or [] if isinstance(x, dict)]
        for f in pm.get("data_flows") or []:
            if not isinstance(f, dict):
                continue
            hit = next((x for x in dchecks if x.get("data") == f.get("data") and x.get("to") == f.get("to")), None)
            if hit is None:
                errs.append(f"unjudged-data: candidate {n} {str(f.get('data'))[:40]!r} to {f.get('to')} has no data_checks entry")
            else:
                judged(hit, f"data flow {str(f.get('data'))[:30]!r}")
        ichecks = [x for x in c.get("input_checks") or [] if isinstance(x, dict)]
        for u in pm.get("untrusted_input") or []:
            if not isinstance(u, dict):
                continue
            hit = next((x for x in ichecks if x.get("input") == u.get("input")), None)
            if hit is None:
                errs.append(f"unjudged-input: candidate {n} {str(u.get('input'))[:40]!r} has no input_checks entry")
            else:
                judged(hit, f"input {str(u.get('input'))[:30]!r}")

        # D3: product decisions in this candidate that the PM has not made
        dec = {d.get("id"): d for d in pm.get("decisions") or [] if isinstance(d, dict)}
        def pm_made(did) -> bool:
            d = dec.get(did) or {}
            return d.get("source_stage") in ("outline", "readiness") and isinstance(d.get("q"), str)
        owed = [("exposure", e.get("what"), e.get("decision")) for e in pm.get("exposures") or [] if isinstance(e, dict)]
        owed += [("adjacent", a.get("prd"), a.get("decision")) for a in pm.get("adjacent") or []
                 if isinstance(a, dict) and a.get("effect") != "stands"]
        owed += [("data flow", f.get("data"), f.get("decision")) for f in pm.get("data_flows") or [] if isinstance(f, dict)]
        pending = {(x.get("n"), x.get("decision")): x.get("q") for x in m.get("pending_decisions") or [] if isinstance(x, dict)}
        pending_here = False
        for kind, what, did in owed:
            if pm_made(did):
                continue
            q = pending.get((n, did))
            if not (isinstance(q, str) and q in qids):
                errs.append(f"unasked-pm-decision: candidate {n} {kind} {str(what)[:40]!r} ({did}) is not a PM decision "
                            f"and no pending_decisions entry names its question")
            pending_here = True

        h1 = rows.get("H1") if isinstance(rows.get("H1"), dict) else {}
        if any_false and not (h1.get("verdict") == "FAIL" and h1.get("severity") == "critical"):
            errs.append(f"honesty-overruled: candidate {n} has an item check with holds false but H1 is {h1.get('verdict')}")
        if h1 and not any(mm.group(0) in pids for mm in prd_lint.ID.finditer(h1.get("quote") or "")):
            errs.append(f"thin-check: candidate {n} H1 quote cites no prose id of the candidate")

        findings = prd_lint.lint(cfile) + prd_lint.cross_prd(cfile)[0]
        for f in findings:
            code = f.split(":", 1)[0]
            rid = LINT_ROW.get(code)
            if rid and isinstance(rows.get(rid), dict) and rows[rid].get("verdict") == "PASS":
                errs.append(f"lint-overruled: candidate {n} {rid} is PASS but prd_lint says {f}")
        computed = "yes" if material_fail == 0 and critical == 0 and not findings and not pending_here else "no"
        declared = c.get("handover")
        if declared not in ("yes", "no"):
            errs.append(f"bad-manifest: candidate {n} handover must be yes or no")
        elif declared != computed:
            why = f"{material_fail} material FAIL, {critical} critical, {len(findings)} lint finding(s)"
            if findings and declared == "yes":
                errs.append(f"lint-overruled: candidate {n} handover yes but prd_lint fails it ({findings[0]})")
            else:
                errs.append(f"handover-mismatch: candidate {n} declares {declared}, rows give {computed} ({why})")
        if computed == "yes":
            handover_yes.append(n)
    for n in on_disk:
        if n not in scored:
            errs.append(f"missing-candidate: docs/prd/{own}/{n}.md is not scored")

    skip = re.search(r"^red-team:\s*skip\b", qtext, re.M | re.I) is not None

    latest = max(on_disk) if on_disk else max(scored, default=1)
    # answered readiness questions not yet folded into the latest candidate
    unfolded = []
    lm, _ = prd_lint.manifest(prd_lint.sections((cand_dir / f"{latest}.md").read_text(encoding="utf-8"))) \
        if (cand_dir / f"{latest}.md").is_file() else (None, "")
    folded = {d.get("q") for d in (lm or {}).get("decisions", []) if isinstance(d, dict)
              and d.get("source_stage") == "readiness"}
    for qid, body in questions_lint.blocks(qtext):
        ans = re.search(r"^-[ \t]*answer:[ \t]*(\S.*)$", body, re.M)
        scope = re.search(r"^-[ \t]*applies_to:[ \t]*(.+)$", body, re.M)
        applies = {int(x) for x in re.findall(r"\d+", scope.group(1))} if scope else {latest}
        if ans and latest in applies and qid not in folded:
            unfolded.append(qid)

    rt = m.get("red_team")
    if rt is not None:
        if not isinstance(rt, dict) or rt.get("verdict") not in RT_VERDICTS:
            errs.append(f"bad-manifest: red_team.verdict must be one of {sorted(RT_VERDICTS)}")
            rt = None
        elif rt["verdict"] == "RIVAL":
            if rt.get("same_job") is not True or blank(rt.get("rival_shape")) or blank(rt.get("assumption")):
                errs.append("strawman-rival: a RIVAL needs same_job true, a rival_shape and an assumption")
            if blank(rt.get("removes_cost")):
                errs.append("weak-rival: a RIVAL names which cost of the candidate it removes (removes_cost)")
        elif rt["verdict"] == "SKIP" and (blank(rt.get("skip_why")) or not skip):
            errs.append("bad-manifest: SKIP needs skip_why and `red-team: skip` clerked in questions.md")

    if len(on_disk) >= 2 and rt is None:
        errs.append("red-team-lost: a rival candidate exists but red_team is null; keep the red team once run")

    if blocking_open:
        need = ("answer-questions", latest)
    elif unfolded:
        need = ("revise", latest)
    elif latest not in handover_yes:
        need = ("revise", latest)
    elif len(scored) >= 2 or (rt and rt.get("verdict") == "SKIP"):
        need = ("promote", None)            # any handover-yes n
    elif latest < 4:
        need = ("draft-rival", latest + 1)
    else:
        need = ("promote", None)

    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    action, rn = rec.get("action"), rec.get("n")
    if action not in ACTIONS:
        errs.append(f"bad-manifest: recommend.action {action!r} not in {sorted(ACTIONS)}")
    elif action != need[0] or (need[1] is not None and rn != need[1]):
        facts = (f"blocking open {blocking_open or 'none'}, unfolded {unfolded or 'none'}, "
                 f"handover yes {handover_yes or 'none'}, candidates {sorted(scored)}")
        errs.append(f"wrong-next-step: recommend {action} n={rn}; the facts require {need[0]}"
                    f"{'' if need[1] is None else f' n={need[1]}'} ({facts})")
    if action == "promote" and rn not in handover_yes:
        errs.append(f"wrong-next-step: promote n={rn} is not a handover-yes candidate {handover_yes}")
    if need[0] == "draft-rival" and not (rt and rt.get("verdict") == "RIVAL"):
        errs.append("unred-teamed-prd: one handover-yes candidate and no RIVAL red team or skip")
    reasons = rec.get("reasons")
    if not isinstance(reasons, list) or not reasons or any(
            not isinstance(r, dict) or blank(r.get("id")) or blank(r.get("text")) for r in reasons):
        errs.append("unnumbered-reasons: recommend.reasons needs [{id, text}, ...]")
    else:
        for r in reasons:
            if not ANCHOR.search(r.get("text", "")):
                errs.append(f"unanchored-reason: reason {r.get('id')} cites no candidate n or row id")

    for r in m.get("read") if isinstance(m.get("read"), list) else []:
        pats = [p.replace("{own}", own) for p in READ_ALLOWED]
        if not isinstance(r, str) or not any(fnmatch.fnmatch(r, p) for p in pats):
            errs.append(f"borrowed-answer: read {r!r} is outside the read scope")
    return list(dict.fromkeys(errs))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        if errs:
            bad += 1
            print(f"FAIL  {arg}")
            for e in errs:
                print(f"      {e}")
        else:
            print(f"PASS  {arg}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
