#!/usr/bin/env python3
"""Validate a readiness report (references/prompt-architecture.md: Validate).

Usage: prayog lint readiness docs/readiness/{id}/report.md

The manifest's `stage` names the workflow stage the judge ran in
(steps.run-readiness.stages): `candidate-<n>` judges candidate n, the latest
candidate on disk (a candidate 2 that is its manifest alone, no-rival, is
closed: never judged); `promoted` judges the promoted PRD: rows and the
recommendation are checked as usual, the answered questions must be folded
into the live PRD, and the checks that need the candidate files (prd_lint
evidence, item checks) are skipped. In a gate's walk the report judges the
promoted PRD.

The report ends with `## manifest` declaring the judge's verdicts and
recommendation. This script computes what must not be left to judgment and
checks the declaration against it: it runs prd_lint on every candidate (lint
is evidence), reads questions.md, recomputes handover from the rows, applies
decision ownership from the contract, and derives the next step.

Findings:
  bad-manifest          missing / invalid manifest, key, type or contract vocabulary
  bad-stage             stage is not a stage of run-readiness, names another candidate than the
                        latest, is promoted with no live PRD, or is not promoted in a gate's walk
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
  over-question-cap     a readiness round asks more questions than the loop's
                        max-questions (escalation questions not counted): at the cap
                        it asks the escalation question
  na-scored-fail        a row the candidate's shape makes N/A is scored PASS or FAIL
                        (no durable entity: R17; user_facing false: R16)
  unnumbered-reasons    recommend has no reasons, or a reason without id and text
  unanchored-reason     a reason that cites no candidate n or row id
  unjudged-adjacent / unjudged-exposure / unjudged-data / unjudged-input / unjudged-state
                        a candidate manifest item with no per-item check
  honesty-overruled     an item check says holds: false but H1 is not a critical FAIL
  thin-check            an item check or H1 quote without a defined prose id
  (A question asks an id when its meta `targets:` names it; naming it anywhere else in the
  question asks nothing: mentioned is not settled.)
  unasked-open-question a blocking open question the PM owns that no question in
                        questions.md asks (rows passed on its default instead)
  stranded-question     a blocking open question another role owns, required by the prd
                        gate, that no question asks (the PM brings it, brought-by, or it
                        is required by that role's lane)
  unasked-owner-decision
                        a candidate decision its owner must make (ask: always)
                        that the owner has not made and no pending_decisions
                        entry puts to the owner
  bad-consistency-round the manifest's `consistency` mark differs from the facts: true exactly when every
                        failing row of the latest candidate is failed by a lint-fixable consistency
                        finding (CONSISTENCY) and lint finds nothing else; such a round, and every
                        history round marked `consistency: true`, is not spent against the loop's cap
  lost-history / unescalated-exhaustion / second-extension / uncovered-risk
                        the round ledger is incomplete, or the loop reached its cap
                        (workflow loop.max-rounds) without the PM's escalation, was
                        extended twice, or accepts failing rows without their risk
  borrowed-answer       a declared read outside the read scope
  decision-packet       the decision packet (decisions.md) fails questions_lint
  unasked-kill-assumption
                        an open kill assumption (kills_shape) no question asks:
                        it is asked in the round, never left for promote (one
                        a code fact a later lane checks has its check planned)
  unasked-unknown       a round that stopped below its question cap while an open
                        assumption was never asked
  re-asked              a question for candidate n asks an assumption an answer for
                        an earlier candidate already settled, and candidate n does
                        not reopen it (reopens: what its shape changes) — a rival
                        carries what holds for the same job; only the new is asked
  bad-context-gap       a question's `context-gap: <part>` (a fact the intake's context would have
                        answered) is not a context part, names no round, is on a kind that brings
                        no context, or is on a question that rests on the intake's context; or the
                        report's context_gaps ({"<round>": n}) does not count the log's tagged
                        questions up to its round. A gap itself is a warning, never refused
  bad-intake-cite       a question cites `[observed: intake § Context, <line>]` and the intake's
                        ## context holds no such line
  fold-missing          an answered question (not a root) that is neither in the
                        candidate nor in the report's folds
  bad-fold              a fold with no answered question, a root answer (it loops),
                        another option than the answer, no change, a target the
                        candidate does not define (nor declares new), a new id that
                        exists, or an open question it closes that is not open
  promoted-packet-cycle
                        stage promoted with a packet cycle open past the one the owner resolved
                        (the PRD's review cycle): a new owner decision on the promoted PRD is asked
                        of the PM in session and answered in questions.md, never packed
  judged-before-resolved
                        stage promoted while the decision packet is not resolved, an owner
                        decision answered for the owner has no owner's answer, or the owner has
                        not reviewed the promoted PRD (/resolve-decisions runs after promote and
                        before this judgement)
  owner-decisions-unpacked
                        an owner decision answered for the owner (acting or policy)
                        that is not in the decision packet when readiness hands a
                        candidate over (/resolve-decisions puts it to its owner after
                        promote) or the item to its owner (an open escalation); an answer the owner
                        brings from an outside party (brought-by, or an assumption
                        closed open) that is not in it, whatever the outcome

The next step also reads the packet: an owner answer that changed a provisional
one is folded first (revise; reshape when it is a root, decision_packet.roots) —
on the promoted PRD a changed answer that is not a root is minor (handover:
/write-prd fold folds it).
A handover-yes candidate hands over (`handover`); where it goes next is the
workflow's (the stage the judge ran in: steps.run-readiness.stages).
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
    "bad-stamp-lane": "V5", "bad-handoff": "V5", "unasked-owner-decision": "R9", "unasked-open-question": "R9", "unasked-kill-assumption": "R8", "unasked-unknown": "R8", "unchecked-assumption": "R8", "re-asked": "R8",
    "uncovered-cap": "R2", "negative-path-gap": "R4", "exposure-undecided": "R5",
    "bad-destination": "R15", "success-is-output": "R15", "data-flow-undecided": "R7b",
    "input-undecided": "R7a", "assumption-without-confirm": "R8",
    "assumption-open-at-gate": "R8", "adjacent-undecided": "V2", "missing-supersedes": "V2",
    "cites-superseded-prd": "V2", "missing-challenge": "R1",
    "problem-lost": "R1", "missing-budget": "R1", "malformed-weeks": "R1", "missing-guardrail": "R15",
    "missing-objective": "R1", "objective-changed": "R1", "objective-outside-scope": "R1", "repos-in-pm-lane": "R1",
    "outline-assumption-lost": "R8", "undecided-state": "R17", "undecided-stage": "R17",
    "missing-scope": "R18", "scope-lost": "R18", "scope-grew": "R18", "scope-stance-undecided": "R18",
    "answer-unfolded": "V5", "carried-words-changed": "R8", "in-scope-only": "R18",
    "undecided-scope": "R18", "bad-pending": "V5",
}
# what the PRD lint catches that is consistency, not an unknown: the manifest vs its prose (a summary vs its table),
# an id cited that does not exist, carried words that drifted — a round failing only these is not spent
CONSISTENCY = ("manifest-drift", "dangling-id", "unqualified-external-id", "carried-words-changed")
NOT_A_ROUND_QUESTION = ("promote",)  # /evaluate-prd's; and every escalation kind: the way out, not the work
READ_SCOPE = ["brief", "docs/outline/{own}.md", "docs/prd/{own}/*.md", "docs/prd/*.md", "docs/prd/*/*.md",
              "docs/readiness/{own}/*", ".prayog/service-catalog*.yaml",
              ".prayog/programme.json",
              "prayog-skills/skills/write-prd/references/prd-schema.md"]   # the schema checks.md scores against
ITEM_CHECKS = (  # (candidate manifest list, report check list, match keys, finding)
    ("adjacent", "adjacent_checks", ("prd", "line"), "unjudged-adjacent"),
    ("exposures", "exposure_checks", ("what",), "unjudged-exposure"),
    ("data_flows", "data_checks", ("data", "to"), "unjudged-data"),
    ("untrusted_input", "input_checks", ("input",), "unjudged-input"),
    ("ids.states", "state_checks", ("id",), "unjudged-state"),
)


def handed_on(a: dict) -> bool:
    """An open code fact whose check is planned in a later lane (references/assumptions.md): its lane asks it."""
    cb = a.get("confirm_by") or {}
    return a.get("kind") == "code" and cb.get("stage") in pm.vocab("carry_lane") and not pm.blank(cb.get("who"))


def judged(h: dict) -> int:
    """The candidate a history round judged (1 when unnamed)."""
    return h.get("candidate", 1) if isinstance(h.get("candidate", 1), int) else 1


def rounds_on(hist: list[dict], n: int) -> int:
    """This round's number on candidate n against the cap: rounds count per candidate (steps.run-readiness.loop),
    and a round the ledger marks `consistency: true` (only lint-fixable consistency failed) is not spent."""
    return 1 + sum(1 for h in hist if judged(h) == n and h.get("consistency") is not True)


def consistency_only(failed: list[str], findings: list[str]) -> bool:
    """Only lint-fixable consistency failed: every failing row is one a CONSISTENCY finding fails, and every lint
    finding is one of them (references/checks.md rule 11)."""
    codes = {f.split(":", 1)[0] for f in findings}
    return bool(failed) and codes <= set(CONSISTENCY) and set(failed) <= {LINT_ROW[c] for c in codes}


def stage_round(m: dict) -> int:
    """The report's round in its own stage: candidate-n counts the rounds on n; promoted, on the highest
    candidate scored."""
    stage = str(m.get("stage") or "")
    n = int(stage.split("-")[1]) if re.fullmatch(r"candidate-\d+", stage) else max(
        (c.get("n") for c in m.get("candidates") or [] if isinstance(c, dict) and isinstance(c.get("n"), int)),
        default=1)
    return rounds_on([h for h in m.get("history") or [] if isinstance(h, dict)], n)


def round_at(m: dict, r: int) -> tuple[int, int] | None:
    """Overall round r (a question's `round`) as the judge counts it against its cap: (its round within its
    candidate, a consistency round not spent (rounds_on); the extra rounds the owner granted before it, as
    check_escalation counts them). None for a round the report does not record yet."""
    hist = [h for h in m.get("history") or [] if isinstance(h, dict)]
    if r == m.get("round"):
        return stage_round(m) - (m.get("consistency") is True), pm.granted(hist)
    i = next((i for i, h in enumerate(hist) if h.get("round") == r), None)
    if i is None:
        return None
    return rounds_on(hist[:i], judged(hist[i])) - (hist[i].get("consistency") is True), pm.granted(hist[:i])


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


def lint(path: Path, gate: str | None = None) -> list[str]:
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
    stage = m.get("stage")
    stages = list((pm.contract()["nodes"][SKILL].get("stages") or {}))
    if stage not in stages:
        return errs + [f"bad-stage: stage {stage!r} is not one of {stages} (the workflow stage this judgement ran in)"]
    post_promote = stage == "promoted"
    if gate is not None and not post_promote:
        errs.append(f"bad-stage: the {gate} gate's walk reads the judgement of the promoted PRD; this report is "
                    f"at {stage}")
    if post_promote and not live.is_file():
        return errs + [f"bad-stage: stage promoted, but the live PRD docs/prd/{own}.md does not exist — a PRD "
                       f"returned as candidate 1 is judged at candidate-1"]
    if post_promote:
        errs += unresolved_before_judged(path, own)
    cands = m.get("candidates")
    if not isinstance(cands, list) or not cands:
        return errs + ["bad-manifest: candidates must be a non-empty list"]

    qpath = path.parent / "questions.md"
    qtext = qpath.read_text(encoding="utf-8") if qpath.is_file() else ""
    if qpath.is_file():
        errs += [f"question-log: {e}" for e in questions_lint.lint(qpath)]
    qblocks = pm.question_blocks(qtext)
    qids = {q["id"] for q in qblocks}
    asked_ids = pm.targeted(qblocks)               # what the rounds asked: the ids their questions target
    blocking_open = [q["id"] for q in qblocks
                     if q["fields"].get("blocks", "").lower() == "true" and not q["fields"].get("answer")]
    pending = {(x.get("n"), x.get("decision")): x.get("q")
               for x in m.get("pending_decisions") or [] if isinstance(x, dict)}

    on_disk = sorted(int(p.stem) for p in cand_dir.glob("*.md")    # a no-rival candidate 2 is closed: never judged;
                     if p.stem.isdigit() and not prd_lint.no_rival_file(p)   # an earlier pass's is superseded
                     and not prd_lint.superseded(p)) if cand_dir.is_dir() else []
    if not post_promote and stage != f"candidate-{max(on_disk, default=1)}":
        errs.append(f"bad-stage: stage {stage} — the latest candidate is {max(on_disk, default=1)}: the judge runs "
                    f"at candidate-{max(on_disk, default=1)}")
    scored, handover_yes = [], []
    unasked_opq: list[tuple] = []                   # (candidate, OPQ id, kind) the PM owns, blocking, never asked
    unasked_kill: list[tuple] = []                  # (candidate, ASM id) a kill assumption still open, never asked
    unasked_asm: dict = {}                          # ASM id -> candidate: any open assumption never asked
    failing: dict[int, list[str]] = {}               # material / critical FAIL rows per candidate
    failed_any: dict[int, list[str]] = {}            # every FAIL row per candidate, and its lint findings
    linted: dict[int, list[str]] = {}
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
            if v == "FAIL":
                failed_any.setdefault(n, []).append(rid)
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
            asked = o.get("id") in asked_ids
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
                    and not handed_on(a) \
                    and str(a.get("raised_by") or "") not in raised \
                    and a.get("id") not in asked_ids:
                unasked_asm.setdefault(a.get("id"), n)
        for a in cm.get("assumptions") or []:     # a bet the shape rests on is settled first, never at promote
            if isinstance(a, dict) and a.get("kills_shape") is True and a.get("status") == "open" \
                    and not handed_on(a) \
                    and a.get("id") not in asked_ids:
                unasked_kill.append((n, a.get("id")))

        reopened = {r.get("ref") for r in cm.get("reopens") or [] if isinstance(r, dict)}
        for q in qblocks:                         # a rival carries settled answers: never asked twice
            f = q["fields"]
            if f.get("kind") != "assumption" or n not in pm.applies_to(q, n) or len(pm.applies_to(q, n)) > 1:
                continue
            settled = {}                          # ASM id -> the earlier question that settled it
            for e in qblocks[:qblocks.index(q)]:  # answered before it was asked
                ef = e["fields"]
                if ef.get("kind") != "assumption" or not ef.get("answer") or n in pm.applies_to(e, 1):
                    continue
                for aid in pm.targeted([q], "ASM"):
                    if aid not in reopened and aid in pm.targets(ef):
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

        # what this report sends the revise (write-prd's check holds it) is no finding to overrule: the answers it
        # sends back, and the outline questions a reshape added after the candidate
        findings = [f for f in prd_lint.lint(cfile) + prd_lint.cross_prd(cfile)[0]
                    if not f.startswith(("answer-unfolded:", "outline-amended:"))]
        linted[n] = findings
        for f in findings:
            rid = LINT_ROW.get(f.split(":", 1)[0])
            if rid and isinstance(rows.get(rid), dict) and rows[rid].get("verdict") == "PASS":
                errs.append(f"lint-overruled: candidate {n} {rid} is PASS but prd_lint says {f}")
        unchecked = [str(a.get("id")) for a in cm.get("assumptions") or [] if isinstance(a, dict)
                     and a.get("status") == "open" and pm.blank((a.get("confirm_by") or {}).get("who"))]
        computed = "yes" if not (material_fail or critical or findings or pending_here or unchecked) else "no"
        declared = c.get("handover")
        if declared == "yes" and unchecked:
            errs.append(f"unchecked-assumption: candidate {n} hands over while {', '.join(unchecked)} "
                        f"{'is' if len(unchecked) == 1 else 'are'} open and nobody checks "
                        f"{'it' if len(unchecked) == 1 else 'them'} — name who closes each (confirm_by.who) and close "
                        f"it in readiness, or hand a code fact to a named later lane (references/assumptions.md)")
        if declared not in ("yes", "no"):
            errs.append(f"bad-manifest: candidate {n} handover must be yes or no")
        elif declared != computed and not (declared == "yes" and unchecked and not (material_fail or critical
                                                                                    or findings or pending_here)):
            if findings and declared == "yes":
                errs.append(f"lint-overruled: candidate {n} handover yes but prd_lint fails it ({findings[0]})")
            else:
                errs.append(f"handover-mismatch: candidate {n} declares {declared}, rows give {computed} "
                            f"({material_fail} material FAIL, {critical} critical, {len(findings)} lint finding(s), "
                            f"owner decisions pending: {pending_here})")
        if computed == "yes":
            handover_yes.append(n)
    if not post_promote:
        errs += [f"missing-candidate: docs/prd/{own}/{n}.md is not scored" for n in on_disk if n not in scored]

    if post_promote:                                # the live PRD is the promoted candidate
        latest, lfile = max(scored, default=1), live
    else:
        latest = max(on_disk) if on_disk else max(scored, default=1)
        lfile = cand_dir / f"{latest}.md"
    lm = pm.manifest(lfile.read_text(encoding="utf-8"))[0] if lfile.is_file() else None
    fold_n, fm = latest, lm                         # the folds go into the candidate judged
    folded = {d.get("q") for d in (fm or {}).get("decisions", []) if isinstance(d, dict)
              and d.get("source_stage") == "readiness"}
    # a reshape carries readiness answers into the outline: the decision names where it came from
    # (carried_from: "readiness Q2"), so the answer is recorded once, under its outline number
    carried = {d["carried_from"].split()[-1]: d.get("id") for d in (fm or {}).get("decisions", [])
               if isinstance(d, dict) and re.fullmatch(r"readiness Q\d+", str(d.get("carried_from") or ""))}
    folded |= set(carried)
    unfolded = [q["id"] for q in qblocks if q["fields"].get("answer")       # a promote answer is executed,
                and fold_n in pm.applies_to(q, latest) and q["id"] not in folded   # not folded
                and q["fields"].get("kind") not in NOT_A_ROUND_QUESTION]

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
        errs += [f"decision-packet: {e}" for e in questions_lint.lint(packet, review=False)]
    owed = [] if post_promote else pm.owner_answers_owed(pm.docs_root(path), own, pm.lane_of(SKILL))
    unpacked = [a["ref"] for a in owed if a["ref"] not in {b["fields"].get("from") for b in pblocks}]
    # an answer the owner brings from an outside party waits in the packet from the round it was given (walk 216, L2)
    brought_unpacked = [a["ref"] for a in owed if a.get("waits") and a["ref"] in unpacked]
    changed = [b for b in pblocks if pm.packet_changed(b)]
    owner_folded = {d.get("q") for d in (lm or {}).get("decisions", []) if isinstance(d, dict)
                    and d.get("source_stage") == "owner"}
    to_fold = [b for b in changed if b["fields"].get("kind") not in NOT_A_ROUND_QUESTION and b["id"] not in owner_folded]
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
            ic = pm.item_closes(q)
            if ic:  # a grouped question: each assumption's own close
                refuted |= {k for k in kills if ic.get(k) == "refuted"}
                any_refuted |= {k for k, v in ic.items() if v == "refuted"}
            elif pm.chosen_close(q) == "refuted":
                refuted |= kills & pm.targeted([q], "ASM")
                any_refuted |= pm.targeted([q], "ASM")
    # who checks a fact is the assumption's confirm_by.who; the question's asked-to is the log's copy, never another
    asm_who = {a.get("id"): str((a.get("confirm_by") or {}).get("who") or "")
               for a in (lm or {}).get("assumptions") or [] if isinstance(a, dict)}
    norm = lambda w: re.sub(r"[\s_-]+", " ", w.strip().lower())   # noqa: E731
    for q in qblocks:
        f = q["fields"]
        cited = sorted(pm.targeted([q], "ASM"), key=pm.id_key)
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
    supersede, carried_up = [], []    # carried_up: this round's answers the outline has carried since
    this_round = questions_lint.current_round(qblocks)
    for q in qblocks:
        sup = str(q["fields"].get("supersedes") or "").strip()
        if not sup or pm.blank(q["fields"].get("answer")):
            continue
        if not re.fullmatch(r"outline Q\d+", sup):
            errs.append(f"bad-field: {q['id']} supersedes {sup!r} — write it as 'outline Q<n>', the outline "
                        f"question whose decision this answer changes")
        elif f"readiness {q['id']}" not in in_outline:
            supersede.append(f"{q['id']} ({sup})")
        elif q["id"] in this_round:
            carried_up.append(q["id"])
    reshaped = (m.get("recommend") or {}).get("action") == "reshape" and bool(carried_up)
    if refuted or supersede:  # the shape rests on what the evidence or the PM changed: reshape it
        need = ("reshape", None)
    elif reshaped:  # this report reshaped and the outline now carries it: the reshape stands (the revise is next)
        need = ("reshape", None)
    elif blocking_open:
        need = ("answer-questions", latest)
    elif reshaping:
        need = ("revise", latest)
    elif latest not in handover_yes:
        need = ("revise", latest)
    else:
        need = ("handover", None)                   # what runs next is the workflow's, at this stage
    if need[0] in ("revise", "handover") and to_fold:  # the owner changed an answer: fold it first
        roots = set(pm.contract()["decision_packet"]["roots"])
        if any(b["fields"].get("kind") in roots for b in to_fold):
            need = ("reshape", None)
        elif not post_promote:          # on the promoted PRD a changed answer is minor: /write-prd fold folds it
            need = ("revise", latest)

    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    action, rn = rec.get("action"), rec.get("n")
    # round ledger and the way out of an exhausted loop (references/escalation.md)
    lerrs, rnd, hist = pm.check_ledger(m)
    errs += lerrs
    # rounds count per candidate: each stage's loop has its own cap (steps.run-readiness.loop)
    on_latest = rounds_on(hist, latest)
    tidy = not post_promote and consistency_only(failed_any.get(latest, []), linted.get(latest, []))
    if bool(m.get("consistency")) != tidy:
        errs.append(f"bad-consistency-round: the manifest says consistency {bool(m.get('consistency'))}, but candidate "
                    f"{latest}'s failing rows {failed_any.get(latest, []) or 'none'} "
                    f"{'are' if tidy else 'are not'} only lint-fixable consistency ({', '.join(CONSISTENCY)}) — "
                    f"mark the round `consistency: true` exactly when they are (the round ledger keeps the mark)")
    on_latest -= tidy                               # a consistency round is not spent against the cap
    cap = pm.loop_cap(SKILL)
    eerrs, choice = pm.check_escalation(m, rnd=on_latest, hist=hist, cap=cap,
                                        looping=need[0] == "revise", answered=answered,   # a rival starts its own count
                                        open_critical=failing.get(rn, []) if isinstance(rn, int) else [],
                                        node=SKILL)
    errs += eerrs
    # a round re-judges what changed: a row that passed last round on this candidate and fails now names what
    # changed since (an id the revise touched, or an answer) — text nobody touched keeps its verdict (walk 216, L3)
    prev = hist[-1] if hist and judged(hist[-1]) == latest else None
    if prev is not None:
        newly = sorted(set(failing.get(latest, [])) - {str(f) for f in prev.get("failed") or []}, key=pm.id_key)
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
        need = {"accept": ("handover", None), "extend": need, "upstream": ("reshape", None),
                "stop": ("stop", None)}[choice]
    if not post_promote and need[0] not in ("revise", "reshape", "answer-questions", "stop"):
        folded_by_judge = {f.get("q") for f in m.get("folds") or [] if isinstance(f, dict)}
        for q in unfolded:                  # the candidate goes on without its author: each answer is a fold
            if q not in reshaping and q not in folded_by_judge:
                errs.append(f"fold-missing: {q} is answered and not in the candidate, and the report has no fold "
                            f"for it — write its exact change in folds; its author applies it (a plain answer never "
                            f"sends the candidate back)")
    if action not in pm.vocab("recommend_action"):
        errs.append(f"bad-manifest: recommend.action {action!r} not in {pm.vocab('recommend_action')}")
    else:
        if action != need[0] or (need[1] is not None and rn != need[1]):
            errs.append(f"wrong-next-step: recommend {action} n={rn}; the facts require {need[0]}"
                        f"{'' if need[1] is None else f' n={need[1]}'} (blocking open {blocking_open or 'none'}, "
                        f"reshaping answers {reshaping or 'none'}, handover yes {handover_yes or 'none'}, "
                        f"candidates {sorted(scored, key=pm.id_key)})")
        errs += pm.check_handoff(m, SKILL, pm.contract()["handoff"]["readiness_outcome"][action],
                                 stage=stage)
    escalating = any(q["fields"].get("kind") in pm.escalation_kinds(pm.lane_of(SKILL)) and not q["fields"].get("answer")
                     for q in qblocks)
    handing = escalating or action == "handover"
    if brought_unpacked and not handing:
        errs.append(f"owner-decisions-unpacked: {', '.join(brought_unpacked)} the owner brings from an outside party "
                    f"(brought-by, or an assumption closed open) and not in the decision packet; it waits there from "
                    f"the round it was answered in, whatever the outcome")
    if unpacked and handing:
        errs.append(f"owner-decisions-unpacked: {', '.join(unpacked)} answered for the owner (acting or policy) "
                    f"and not in the decision packet; every one waits there for its owner")
    reasons = rec.get("reasons")
    if not isinstance(reasons, list) or not reasons or any(
            not isinstance(r, dict) or pm.blank(r.get("id")) or pm.blank(r.get("text")) for r in reasons):
        errs.append("unnumbered-reasons: recommend.reasons needs [{id, text, rows | candidate}, ...]")
    else:
        valid = set(R_ROWS + V_ROWS + H_ROWS)
        errs += [f"unanchored-reason: reason {r.get('id')} names no rows (rows: [R1, …]) or candidate (candidate: n)"
                 for r in reasons if not (isinstance(r.get("candidate"), int) or
                                          (r.get("rows") and set(map(str, r["rows"])) <= valid))]
    rnd = m.get("round") if isinstance(m.get("round"), int) else None
    tagged = [q for q in qblocks if q["fields"].get("context-gap")
              and not (rnd and q["fields"].get("round", "").isdigit() and int(q["fields"]["round"]) > rnd)]
    errs += pm.context_gap_problems("the readiness report", pm.frontmatter(text).get("kind"),
                                    [(q["id"], q["fields"]["context-gap"], q["fields"].get("round")) for q in tagged],
                                    m.get("context_gaps"))
    intake = pm.docs_root(path) / "docs" / "intake" / f"{own}.md"
    for q in qblocks:
        errs += pm.intake_cite_problems(q["id"], q["fields"].get("rests-on", ""), bool(q["fields"].get("context-gap")),
                                        intake)
    errs += pm.read_scope(m.get("read"), READ_SCOPE, own, SKILL)
    return list(dict.fromkeys(errs))


def unresolved_before_judged(path: Path, own: str) -> list[str]:
    """The promoted PRD is judged after its owner resolved the packet and reviewed it (/resolve-decisions after
    promote; pm.unresolved_before_judged)."""
    gate = next((g for g, a in pm.packet_artifacts().items() if a == pm.node_packet(SKILL)), None)
    repo = pm.docs_root(path)
    return pm.unresolved_before_judged(gate, own, repo, repo / "docs" / "prd" / f"{own}.md", "PRD") if gate else []


def stale(path: Path) -> str:
    """For the walk (prayog check reached_nodes, the frontier's why): a judgement of the promoted PRD once the PRD
    returned as candidate 1 (no live PRD) counts for nothing — '' when it stands."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {} if path.is_file() else {}
    gone = m.get("stage") == "promoted" and not (path.resolve().parents[2] / "prd" / f"{path.parent.name}.md").is_file()
    return f"{prd_lint.RETURNED}; candidate 1 is judged at candidate-1" if gone else ""


def after_pass(path: Path) -> list[str]:
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    return pm.ending(path, SKILL, path.parent.name, stage=m.get("stage"))


def record(path: Path, item: str, repo: Path, checks: list[dict]) -> dict:
    """The PM walk record (prayog check prd --record): questions and rounds, candidates scored, the recommendation,
    and owner decisions made by their owner."""
    docs = path.resolve().parents[2]
    live, cand_dir = docs / "prd" / f"{item}.md", docs / "prd" / item
    outline, qfile = docs / "outline" / f"{item}.md", path.parent / "questions.md"

    def man(p: Path) -> dict:
        return (pm.manifest(p.read_text(encoding="utf-8"))[0] or {}) if p.is_file() else {}
    om, rm = man(outline), man(path)
    blocks = pm.question_blocks(qfile.read_text(encoding="utf-8")) if qfile.is_file() else []
    rounds = {q["fields"].get("round") for q in blocks if q["fields"].get("round")}
    rec = rm.get("recommend") if isinstance(rm.get("recommend"), dict) else {}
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
        "recommend": {"action": rec.get("action"), "n": rec.get("n")},
        "owner_decisions": {"total": len(owner), "made_by_owner": sum(pm.owner_decided(d, {
            q["id"]: q["fields"].get("answered-by", "") for q in blocks}) for d in owner)},
    }
