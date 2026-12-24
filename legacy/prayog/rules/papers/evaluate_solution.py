"""Validate a solution evaluation: /evaluate-solution's comparison of the solution candidates and the tech lead's
promote answer.

Usage: prayog lint evaluate-solution docs/solution/{id}/evaluation.md

The judge (review-solution) judges each candidate alone; the evaluation is the only place they are compared. It
runs when every candidate the judge passed in this pass is ready and none is stale; a candidate 2 that is the red
team's no-rival record is closed and not compared (one candidate: nothing to compare, the tech lead is still
asked to promote it).

Rows: the registry's X ids (ids.checks.X), what each compares defined in skills/evaluate-solution/SKILL.md
§ Rows; one per row when two candidates are compared, `better` a candidate n or `even`.

Manifest (```json under ## manifest):
  {item, read, candidates: [n, ...], rows: [{id: X1..X5, better: n | even, reason}],
   recommend: {n, why}, promote_decision: {q, chosen_n, why} | null, returned?: candidate 1's returned,
   handoff: {stage: evaluate-solution, outcome: pass | needs-input}}

Findings:
  bad-manifest / bad-stamp-lane / bad-handoff / borrowed-answer   (as the other validators)
  bad-candidates     candidates differ from the candidate files on disk (a no-rival candidate 2 excluded)
  unready-candidate  a compared candidate the judge has not passed in this pass (its latest round at
                     candidate-<n> in docs/solution/{id}-review.md)
  stale-candidate    an answer that applies to a candidate (applies-to) is not folded into it: its author folds
                     it before the candidates are compared
  (once the promoted solution exists, the comparison is history: unready and stale are not re-judged)
  missing-row        two candidates and an X row absent (or a row with one candidate)
  superseded-evaluation  the evaluation does not carry candidate 1's returned: it compared an earlier pass's
                     candidates (the walk compares again)
  promote-unasked    outcome pass with no answered promote question (kind solution-choice in
                     docs/solution/{id}-questions.md) behind promote_decision, or needs-input with none open
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import solution as solution_lint
from prayog.rules.papers import solution_review

SKILL = "evaluate-solution"
ROWS = pm.check_rows("X")
PROMOTE = "solution-choice"
AUTHOR = {1: solution_lint.SKILL, 2: solution_lint.RED}


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    cand_dir = path.resolve().parent
    item = cand_dir.name
    sol = cand_dir.parent
    on_disk = sorted(int(p.stem) for p in cand_dir.glob("*.md") if p.stem.isdigit()
                     and not solution_lint.no_rival_file(p) and not solution_lint.superseded(p))
    if solution_lint.superseded(path):
        errs.append(f"superseded-evaluation: returned {solution_lint.returned(m)}; candidate 1 is at "
                    f"{solution_lint.walk_pass(cand_dir)} — this compares an earlier pass's candidates")
    if m.get("candidates") != on_disk:
        errs.append(f"bad-candidates: candidates {m.get('candidates')!r}; the candidate files to compare are "
                    f"{on_disk}")
    review = sol / f"{item}-review.md"
    rm = (pm.manifest(review.read_text(encoding="utf-8"))[0] or {}) if review.is_file() else {}
    promoted = (sol / f"{item}.md").is_file()   # once promoted, the comparison is history
    handed = solution_review.passed(rm)
    errs += [f"unready-candidate: candidate {n} — the judge has not passed it in this pass (review-solution at "
             f"candidate-{n}); it is not compared until it is" for n in on_disk if n not in handed and not promoted]
    log = sol / f"{item}-questions.md"
    blocks = pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []
    for n in [] if promoted else on_disk:
        cm = pm.manifest((cand_dir / f"{n}.md").read_text(encoding="utf-8"))[0] or {}
        for q, kind in solution_lint.unfolded_answers(cm, n, blocks):
            errs.append(f"stale-candidate: candidate {n} — {q} ({kind}) applies to it and is not folded; "
                        f"{AUTHOR.get(n, solution_lint.SKILL)} folds it before the candidates are compared")

    rows = m.get("rows") if isinstance(m.get("rows"), list) else None
    if rows is None:
        errs.append("bad-manifest: rows must be a list")
        rows = []
    by_id = {r.get("id"): r for r in rows if isinstance(r, dict)}
    if len(on_disk) < 2:
        if rows:
            errs.append("missing-row: one candidate — nothing to compare; rows is empty")
    else:
        errs += [f"missing-row: {r} (two candidates: every X row compares them)" for r in ROWS if r not in by_id]
        for rid, r in by_id.items():
            if rid not in ROWS or (r.get("better") not in on_disk and r.get("better") != "even") \
                    or pm.blank(r.get("reason")):
                errs.append(f"bad-manifest: rows[{rid!r}] is {{id: X1..X5, better: a candidate n or even, reason}}")

    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    if rec.get("n") not in on_disk or pm.blank(rec.get("why")):
        errs.append(f"bad-manifest: recommend is {{n: one of {on_disk}, why}}")

    promote_qs = {b["id"]: b for b in blocks if b["fields"].get("kind") == PROMOTE}
    pd = m.get("promote_decision")
    if pd is None:
        want = "needs-input"
        if not any(pm.blank(b["fields"].get("answer")) for b in promote_qs.values()):
            errs.append(f"promote-unasked: no promote decision and no promote question ({PROMOTE}) open in "
                        f"docs/solution/{item}-questions.md — the tech lead is asked which candidate goes on")
    else:
        want = "pass"
        q = promote_qs.get(pd.get("q")) if isinstance(pd, dict) else None
        if q is None or pm.blank(q["fields"].get("answer")):
            errs.append(f"promote-unasked: promote_decision names {(pd or {}).get('q')!r}, which is no answered "
                        f"{PROMOTE} question in docs/solution/{item}-questions.md — only the tech lead's answer "
                        f"promotes")
        if not isinstance(pd, dict) or pd.get("chosen_n") not in on_disk or pm.blank(pd.get("why")):
            errs.append(f"bad-manifest: promote_decision is {{q, chosen_n: one of {on_disk}, why: the tech lead's "
                        f"words}}")
    errs += pm.check_handoff(m, SKILL, want)
    errs += pm.design_reads(m, item, SKILL)
    return list(dict.fromkeys(errs))


def stale(path: Path) -> str:
    """For the walk record (prayog check <gate> --record, through reached_nodes): an earlier pass's evaluation counts for
    nothing."""
    return solution_lint.stale(path)


def after_pass(path: Path) -> list[str]:
    return pm.ending(path, SKILL, path.resolve().parent.name)


def record(path: Path, item: str, repo: Path, checks: list[dict]) -> dict:
    """The walk record: the red team's verdict and the tech lead's promote decision."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    c2 = path.resolve().parent / "2.md"
    rt = ((pm.manifest(c2.read_text(encoding="utf-8"))[0] or {}).get("red_team") or {}) if c2.is_file() else {}
    pd = m.get("promote_decision") if isinstance(m.get("promote_decision"), dict) else None
    rec = m.get("recommend") if isinstance(m.get("recommend"), dict) else {}
    return {
        "red_team": rt.get("verdict"),
        "promote": None if pd is None else {"chosen_n": pd.get("chosen_n"), "recommended": rec.get("n"),
                                            "override": pd.get("chosen_n") != rec.get("n"), "why": pd.get("why")},
    }
