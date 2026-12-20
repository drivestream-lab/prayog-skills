#!/usr/bin/env python3
"""Validate a readiness report (references/prompt-architecture.md: Validate).

Usage: prayog lint readiness [--post-promote] docs/readiness/{id}/report.md

--post-promote checks a report after promote dropped the candidates: rows,
red team, recommendation and the promote decision are checked as usual, the
answered questions must be folded into the live PRD, and only the checks that
need the candidate files (prd_lint evidence, item checks) are skipped.

The report ends with `## manifest` declaring the judge's verdicts, red team and
recommendation. This script computes what must not be left to judgment and
checks the declaration against it: it runs prd_lint on every candidate (lint
is evidence), reads questions.md, recomputes handover from the rows, applies
decision ownership from the contract, and derives the next step.

Findings:
  bad-manifest          missing / invalid manifest, key, type or contract vocabulary
  bad-stamp-lane        the stamp does not name run-readiness and its lane
  bad-handoff           handoff does not match recommend.action and the workflow
  missing-candidate     a declared candidate does not exist, or one on disk is unscored
  missing-row           a candidate lacks an R / V / H row
  unquoted-verdict      a row without a quote
  bad-severity          a V / H FAIL without should-fix / critical, or a PASS with one
  lint-overruled        prd_lint fails the candidate but its matching row is PASS,
                        or handover is yes
  handover-mismatch     declared handover differs from the rows
  question-log          questions.md fails questions_lint
  wrong-next-step       recommend.action / n differ from what the facts require
  unred-teamed-prd      one handover-yes candidate, no skip, and no RIVAL red team
  strawman-rival        a RIVAL that does not do the same job, or names no shape
                        or assumption
  weak-rival            a RIVAL that names no cost of the candidate it removes
  red-team-lost         a rival candidate exists but the report has no red_team
  asked-to-mismatch     an assumption question's asked-to is not the assumption's
                        confirm_by.who (who checks a fact is named once)
  bad-field             supersedes is not 'outline Q<n>'
  (reshape)             an answered question with supersedes: outline Q<n> (it changes what
                        the outline decided) that the outline does not carry yet
                        (questions[].carried_from) — the next step is reshape
  unexplained-regression a row that passed last round on the same candidate fails now and
                        regressions names nothing that changed since (re-judge what changed;
                        text nobody touched keeps its verdict)
  bad-replaces          replaces: ASM-nn on an answer that is not scope-change or
                        shape, or naming an assumption that is not refuted (a
                        refuted kill assumption whose replacement is answered this
                        round revises; without one, it reshapes; any other refuted
                        assumption keeps the link to what replaced it)
  bad-carried-from      a decision's carried_from is not 'readiness Q<n>' naming an
                        answered question (a reshape records each readiness answer
                        once, under its outline number)
  rival-refusal-unrecorded  the PM promotes an earlier candidate over a rival that
                        failed, and promote_decision.rival {n, why} does not record
                        the refusal in the PM's words (a refused rival is closed,
                        never rewritten into the earlier shape)
  rival-required        a large item (3+ repos, more than one wave, a kill assumption
                        not observed, or scope brought in after the outline) whose red
                        team was skipped: the PM may not skip the rival
  over-question-cap     a readiness round asks more questions than the loop's
                        max-questions (escalation, promote and red-team-skip not
                        counted): at the cap it asks the escalation question
  na-scored-fail        a row the candidate's shape makes N/A is scored PASS or FAIL
                        (no durable entity: R17; user_facing false: R16)
  rival-over-budget     a large item's RIVAL names no budget smaller than the
                        candidate's (red_team.budget {repos, waves}; one repo and
                        one wave is the floor)
  unnumbered-reasons    recommend has no reasons, or a reason without id and text
  unanchored-reason     a reason that cites no candidate n or row id
  unjudged-adjacent / unjudged-exposure / unjudged-data / unjudged-input / unjudged-state
                        a candidate manifest item with no per-item check
  honesty-overruled     an item check says holds: false but H1 is not a critical FAIL
  thin-check            an item check or H1 quote without a defined prose id
  unasked-open-question a blocking open question the PM owns that no question in
                        questions.md asks (rows passed on its default instead)
  stranded-question     a blocking open question another role owns, required by the prd
                        gate, that no question asks (the PM brings it, brought-by, or it
                        is required by that role's lane)
  unasked-owner-decision
                        a candidate decision its owner must make (ask: always)
                        that the owner has not made and no pending_decisions
                        entry puts to the owner
  lost-history / unescalated-exhaustion / second-extension / uncovered-risk
                        the round ledger is incomplete, or the loop reached its cap
                        (workflow loop.max-rounds) without the PM's escalation, was
                        extended twice, or accepts failing rows without their risk
  promote-unasked       recommend promote without an answered promote question
                        (promote_decision) — the PM decides, readiness asks
  override-unanswered   the PM chose another candidate than recommended and
                        promote_decision.answers misses a reason id
  borrowed-answer       a declared read outside the read scope
  decision-packet       the decision packet (decisions.md) fails questions_lint
  unasked-kill-assumption
                        an open kill assumption (kills_shape) no question asks:
                        it is asked in the round, never left for promote (one
                        a spike confirms has its check planned)
  unasked-unknown       a round that stopped below its question cap while an open
                        assumption was never asked
  re-asked              a question for candidate n asks an assumption an answer for
                        an earlier candidate already settled, and candidate n does
                        not reopen it (reopens: what its shape changes) — a rival
                        carries what holds for the same job; only the new is asked
  fold-missing          an answered question (not a root) that is neither in the
                        candidate nor in the report's folds
  bad-fold              a fold with no answered question, a root answer (it loops),
                        another option than the answer, no change, a target the
                        candidate does not define (nor declares new), a new id that
                        exists, or an open question it closes that is not open
  owner-decisions-unpacked
                        an owner decision answered for the owner (acting or policy)
                        that is not in the decision packet when readiness hands the
                        item to its owner (owner-decides, or an open escalation); an
                        answer the owner brings from an outside party (brought-by,
                        or an assumption closed open) that is not in it, whatever
                        the outcome

The next step also reads the packet: an owner answer that changed a provisional
one is folded first (revise; reshape when it is a root, decision_packet.roots);
otherwise promote waits for the owner (owner-decides) while an owner decision
answered for them is not in the packet or not yet answered there.
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import questions as questions_lint

SKILL = "run-readiness"
R_ROWS = pm.check_rows("R")
V_ROWS = pm.check_rows("V")
H_ROWS = pm.check_rows("H")
MATERIAL = set(R_ROWS) - {"R13", "R7"}          # R7 is material when declared so
SECTIONS = ["impact", "grounding", "questions", "eval", "manifest"]
LINT_ROW = {                                     # prd_lint finding → the row it is evidence for
    "manifest-drift": "V5", "dangling-id": "V5", "unqualified-external-id": "V5",
    "decision-without-question": "V5", "outline-answer-lost": "V5", "borrowed-answer": "V5",
    "bad-stamp-lane": "V5", "bad-handoff": "V5", "unasked-owner-decision": "R9", "unasked-open-question": "R9", "unasked-kill-assumption": "R8", "unasked-unknown": "R8", "re-asked": "R8",
    "uncovered-cap": "R2", "negative-path-gap": "R4", "exposure-undecided": "R5",
    "bad-destination": "R15", "success-is-output": "R15", "data-flow-undecided": "R7b",
    "input-undecided": "R7a", "assumption-without-confirm": "R8",
    "assumption-open-at-gate": "R8", "adjacent-undecided": "V2", "missing-supersedes": "V2",
    "cites-superseded-prd": "V2", "missing-challenge": "R1",
    "problem-lost": "R1", "missing-budget": "R1", "missing-guardrail": "R15",
    "outline-assumption-lost": "R8", "undecided-state": "R17", "undecided-stage": "R17",
    "missing-scope": "R18", "scope-lost": "R18", "scope-grew": "R18", "scope-stance-undecided": "R18",
    "answer-unfolded": "V5", "carried-words-changed": "R8", "in-scope-only": "R18",
    "repos-beyond-budget-without-bring-in": "R18", "undecided-scope": "R18", "bad-pending": "V5",
}
NOT_A_ROUND_QUESTION = ("promote", "red-team-skip")  # and every escalation kind: the way out, not the work
READ_SCOPE = ["docs/outline/{own}.md", "docs/prd/{own}/*.md", "docs/prd/*.md", "docs/prd/*/*.md",
              "docs/readiness/{own}/*", ".prayog/service-catalog*.yaml",
              ".prayog/programme.json"]
ITEM_CHECKS = (  # (candidate manifest list, report check list, match keys, finding)
    ("adjacent", "adjacent_checks", ("prd", "line"), "unjudged-adjacent"),
    ("exposures", "exposure_checks", ("what",), "unjudged-exposure"),
    ("data_flows", "data_checks", ("data", "to"), "unjudged-data"),
    ("untrusted_input", "input_checks", ("input",), "unjudged-input"),
    ("ids.states", "state_checks", ("id",), "unjudged-state"),
)


def listed(m: dict, key: str) -> list:
    """The candidate manifest list at a dotted key ("ids.states")."""
    for part in key.split("."):
        m = m.get(part) if isinstance(m, dict) else None
    return m if isinstance(m, list) else []


def check_folds(folds, unfolded: list[str], answered: dict, roots: set, cm: dict) -> list[str]:
    """The judge's fold list: each plain answer not yet in the candidate, as the exact change promote applies."""
    if folds is None:
        folds = []
    if not isinstance(folds, list):
        return ["bad-fold: folds must be a list of {q, option, change, targets, closes, new}"]
    errs: list[str] = []
    have = {x.get("id") if isinstance(x, dict) else x for k in pm.ID_KINDS.values()
            for x in ((cm.get("ids") or {}).get(k) or []) + (cm.get(k) if isinstance(cm.get(k), list) else [])}
    opqs = {o.get("id") for o in (cm.get("ids") or {}).get("open_questions") or [] if isinstance(o, dict)} | \
        {a.get("id") for a in cm.get("assumptions") or [] if isinstance(a, dict) and a.get("status") == "open"}
    seen: set = set()
    for f in folds:
        q = f.get("q") if isinstance(f, dict) else None
        if q not in answered:
            errs.append(f"bad-fold: {f!r} names no answered question in questions.md")
            continue
        if q in seen:
            errs.append(f"bad-fold: {q} has two folds; one answer, one fold")
        seen.add(q)
        kind = answered[q].get("kind")
        if kind in roots:
            errs.append(f"bad-fold: {q} is a {kind} answer — it reshapes the candidate, so it loops (revise), "
                        f"never a fold")
            continue
        letter = pm.chosen_option(answered[q].get("answer", ""))
        if letter and f.get("option") != letter:
            errs.append(f"bad-fold: {q} fold cites option {f.get('option')!r}, but the answer chose {letter}")
        if pm.blank(f.get("change")):
            errs.append(f"bad-fold: {q} fold has no change (the exact words promote writes)")
        new = [x for x in f.get("new") or [] if isinstance(x, str)]
        targets = [x for x in f.get("targets") or [] if isinstance(x, str)]
        if not targets:
            errs.append(f"bad-fold: {q} fold names no target id (the REQ, MSG, STA … it changes)")
        for t in targets:
            if t not in have and t not in new:
                errs.append(f"bad-fold: {q} fold targets {t}, which the candidate does not define and the fold "
                            f"does not declare as new")
        for x in new:
            if x in have:
                errs.append(f"bad-fold: {q} fold declares {x} new, but the candidate already defines it")
        for o in f.get("closes") or []:
            if o not in opqs:
                errs.append(f"bad-fold: {q} fold closes {o}, which is not an open question or open assumption of "
                            f"the candidate")
    return errs


def lint(path: Path, post_promote: bool = False, gate: str | None = None) -> list[str]:
    post_promote = post_promote or gate is not None  # checked in a gate's walk: the candidates were dropped at promote
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    cand_dir = path.resolve().parent.parent.parent / "prd" / own
    live = cand_dir.parent / f"{own}.md"
    if post_promote and not live.is_file():
        return errs + [f"missing-candidate: post-promote but the live PRD docs/prd/{own}.md does not exist"]
    cands = m.get("candidates")
    if not isinstance(cands, list) or not cands:
        return errs + ["bad-manifest: candidates must be a non-empty list"]

    qpath = path.parent / "questions.md"
    qtext = qpath.read_text(encoding="utf-8") if qpath.is_file() else ""
    if qpath.is_file():
        errs += [f"question-log: {e}" for e in questions_lint.lint(qpath)]
    qblocks = pm.question_blocks(qtext)
    qids = {q["id"] for q in qblocks}
    blocking_open = [q["id"] for q in qblocks
                     if q["fields"].get("blocks", "").lower() == "true" and not q["fields"].get("answer")]
    pending = {(x.get("n"), x.get("decision")): x.get("q")
               for x in m.get("pending_decisions") or [] if isinstance(x, dict)}

    on_disk = sorted(int(p.stem) for p in cand_dir.glob("*.md") if p.stem.isdigit()) if cand_dir.is_dir() else []
    scored, handover_yes = [], []
    unasked_opq: list[tuple] = []                   # (candidate, OPQ id, kind) the PM owns, blocking, never asked
    unasked_kill: list[tuple] = []                  # (candidate, ASM id) a kill assumption still open, never asked
    unasked_asm: dict = {}                          # ASM id -> candidate: any open assumption never asked
    failing: dict[int, list[str]] = {}               # material / critical FAIL rows per candidate
    for c in cands:
        n = c.get("n") if isinstance(c, dict) else None
        if not isinstance(n, int):
            errs.append("bad-manifest: each candidate needs an int n")
            continue
        scored.append(n)
        cfile = cand_dir / f"{n}.md"
        if not post_promote and not cfile.is_file():
            errs.append(f"missing-candidate: docs/prd/{own}/{n}.md does not exist")
            continue
        rows = c.get("rows") if isinstance(c.get("rows"), dict) else {}
        material_fail = critical = 0
        for rid in R_ROWS + V_ROWS + H_ROWS:
            row = rows.get(rid)
            if not isinstance(row, dict) or row.get("verdict") not in pm.vocab("row_verdict"):
                errs.append(f"missing-row: candidate {n} {rid} has no PASS / FAIL / N/A verdict")
                continue
            if pm.blank(row.get("quote")):
                errs.append(f"unquoted-verdict: candidate {n} {rid} has no quote")
            v = row["verdict"]
            if rid in V_ROWS + H_ROWS:
                sev = row.get("severity")
                if sev not in pm.vocab("severity") or (v == "FAIL") == (sev == "none"):
                    errs.append(f"bad-severity: candidate {n} {rid} {v} with severity {sev!r}")
                critical += v == "FAIL" and sev == "critical"
                if v == "FAIL" and sev == "critical":
                    failing.setdefault(n, []).append(rid)
            elif v == "FAIL" and (rid in MATERIAL or (rid == "R7" and row.get("material") is True)):
                material_fail += 1
                failing.setdefault(n, []).append(rid)

        if post_promote:                            # candidate dropped: rows are the evidence left
            from_rows = "yes" if not (material_fail or critical) else "no"
            if c.get("handover") == "yes" and from_rows == "no":
                errs.append(f"handover-mismatch: candidate {n} declares yes, rows give no "
                            f"({material_fail} material FAIL, {critical} critical)")
            if c.get("handover") == "yes":
                handover_yes.append(n)
            continue
        cm, _ = pm.manifest(cfile.read_text(encoding="utf-8"))
        cm = cm or {}
        pids = {x.get("id") if isinstance(x, dict) else x  # every product id the candidate defines (registry)
                for k in pm.ID_KINDS.values()
                for x in ((cm.get("ids") or {}).get(k) or []) + (cm.get(k) if isinstance(cm.get(k), list) else [])}
        any_false = False
        for items, checks, keys, code in ITEM_CHECKS:
            have = [x for x in c.get(checks) or [] if isinstance(x, dict)]
            for item in listed(cm, items) or []:
                if not isinstance(item, dict):
                    continue
                hit = next((x for x in have if all(x.get(k) == item.get(k) for k in keys)), None)
                label = " / ".join(str(item.get(k))[:40] for k in keys)
                if hit is None:
                    errs.append(f"{code}: candidate {n} {label!r} has no {checks} entry")
                    continue
                if not isinstance(hit.get("holds"), bool) or pm.blank(hit.get("quote")):
                    errs.append(f"thin-check: candidate {n} {checks} {label!r} needs holds true/false and a quote")
                if hit.get("prose_id") not in pids:
                    errs.append(f"thin-check: candidate {n} {checks} {label!r} prose_id {hit.get('prose_id')!r} is not defined")
                any_false |= hit.get("holds") is False
        for rid, why in pm.shape_na(cm).items():
            got = (rows.get(rid) or {}).get("verdict") if isinstance(rows.get(rid), dict) else None
            if got not in (None, "N/A"):
                errs.append(f"na-scored-fail: candidate {n} {rid} is {got}; {why}, so the row is N/A — "
                            f"score what the shape has, never what it does not")
        h1 = rows.get("H1") if isinstance(rows.get("H1"), dict) else {}
        if any_false and not (h1.get("verdict") == "FAIL" and h1.get("severity") == "critical"):
            errs.append(f"honesty-overruled: candidate {n} has an item check with holds false but H1 is {h1.get('verdict')}")
        if h1 and not any(mm.group(0) in pids for mm in pm.ID.finditer(h1.get("quote") or "")):
            errs.append(f"thin-check: candidate {n} H1 quote cites no prose id of the candidate")

        for o in (cm.get("ids") or {}).get("open_questions") or []:  # the PM's blocking calls are asked, not defaulted
            if not (isinstance(o, dict) and o.get("blocking") is True):
                continue
            owner = (pm.decision_kind(str(o.get("kind") or "")) or {}).get("owner") or o.get("owner")
            asked = re.search(rf"\b{re.escape(str(o.get('id')))}\b", qtext)
            if owner in ("product-manager", "PM") and not asked:
                unasked_opq.append((n, o.get("id"), o.get("kind")))
            elif owner not in ("product-manager", "PM") and not asked \
                    and str(o.get("required_by") or "") in ("", "promote", "prd-gate", "prd"):
                # another role's question holding the PM's gate: nobody in this lane may ask it (walk 216, L10)
                errs.append(f"stranded-question: candidate {n} {o.get('id')} is {owner}'s and blocks the prd gate "
                            f"(required_by {o.get('required_by')!r}), but this lane never asks it — the PM brings "
                            f"its answer (ask it with brought-by: {owner}), or it is required_by the lane {owner} "
                            f"works in")

        raised = {f"readiness {q['id']}" for q in qblocks if q["fields"].get("answer")}  # an answer's own ASM waits
        for a in cm.get("assumptions") or []:     # every open assumption is asked in the rounds (clarity)
            if isinstance(a, dict) and a.get("status") == "open" \
                    and (a.get("confirm_by") or {}).get("stage") != "spike" \
                    and str(a.get("raised_by") or "") not in raised \
                    and not re.search(rf"\b{re.escape(str(a.get('id')))}\b", qtext):
                unasked_asm.setdefault(a.get("id"), n)
        for a in cm.get("assumptions") or []:     # a bet the shape rests on is settled first, never at promote
            if isinstance(a, dict) and a.get("kills_shape") is True and a.get("status") == "open" \
                    and (a.get("confirm_by") or {}).get("stage") != "spike" \
                    and not re.search(rf"\b{re.escape(str(a.get('id')))}\b", qtext):
                unasked_kill.append((n, a.get("id")))

        reopened = {r.get("ref") for r in cm.get("reopens") or [] if isinstance(r, dict)}
        for q in qblocks:                         # a rival carries settled answers: never asked twice
            f = q["fields"]
            if f.get("kind") != "assumption" or n not in pm.applies_to(q, n) or len(pm.applies_to(q, n)) > 1:
                continue
            body = " ".join(str(v) for v in f.values())
            settled = {}                          # ASM id -> the earlier question that settled it
            for e in qblocks[:qblocks.index(q)]:  # answered before it was asked
                ef = e["fields"]
                if ef.get("kind") != "assumption" or not ef.get("answer") or n in pm.applies_to(e, 1):
                    continue
                ebody = " ".join(str(v) for v in ef.values())
                for aid in re.findall(r"\bASM-\d+\b", body):
                    if aid not in reopened and re.search(rf"\b{aid}\b", ebody):
                        settled.setdefault(aid, e["id"])
            if settled:
                errs.append(f"re-asked: {q['id']} asks " + ", ".join(f"{a} (settled by {w})" for a, w in
                                                                     sorted(settled.items()))
                            + f" again for candidate {n} — the job is the same: carry the answer (the rival's PRD "
                              f"keeps its status), or the rival reopens it with what its shape changes")

        pending_here = False                        # owner decisions not yet made by the owner
        for d in cm.get("decisions") or []:
            kind = pm.decision_kind(d.get("kind", "")) if isinstance(d, dict) else None
            if not kind or kind["ask"] != "always" or pm.owner_decided(d):
                continue
            pending_here = True
            q = pending.get((n, d.get("id")))
            if not (isinstance(q, str) and q in qids):
                errs.append(f"unasked-owner-decision: candidate {n} {d.get('id')} ({d.get('kind')}) is owned by "
                            f"{kind['owner']} and no pending_decisions entry names its question")

        findings = prd_lint.lint(cfile) + prd_lint.cross_prd(cfile)[0]
        for f in findings:
            rid = LINT_ROW.get(f.split(":", 1)[0])
            if rid and isinstance(rows.get(rid), dict) and rows[rid].get("verdict") == "PASS":
                errs.append(f"lint-overruled: candidate {n} {rid} is PASS but prd_lint says {f}")
        computed = "yes" if not (material_fail or critical or findings or pending_here) else "no"
        declared = c.get("handover")
        if declared not in ("yes", "no"):
            errs.append(f"bad-manifest: candidate {n} handover must be yes or no")
        elif declared != computed:
            if findings and declared == "yes":
                errs.append(f"lint-overruled: candidate {n} handover yes but prd_lint fails it ({findings[0]})")
            else:
                errs.append(f"handover-mismatch: candidate {n} declares {declared}, rows give {computed} "
                            f"({material_fail} material FAIL, {critical} critical, {len(findings)} lint finding(s), "
                            f"owner decisions pending: {pending_here})")
        if computed == "yes":
            handover_yes.append(n)
    errs += [f"missing-candidate: docs/prd/{own}/{n}.md is not scored" for n in on_disk if n not in scored]

    pdec_m = m.get("promote_decision") if isinstance(m.get("promote_decision"), dict) else {}
    if post_promote:                                # the live PRD is the promoted candidate
        latest, lfile = pdec_m.get("chosen_n", max(scored, default=1)), live
    else:
        latest = max(on_disk) if on_disk else max(scored, default=1)
        lfile = cand_dir / f"{latest}.md"
    lm = pm.manifest(lfile.read_text(encoding="utf-8"))[0] if lfile.is_file() else None
    # the folds go into the candidate promote copies: the PM's chosen one (an earlier candidate over its rival),
    # else the latest
    chosen = pdec_m.get("chosen_n")
    fold_n = chosen if (not post_promote and isinstance(chosen, int) and chosen != latest
                        and (cand_dir / f"{chosen}.md").is_file()) else latest
    fm = pm.manifest((cand_dir / f"{fold_n}.md").read_text(encoding="utf-8"))[0] if fold_n != latest else lm
    folded = {d.get("q") for d in (fm or {}).get("decisions", []) if isinstance(d, dict)
              and d.get("source_stage") == "readiness"}
    # a reshape carries readiness answers into the outline: the decision names where it came from
    # (carried_from: "readiness Q2"), so the answer is recorded once, under its outline number
    carried = {d["carried_from"].split()[-1]: d.get("id") for d in (fm or {}).get("decisions", [])
               if isinstance(d, dict) and re.fullmatch(r"readiness Q\d+", str(d.get("carried_from") or ""))}
    folded |= set(carried)
    executed = {d.get("q") for d in (m.get("promote_decision"), m.get("red_team_skip")) if isinstance(d, dict)}
    unfolded = [q["id"] for q in qblocks if q["fields"].get("answer")       # promote / skip answers are
                and fold_n in pm.applies_to(q, latest) and q["id"] not in folded   # executed, not folded
                and q["id"] not in executed]

    answered = {q["id"]: q["fields"] for q in qblocks if q["fields"].get("answer")}
    errs += [f"bad-carried-from: {did} is carried_from readiness {q}, which questions.md has no answer for"
             for q, did in carried.items() if q not in answered]
    errs += [f"bad-carried-from: {d.get('id')} carried_from {d.get('carried_from')!r} — write it as 'readiness Q<n>'"
             for d in (fm or {}).get("decisions", []) if isinstance(d, dict) and d.get("carried_from") is not None
             and not re.fullmatch(r"readiness Q\d+", str(d.get("carried_from")))]
    # an answer closes its question in the round: a root (decision_packet.roots) reshapes the candidate and
    # loops (revise); any other answer is a fold — the exact change, recorded here, applied once at promote
    roots = set(pm.contract()["decision_packet"]["roots"])
    unfolded = [q for q in unfolded if not (pm.decision_kind((answered.get(q) or {}).get("kind", "")) or {})
                .get("escalation")]                       # an escalation is executed (its choice), not folded
    reshaping = [q for q in unfolded if (answered.get(q) or {}).get("kind") in roots]
    if not post_promote:
        errs += check_folds(m.get("folds"), unfolded, answered, roots, fm or {})
    # the owner's decision packet (decision_packet): owner decisions an agent answered wait there for the owner
    packet = path.parent / Path(pm.contract()["artifacts"][pm.node_packet(SKILL)]["path"]).name
    ptext = packet.read_text(encoding="utf-8") if packet.is_file() else ""
    pblocks = [b for b in pm.question_blocks(ptext)   # the owner's review of the promoted paper is the gate's,
               if not pm.REVIEW_FROM.match(str(b["fields"].get("from", "")))]   # never an answer this judge routes
    if packet.is_file():
        errs += [f"decision-packet: {e}" for e in questions_lint.lint(packet)]
    pcycle = pm.packet_cycle(pm.packet_header(ptext))
    owed = [] if post_promote else pm.owner_answers_owed(pm.docs_root(path), own, pm.lane_of(SKILL))
    unpacked = [a["ref"] for a in owed if a["ref"] not in {b["fields"].get("from") for b in pblocks}]
    # an answer the owner brings from an outside party waits in the packet from the round it was given (walk 216, L2)
    brought_unpacked = [a["ref"] for a in owed if a.get("waits") and a["ref"] in unpacked]
    waiting = [b["id"] for b in pm.packet_current(pblocks, pcycle)
               if pm.blank(b["fields"].get("answer")) and pm.blank(b["fields"].get("send-back"))]
    changed = [b for b in pblocks if pm.packet_changed(b)]
    owner_folded = {d.get("q") for d in (lm or {}).get("decisions", []) if isinstance(d, dict)
                    and d.get("source_stage") == "owner"}
    to_fold = [b for b in changed if b["fields"].get("kind") not in NOT_A_ROUND_QUESTION and b["id"] not in owner_folded]
    rts = m.get("red_team_skip") if isinstance(m.get("red_team_skip"), dict) else None
    unskipped = rts and any(b["fields"].get("from") == f"question-log {rts.get('q')}" for b in changed)
    skip = bool(rts) and rts.get("q") in answered and not pm.blank(rts.get("why")) and not unskipped
    rt = m.get("red_team")
    if rt is not None:
        if not isinstance(rt, dict) or rt.get("verdict") not in pm.vocab("red_team_verdict"):
            errs.append(f"bad-manifest: red_team.verdict must be one of {pm.vocab('red_team_verdict')}")
            rt = None
        elif rt["verdict"] == "RIVAL":
            if rt.get("same_job") is not True or pm.blank(rt.get("rival_shape")) or pm.blank(rt.get("assumption")):
                errs.append("strawman-rival: a RIVAL needs same_job true, a rival_shape and an assumption")
            if pm.blank(rt.get("removes_cost")):
                errs.append("weak-rival: a RIVAL names which cost of the candidate it removes (removes_cost)")
        elif not skip:
            errs.append("bad-manifest: SKIP needs red_team_skip {q, why} with q an answered question in questions.md")
    lsc = (lm or {}).get("scope") if isinstance((lm or {}).get("scope"), dict) else {}
    lbud = (lm or {}).get("budget") if isinstance((lm or {}).get("budget"), dict) else {}
    large = [why for why, yes in (
        (f"{len(lsc.get('repos') or [])} repos", len(lsc.get("repos") or []) >= 3),
        (f"{lbud.get('waves')} waves", isinstance(lbud.get("waves"), int) and lbud["waves"] > 1),
        ("a kill assumption not observed", any(isinstance(a, dict) and a.get("kills_shape") is True
                                               and a.get("evidence") != "observed"
                                               for a in (lm or {}).get("assumptions") or [])),
        ("scope brought in after the outline", any(isinstance(i, dict) and i.get("decision")
                                                   for i in lsc.get("in") or [])
         or any(isinstance(d, dict) and d.get("choice") == "bring-in" for d in lsc.get("discovered") or [])),
    ) if yes]
    if large and skip:
        errs.append(f"rival-required: candidate {latest} is large ({', '.join(large)}); the red team is not "
                    f"skippable — draft a rival within a smaller budget")
    if large and rt and rt.get("verdict") == "RIVAL":
        rb = rt.get("budget") if isinstance(rt.get("budget"), dict) else {}
        cr, cw = len(lsc.get("repos") or []), lbud.get("waves")
        if not (isinstance(rb.get("repos"), int) and isinstance(rb.get("waves"), int) and isinstance(cw, int)
                and rb["repos"] <= cr and rb["waves"] <= cw
                and (rb["repos"] < cr or rb["waves"] < cw or (cr, cw) == (1, 1))):  # 1 repo / 1 wave is the floor
            errs.append(f"rival-over-budget: candidate {latest} is large ({', '.join(large)}); the rival names a "
                        f"smaller budget (red_team.budget {{repos, waves}} below {cr} repos / {cw} waves)")
    if len(scored if post_promote else on_disk) >= 2 and rt is None:
        errs.append("red-team-lost: a rival candidate exists but red_team is null; keep the red team once run")

    rival_judged = isinstance(rt, dict) and rt.get("verdict") == "RIVAL" and len(scored) >= 2 and not post_promote
    earlier_yes = [n for n in handover_yes if n < latest]
    lf = cand_dir / f"{latest}.md"
    refuted = {a.get("id") for a in (pm.artifact_doc(lf).get("assumptions") or [] if lf.is_file() else [])
               if isinstance(a, dict) and a.get("status") == "refuted" and a.get("kills_shape") is True}
    kills = {a.get("id") for a in (lm or {}).get("assumptions") or [] if isinstance(a, dict) and a.get("kills_shape") is True}
    # any refuted assumption a root answer may replace (the link is kept); only a kill one reshapes
    any_refuted = {a.get("id") for a in (pm.artifact_doc(lf).get("assumptions") or [] if lf.is_file() else [])
                   if isinstance(a, dict) and a.get("status") == "refuted"}
    for q in qblocks:                       # an answer that refutes a kill assumption reshapes now
        f = q["fields"]
        if f.get("kind") == "assumption" and f.get("answer"):
            body = " ".join(str(v) for v in f.values())
            ic = pm.item_closes(q)
            if ic:  # a grouped question: each assumption's own close
                refuted |= {k for k in kills if ic.get(k) == "refuted"}
                any_refuted |= {k for k, v in ic.items() if v == "refuted"}
            elif pm.chosen_close(q) == "refuted":
                refuted |= {k for k in kills if re.search(rf"\b{re.escape(str(k))}\b", body)}
                any_refuted |= set(re.findall(r"\bASM-\d+\b", body))
    # who checks a fact is the assumption's confirm_by.who; the question's asked-to is the log's copy, never another
    asm_who = {a.get("id"): str((a.get("confirm_by") or {}).get("who") or "")
               for a in (lm or {}).get("assumptions") or [] if isinstance(a, dict)}
    norm = lambda w: re.sub(r"[\s_-]+", " ", w.strip().lower())   # noqa: E731
    for q in qblocks:
        f = q["fields"]
        cited = sorted(set(re.findall(r"\bASM-\d+\b", f.get("question") or "")))
        if f.get("kind") == "assumption" and not pm.blank(f.get("asked-to")) and len(cited) == 1 \
                and asm_who.get(cited[0]) and norm(f["asked-to"]) != norm(asm_who[cited[0]]):
            errs.append(f"asked-to-mismatch: {q['id']} is asked to {f['asked-to']!r} but {cited[0]}'s confirm_by.who "
                        f"is {asm_who[cited[0]]!r} — who checks a fact is named once, on the assumption")
    # a root answer (scope-change or shape, never budget) that replaces a refuted kill assumption within the same
    # job decides the new shape in the round: the candidate is revised, not sent back to the outline
    replaced = set()
    for q in qblocks:
        f, r = q["fields"], str(q["fields"].get("replaces") or "").strip()
        if not r:
            continue
        if f.get("kind") not in roots - {"budget"}:
            errs.append(f"bad-replaces: {q['id']} is a {f.get('kind')!r} answer; only a scope-change or shape answer "
                        f"replaces a refuted assumption (a budget change goes back to the outline)")
        elif r not in refuted | any_refuted:
            errs.append(f"bad-replaces: {q['id']} replaces {r}, which is not a refuted assumption")
        elif f.get("answer") and latest in pm.applies_to(q, latest):
            replaced.add(r)
    refuted -= replaced
    # an answer that changes what the outline decided goes back to the outline (walk 216, L4): reshape until the
    # outline carries it (a questions[] entry with carried_from: readiness Q<n>), so rule 8 reads the amended outline
    outline = pm.docs_root(path) / "docs" / "outline" / f"{own}.md"
    om = pm.manifest(outline.read_text(encoding="utf-8"))[0] if outline.is_file() else None
    in_outline = {str(q.get("carried_from")) for q in (om or {}).get("questions") or [] if isinstance(q, dict)}
    supersede = []
    for q in qblocks:
        sup = str(q["fields"].get("supersedes") or "").strip()
        if not sup or pm.blank(q["fields"].get("answer")):
            continue
        if not re.fullmatch(r"outline Q\d+", sup):
            errs.append(f"bad-field: {q['id']} supersedes {sup!r} — write it as 'outline Q<n>', the outline "
                        f"question whose decision this answer changes")
        elif f"readiness {q['id']}" not in in_outline:
            supersede.append(f"{q['id']} ({sup})")
    if refuted or supersede:  # the shape rests on what the evidence or the PM changed: reshape it
        need = ("reshape", None)
    elif blocking_open:
        need = ("answer-questions", latest)
    elif reshaping:
        need = ("revise", latest)
    elif latest not in handover_yes and rival_judged and earlier_yes:
        # the red team ran and its rival failed while an earlier candidate passed: the owner chooses — promote
        # the earlier one (the rival is closed, refused) or revise the rival; never a rewrite into the earlier shape
        revise_chosen = pdec_m.get("chosen_n") not in earlier_yes and any(
            q["fields"].get("kind") == "promote" and q["fields"].get("answer") for q in qblocks)
        need = ("revise", latest) if revise_chosen else ("promote", None)
    elif latest not in handover_yes:
        need = ("revise", latest)
    elif len(scored) >= 2 or (rt and rt.get("verdict") == "SKIP") or latest >= 4:
        need = ("promote", None)                    # any handover-yes n
    else:
        need = ("draft-rival", latest + 1)
    if need[0] in ("revise", "draft-rival", "promote") and to_fold:  # the owner changed an answer: fold it first
        roots = set(pm.contract()["decision_packet"]["roots"])
        need = ("reshape", None) if any(b["fields"].get("kind") in roots for b in to_fold) else ("revise", latest)
    elif need[0] == "promote" and (unpacked or waiting):
        need = ("owner-decides", None)

    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    action, rn = rec.get("action"), rec.get("n")
    # round ledger and the way out of an exhausted loop (references/escalation.md)
    lerrs, rnd, hist = pm.check_ledger(m)
    errs += lerrs
    pdec0 = m.get("promote_decision") if isinstance(m.get("promote_decision"), dict) else {}
    target = pdec0.get("chosen_n", rn)
    # rounds count per candidate (N1): the rounds this candidate has been judged, against its own cap — the
    # rival the red team requires is never squeezed out by candidate 1 passing late
    judged = lambda h: h.get("candidate", 1) if isinstance(h.get("candidate", 1), int) else 1   # noqa: E731
    on_latest = 1 + sum(1 for h in hist if judged(h) == latest)
    cap = pm.loop_cap(SKILL) if latest == 1 else (pm.rival_cap(SKILL) or pm.loop_cap(SKILL))
    eerrs, choice = pm.check_escalation(m, rnd=on_latest, hist=hist, cap=cap,
                                        looping=need[0] == "revise", answered=answered,   # a rival starts its own count
                                        open_critical=failing.get(target, []) if isinstance(target, int) else [],
                                        node=SKILL)
    errs += eerrs
    # a round re-judges what changed: a row that passed last round on this candidate and fails now names what
    # changed since (an id the revise touched, or an answer) — text nobody touched keeps its verdict (walk 216, L3)
    prev = hist[-1] if hist and judged(hist[-1]) == latest else None
    if prev is not None:
        newly = sorted(set(failing.get(latest, [])) - {str(f) for f in prev.get("failed") or []})
        why = {r.get("row"): r for r in m.get("regressions") or [] if isinstance(r, dict)}
        for rid in newly:
            changed = (why.get(rid) or {}).get("changed")
            if not isinstance(changed, list) or not changed:
                errs.append(f"unexplained-regression: {rid} passed in round {prev.get('round')} on candidate "
                            f"{latest} and fails now — name what changed since (regressions: [{{row: {rid}, "
                            f"changed: [the ids the revise touched, or the Q<n> answered]}}]); a row whose text "
                            f"nobody touched keeps its verdict")
    per_round: dict[int, int] = {}
    for q in qblocks:
        kind = q["fields"].get("kind", "")
        if kind in NOT_A_ROUND_QUESTION or (pm.decision_kind(kind) or {}).get("escalation"):
            continue
        r = q["fields"].get("round", "")
        if r.isdigit():
            per_round[int(r)] = per_round.get(int(r), 0) + 1
    qcap = pm.question_cap(SKILL)
    rnd = m.get("round") if isinstance(m.get("round"), int) else None
    if unasked_opq and not (qcap and rnd and per_round.get(rnd, 0) >= qcap):  # at the cap the escalation asks
        for n_, oid, kind in unasked_opq:
            errs.append(f"unasked-open-question: candidate {n_} {oid}" + (f" ({kind})" if kind else "") + " blocks and is the PM's call, but no "
                        f"question in questions.md asks it — ask it this round with its default recommended; a "
                        f"row never passes on a blocking open question's default")
    if unasked_kill and not (qcap and rnd and per_round.get(rnd, 0) >= qcap):
        for n_, aid in unasked_kill:
            errs.append(f"unasked-kill-assumption: candidate {n_} {aid} kills the shape and is open, but no question "
                        f"in questions.md asks it — ask it this round (kind: assumption; a checkable fact asked of "
                        f"whoever checks it): refuted now is a reshape now, not after every round")
    rest = [a for a in unasked_asm if a not in {k for _, k in unasked_kill}]
    if rest and rnd and not (qcap and per_round.get(rnd, 0) >= qcap):
        errs.append(f"unasked-unknown: round {rnd} asked {per_round.get(rnd, 0)} of {qcap} questions while "
                    f"{', '.join(map(str, rest))} {'is' if len(rest) == 1 else 'are'} still open and never asked — a "
                    f"round turns unknowns into knowns up to its cap: ask each (low-stakes ones together in one "
                    f"question), or carry a code fact to grounding")
    for r, asked in sorted(per_round.items()):
        if qcap and asked > qcap:
            errs.append(f"over-question-cap: round {r} asked {asked} questions; a round asks at most {qcap} "
                        f"(loop.max-questions) — at the cap stop asking and ask the escalation question, "
                        f"recommending accept with the scope cut to what is ready")
    if choice:
        need = {"accept": ("promote", None), "extend": need, "upstream": ("reshape", None),
                "stop": ("stop", None)}[choice]
    accepted_n = target if choice == "accept" else None
    if not post_promote and need[0] not in ("revise", "reshape", "answer-questions", "stop"):
        folded_by_judge = {f.get("q") for f in m.get("folds") or [] if isinstance(f, dict)}
        for q in unfolded:                  # the candidate goes on without its author: each answer is a fold
            if q not in reshaping and q not in folded_by_judge:
                errs.append(f"fold-missing: {q} is answered and not in the candidate, and the report has no fold "
                            f"for it — write its exact change in folds; promote applies it (a plain answer never "
                            f"sends the candidate back)")
    if action not in pm.vocab("recommend_action"):
        errs.append(f"bad-manifest: recommend.action {action!r} not in {pm.vocab('recommend_action')}")
    else:
        if action != need[0] or (need[1] is not None and rn != need[1]):
            errs.append(f"wrong-next-step: recommend {action} n={rn}; the facts require {need[0]}"
                        f"{'' if need[1] is None else f' n={need[1]}'} (blocking open {blocking_open or 'none'}, "
                        f"reshaping answers {reshaping or 'none'}, handover yes {handover_yes or 'none'}, "
                        f"candidates {sorted(scored)})")
        errs += pm.check_handoff(m, SKILL, pm.contract()["handoff"]["readiness_outcome"][action])
    if action == "promote" and rn not in handover_yes and rn != accepted_n:
        errs.append(f"wrong-next-step: promote n={rn} is not a handover-yes candidate {handover_yes}")
    escalating = any(q["fields"].get("kind") in pm.escalation_kinds(pm.lane_of(SKILL)) and not q["fields"].get("answer")
                     for q in qblocks)
    if brought_unpacked and not (action == "owner-decides" or escalating):
        errs.append(f"owner-decisions-unpacked: {', '.join(brought_unpacked)} the owner brings from an outside party "
                    f"(brought-by, or an assumption closed open) and not in the decision packet; it waits there from "
                    f"the round it was answered in, whatever the outcome")
    if unpacked and (action == "owner-decides" or escalating):
        errs.append(f"owner-decisions-unpacked: {', '.join(unpacked)} answered for the owner (acting or policy) "
                    f"and not in the decision packet; every one waits there for its owner")
    owner_promote = next((b for b in pblocks if b["fields"].get("kind") == "promote"
                          and b["fields"].get("answered-by") == "owner" and b["fields"].get("answer")), None)
    if action == "promote" and owner_promote and (m.get("promote_decision") or {}).get("owner_q") != owner_promote["id"]:
        errs.append(f"promote-unasked: the owner answered the promote question in the decision packet "
                    f"({owner_promote['id']}); promote_decision.owner_q names it and chosen_n and why are theirs")
    if action == "promote":
        pdec = m.get("promote_decision")
        if not isinstance(pdec, dict) or pdec.get("q") not in answered:
            errs.append("promote-unasked: recommend promote without promote_decision {q, chosen_n, why, answers} "
                        "naming an answered promote question in questions.md")
        else:
            if pdec.get("chosen_n") not in handover_yes and pdec.get("chosen_n") != accepted_n:
                errs.append(f"wrong-next-step: the PM chose n={pdec.get('chosen_n')}, not a handover-yes candidate {handover_yes}")
            if pm.blank(pdec.get("why")):
                errs.append("promote-unasked: promote_decision.why is empty (the PM's words)")
            rv = pdec.get("rival")
            if rival_judged and latest not in handover_yes and pdec.get("chosen_n") in earlier_yes and not (
                    isinstance(rv, dict) and rv.get("n") == latest and not pm.blank(rv.get("why"))):
                errs.append(f"rival-refusal-unrecorded: the PM promotes candidate {pdec.get('chosen_n')} over the "
                            f"red team's rival (candidate {latest}); promote_decision.rival {{n: {latest}, why}} "
                            f"records why the rival was refused, in the PM's words")
            if pdec.get("chosen_n") != rn:
                reason_ids = {r.get("id") for r in rec.get("reasons") or [] if isinstance(r, dict)}
                have = {a.get("reason_id") for a in pdec.get("answers") or []
                        if isinstance(a, dict) and not pm.blank(a.get("response"))}
                if reason_ids - have:
                    errs.append(f"override-unanswered: the PM chose n={pdec.get('chosen_n')} over n={rn} without "
                                f"answering reasons {sorted(reason_ids - have)}")
    if need[0] == "draft-rival" and not (rt and rt.get("verdict") == "RIVAL"):
        errs.append("unred-teamed-prd: one handover-yes candidate and no RIVAL red team or skip")
    reasons = rec.get("reasons")
    if not isinstance(reasons, list) or not reasons or any(
            not isinstance(r, dict) or pm.blank(r.get("id")) or pm.blank(r.get("text")) for r in reasons):
        errs.append("unnumbered-reasons: recommend.reasons needs [{id, text, rows | candidate}, ...]")
    else:
        valid = set(R_ROWS + V_ROWS + H_ROWS)
        errs += [f"unanchored-reason: reason {r.get('id')} names no rows (rows: [R1, …]) or candidate (candidate: n)"
                 for r in reasons if not (isinstance(r.get("candidate"), int) or
                                          (r.get("rows") and set(map(str, r["rows"])) <= valid))]
    errs += pm.read_scope(m.get("read"), READ_SCOPE, own, SKILL)
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    if (m.get("recommend") or {}).get("action") != "owner-decides":
        return pm.ending(path, SKILL, path.parent.name)
    iid = path.parent.name  # the owner's turn: the packet, then this judge again
    packet = path.parent / Path(pm.contract()["artifacts"][pm.node_packet(SKILL)]["path"]).name
    blocks = pm.question_blocks(packet.read_text(encoding="utf-8")) if packet.is_file() else []
    owners = sorted({(pm.decision_kind(str(b["fields"].get("kind"))) or {}).get("owner") for b in blocks} - {None})
    return [f"Next: /commit-workspace → /resolve-decisions {iid} — {', '.join(owners) or 'the owner'}, in person, "
            f"this repo ({packet.name}: awaiting-owner); then /run-readiness {iid}"] \
        + pm.handoff_line(SKILL, "needs-input", path)


def record(path: Path, item: str, repo: Path, checks: list[dict]) -> dict:
    """The PM walk record (prayog check prd --record): questions and rounds, candidates scored, red team, the promote
    decision (recommended, chosen, override, the PM's why), and owner decisions made by their owner."""
    docs = path.resolve().parents[2]
    live, cand_dir = docs / "prd" / f"{item}.md", docs / "prd" / item
    outline, qfile = docs / "outline" / f"{item}.md", path.parent / "questions.md"

    def man(p: Path) -> dict:
        return (pm.manifest(p.read_text(encoding="utf-8"))[0] or {}) if p.is_file() else {}
    om, rm = man(outline), man(path)
    blocks = pm.question_blocks(qfile.read_text(encoding="utf-8")) if qfile.is_file() else []
    rounds = {q["fields"].get("round") for q in blocks if q["fields"].get("round")}
    rec = rm.get("recommend") if isinstance(rm.get("recommend"), dict) else {}
    pdec = rm.get("promote_decision") if isinstance(rm.get("promote_decision"), dict) else None
    rt = rm.get("red_team") if isinstance(rm.get("red_team"), dict) else {}
    prd = live if live.is_file() else max(cand_dir.glob("*.md"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0,
                                          default=Path("/nonexistent"))
    owner = [d for d in man(prd).get("decisions") or []
             if isinstance(d, dict) and (pm.decision_kind(d.get("kind", "")) or {}).get("ask") == "always"]
    return {
        # after promote the outline is dropped; the live PRD keeps its question ids (outline_questions)
        "outline_questions": len(om.get("questions") or man(prd).get("outline_questions") or []),
        "readiness_questions": len(blocks),
        "readiness_rounds": len(rounds),
        "candidates_scored": len(rm.get("candidates") or []),
        "red_team": rt.get("verdict"),
        "recommend": {"action": rec.get("action"), "n": rec.get("n")},
        "promote": None if pdec is None else {
            "chosen_n": pdec.get("chosen_n"),
            "override": pdec.get("chosen_n") != rec.get("n"),
            "why": pdec.get("why"),
            "answers": len(pdec.get("answers") or []),
        },
        "owner_decisions": {"total": len(owner), "made_by_owner": sum(pm.owner_decided(d, {
            q["id"]: q["fields"].get("answered-by", "") for q in blocks}) for d in owner)},
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    post = "--post-promote" in argv[1:]
    bad = 0
    for arg in [a for a in argv[1:] if a != "--post-promote"]:
        errs = lint(Path(arg), post)
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    files = [a for a in argv[1:] if a != "--post-promote"]
    if not bad and not post and len(files) == 1:
        print()
        print("\n".join(after_pass(Path(files[0]))))
    return 1 if bad else 0
