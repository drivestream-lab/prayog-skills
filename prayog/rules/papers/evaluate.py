"""Validate an evaluation: /evaluate-prd's comparison of the PRD candidates and the PM's promote answer.

Usage: prayog lint evaluate docs/readiness/{id}/evaluation.md

Readiness judges each candidate alone; the evaluation is the only place they are compared. It runs when every
candidate readiness judged is handed over (its report row `handover: yes`) and none is stale; a candidate 2 that
is the red team's no-rival record is closed and not compared (one candidate: nothing to compare, the PM is
still asked to promote it).

Rows (E, one per row when two candidates are compared; `better` is a candidate n or `even`):
  E1 job          which candidate does the job (the outline's job and success measure) more fully
  E2 cost         which fits the budget (waves, by) with more room
  E3 risk         which rests on fewer or better-evidenced kill assumptions
  E4 reversal     which is cheaper to undo or change once built
  E5 readiness    which readiness found readier (fewer accepted rows, fewer open questions)

Manifest (```json under ## manifest):
  {id, read, candidates: [n, ...], rows: [{id: E1..E5, better: n | even, reason}],
   recommend: {n, why}, promote_decision: {q, chosen_n, why} | null, returned?: candidate 1's returned,
   handoff: {stage: evaluate-prd, outcome: pass | needs-input}}

Findings:
  bad-manifest / bad-stamp-lane / bad-handoff / borrowed-answer   (as the other validators)
  bad-candidates     candidates differ from the candidate files on disk (a no-rival candidate 2 excluded)
  unready-candidate  a compared candidate readiness did not hand over (report candidates[n].handover yes)
  stale-candidate    an answer that applies to a candidate (applies-to) is not folded into it: its author
                     folds it before the candidates are compared
  (once the live PRD exists, the comparison is history: unready and stale are not re-judged)
  missing-row        two candidates and an E row absent (or a row with one candidate)
  superseded-evaluation  the evaluation does not carry candidate 1's returned: it compared an earlier pass's
                     candidates (the walk compares again)
  promote-unasked    outcome pass with no answered promote question (kind promote in questions.md) behind
                     promote_decision, or needs-input with no promote question open
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import prd as prd_lint

SKILL = "evaluate-prd"
ROWS = pm.check_rows("E")
READ_SCOPE = ["docs/outline/{own}.md", "docs/prd/{own}/*.md", "docs/readiness/{own}/*"]
AUTHOR = {1: prd_lint.SKILL, 2: prd_lint.RED}


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    rdir = path.resolve().parent
    cand_dir = rdir.parent.parent / "prd" / own
    on_disk = sorted(int(p.stem) for p in cand_dir.glob("*.md")
                     if p.stem.isdigit() and not prd_lint.no_rival_file(p) and not prd_lint.superseded(p)) \
        if cand_dir.is_dir() else []
    if prd_lint.superseded(path):
        errs.append(f"superseded-evaluation: returned {prd_lint.returned(m)}; candidate 1 is at "
                    f"{prd_lint.walk_pass(cand_dir)} — this compares an earlier pass's candidates")
    cands = m.get("candidates")
    if cands != on_disk:
        errs.append(f"bad-candidates: candidates {cands!r}; the candidate files to compare are {on_disk}")
    report = rdir / "report.md"
    rm = (pm.manifest(report.read_text(encoding="utf-8"))[0] or {}) if report.is_file() else {}
    # once promoted, the comparison is history: later rounds judge the promoted PRD (prd fold-unapplied)
    promoted = (rdir.parent.parent / "prd" / f"{own}.md").is_file()
    handed = {c.get("n") for c in rm.get("candidates") or [] if isinstance(c, dict) and c.get("handover") == "yes"}
    errs += [f"unready-candidate: candidate {n} — readiness has not handed it over (report candidates[{n}]."
             f"handover yes); it is not compared until it is" for n in on_disk if n not in handed and not promoted]
    log = rdir / "questions.md"
    blocks = pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []
    for n in [] if promoted else on_disk:
        cm = pm.manifest((cand_dir / f"{n}.md").read_text(encoding="utf-8"))[0] or {}
        for q, kind in prd_lint.unfolded_answers(cm, n, blocks):
            errs.append(f"stale-candidate: candidate {n} — readiness {q} ({kind}) applies to it and is not folded; "
                        f"{AUTHOR.get(n, prd_lint.SKILL)} folds it before the candidates are compared")

    rows = m.get("rows") if isinstance(m.get("rows"), list) else None
    if rows is None:
        errs.append("bad-manifest: rows must be a list")
        rows = []
    by_id = {r.get("id"): r for r in rows if isinstance(r, dict)}
    if len(on_disk) < 2:
        if rows:
            errs.append("missing-row: one candidate — nothing to compare; rows is empty")
    else:
        errs += [f"missing-row: {r} (two candidates: every E row compares them)" for r in ROWS if r not in by_id]
        for rid, r in by_id.items():
            if rid not in ROWS or (r.get("better") not in on_disk and r.get("better") != "even") \
                    or pm.blank(r.get("reason")):
                errs.append(f"bad-manifest: rows[{rid!r}] is {{id: E1..E5, better: a candidate n or even, reason}}")

    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    if rec.get("n") not in on_disk or pm.blank(rec.get("why")):
        errs.append(f"bad-manifest: recommend is {{n: one of {on_disk}, why}}")

    promote_qs = {b["id"]: b for b in blocks if b["fields"].get("kind") == "promote"}
    pd = m.get("promote_decision")
    if pd is None:
        want = "needs-input"
        if not any(pm.blank(b["fields"].get("answer")) for b in promote_qs.values()):
            errs.append("promote-unasked: no promote decision and no promote question open in questions.md — the "
                        "PM is asked which candidate to promote")
    else:
        want = "pass"
        q = promote_qs.get(pd.get("q")) if isinstance(pd, dict) else None
        if q is None or pm.blank(q["fields"].get("answer")):
            errs.append(f"promote-unasked: promote_decision names {(pd or {}).get('q')!r}, which is no answered "
                        f"promote question in questions.md — only the PM's answer promotes")
        if not isinstance(pd, dict) or pd.get("chosen_n") not in on_disk or pm.blank(pd.get("why")):
            errs.append(f"bad-manifest: promote_decision is {{q, chosen_n: one of {on_disk}, why: the PM's words}}")
    errs += pm.check_handoff(m, SKILL, want)
    read = m.get("read")
    errs += pm.read_scope(read if isinstance(read, list) else [], READ_SCOPE, own, SKILL)
    return list(dict.fromkeys(errs))


def stale(path: Path) -> str:
    """For the walk (prayog check reached_nodes, the frontier's why): an earlier pass's evaluation counts for
    nothing."""
    return prd_lint.stale(path)


def after_pass(path: Path) -> list[str]:
    return pm.ending(path, SKILL, path.parent.name)


def record(path: Path, item: str, repo: Path, checks: list[dict]) -> dict:
    """The walk record (prayog check prd --record): the red team's verdict and the PM's promote decision."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    c2 = path.resolve().parents[2] / "prd" / item / "2.md"
    rt = ((pm.manifest(c2.read_text(encoding="utf-8"))[0] or {}).get("red_team") or {}) if c2.is_file() else {}
    pd = m.get("promote_decision") if isinstance(m.get("promote_decision"), dict) else None
    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    return {
        "red_team": rt.get("verdict"),
        "promote": None if pd is None else {"chosen_n": pd.get("chosen_n"), "recommended": rec.get("n"),
                                            "override": pd.get("chosen_n") != rec.get("n"), "why": pd.get("why")},
    }
