"""Validate a Delphi round report: /run-delphi's panel review of PRD candidate 1 before readiness.

Usage: prayog lint delphi docs/delphi/{id}/rounds/{n}/report.md
       prayog check run-delphi {id}        (the latest round report, the step's handoff)

Each round's report records the panel, the key blockers, each item's status, the score and the verdict.
The score and verdict are recomputed here from the items; a report that disagrees is refused.

Manifest (json under ## manifest):
  {id, round, panel: [role, ...], key_blockers: [id, ...], advisory: [id, ...],
   items: [{id, status: consensus | proposed-scope | open-disagreement | open-pm | pm-answered, needs_pm: bool}],
   solved, solved_pct, verdict: accepted | repeat | escalated, pm_questions: [id, ...],
   read, sources, callouts, handoff: {stage: run-delphi, outcome: pass | needs-input}}

Findings:
  bad-manifest / bad-stamp-lane / bad-handoff / borrowed-answer   (as the other validators)
  missing-artifact       a file of the round is missing: blockers.md, discussion.md, or an assessment of a
                         panel expert (expert-<role>-assessment.md); or the summary docs/delphi/{id}.md when
                         the step hands on (pass)
  thin-panel             the panel lacks domain, technology or business
  bad-round              round is not 1..3, differs from the folder, or skips a round
  bad-item               an item names no key blocker, or a status outside the list
  pm-authority-closed    a kill assumption is recorded consensus by the panel
  score-mismatch         solved or solved_pct differs from the items
  verdict-mismatch       verdict differs from the score and the round: accepted above 80%, repeat at or below
                         80% before round 3, escalated at or below 80% in round 3
  round-after-accept     a round follows an accepted round
  pm-unasked             the step hands on (pass) while a PM question of a round is unanswered, or an item
                         needs the PM and no question in docs/delphi/{id}/questions.md targets it
  premature-pass         pass while the latest verdict is repeat
  unfinished             needs-input although the run is finished (accepted or escalated, PM questions answered)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "run-delphi"
STANDING = ("domain", "technology", "business")
MAX_ROUNDS = 3
ACCEPT_ABOVE = 80.0
SOLVED = ("consensus", "proposed-scope", "pm-answered")
STATUSES = SOLVED + ("open-disagreement", "open-pm")
READ_SCOPE = ["docs/outline/{own}.md", "docs/intake/{own}.md", "docs/prd/{own}/*.md", "docs/delphi/{own}.md",
              "docs/delphi/{own}/*", "docs/delphi/{own}/rounds/*/*"]


def expected_verdict(pct: float, rnd: int) -> str:
    if pct > ACCEPT_ABOVE:
        return "accepted"
    return "escalated" if rnd >= MAX_ROUNDS else "repeat"


def _round_of(path: Path) -> int | None:
    m = re.fullmatch(r"(\d+)", path.parent.name)
    return int(m.group(1)) if m and path.parent.parent.name == "rounds" else None


def _manifest(p: Path) -> dict:
    return (pm.manifest(p.read_text(encoding="utf-8"))[0] or {}) if p.is_file() else {}


def _needs_pm(report: Path) -> set[str]:
    return {it["id"] for it in _manifest(report).get("items") or [] if isinstance(it, dict)
            and it.get("needs_pm") is True and isinstance(it.get("id"), str)}


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    rdir = path.parent
    rounds_dir = rdir.parent
    ddir = rounds_dir.parent                      # docs/delphi/{id}
    own = ddir.name
    docs = ddir.parent.parent               # docs

    def bad(msg: str) -> None:
        errs.append(f"bad-manifest: {msg}")

    rnd = m.get("round")
    folder = _round_of(path)
    if not isinstance(rnd, int) or not 1 <= rnd <= MAX_ROUNDS or rnd != folder:
        errs.append(f"bad-round: round {rnd!r} is 1..{MAX_ROUNDS} and names its folder ({folder})")
        rnd = folder or 0
    present = sorted(int(p.name) for p in rounds_dir.iterdir() if p.is_dir() and p.name.isdigit())
    if present and present != list(range(1, present[-1] + 1)):
        errs.append(f"bad-round: rounds on disk {present} are not 1..{present[-1]} in order")
    if present and present[-1] > MAX_ROUNDS:
        errs.append(f"bad-round: round {present[-1]} is past the {MAX_ROUNDS} rounds allowed")

    panel = m.get("panel") if isinstance(m.get("panel"), list) else []
    missing = [r for r in STANDING if r not in panel]
    if missing:
        errs.append(f"thin-panel: the panel lacks {', '.join(missing)}")
    for f in ["blockers.md", "discussion.md"] + [f"expert-{r}-assessment.md" for r in panel if isinstance(r, str)]:
        if not (rdir / f).is_file():
            errs.append(f"missing-artifact: {f} is missing from docs/delphi/{own}/rounds/{rnd}/")

    keys = m.get("key_blockers") if isinstance(m.get("key_blockers"), list) else None
    if not keys:
        bad("key_blockers is a non-empty list of ids")
        keys = []
    items = m.get("items") if isinstance(m.get("items"), list) else []
    by_id = {}
    for it in items:
        if not isinstance(it, dict) or it.get("id") not in keys or it.get("status") not in STATUSES \
                or not isinstance(it.get("needs_pm"), bool):
            errs.append(f"bad-item: {it!r} is {{id: a key blocker, status: {' | '.join(STATUSES)}, needs_pm: bool}}")
            continue
        by_id[it["id"]] = it
    for k in keys:
        if k not in by_id:
            errs.append(f"bad-item: key blocker {k} has no item")
    cm = _manifest(docs / "prd" / own / "1.md")
    kills = {a.get("id") for a in cm.get("assumptions") or [] if isinstance(a, dict) and a.get("kills_shape") is True}
    for k, it in by_id.items():
        if k in kills and it["status"] in ("consensus", "proposed-scope"):
            errs.append(f"pm-authority-closed: {k} is a kill assumption; the panel never closes it (open-pm, "
                        f"or pm-answered once the PM answered)")

    solved = sum(1 for it in by_id.values() if it["status"] in SOLVED)
    pct = round(100.0 * solved / len(keys), 1) if keys else 0.0
    if m.get("solved") != solved or not isinstance(m.get("solved_pct"), (int, float)) \
            or abs(float(m.get("solved_pct")) - pct) > 0.05:
        errs.append(f"score-mismatch: solved {m.get('solved')!r}, solved_pct {m.get('solved_pct')!r}; the items give "
                    f"{solved} of {len(keys)} = {pct}")
    want = expected_verdict(pct, rnd)
    if m.get("verdict") != want:
        errs.append(f"verdict-mismatch: verdict {m.get('verdict')!r}; {pct}% in round {rnd} is {want} "
                    f"(accepted only above {ACCEPT_ABOVE:g}%)")
    for earlier in present:
        if earlier < rnd and _manifest(rounds_dir / str(earlier) / "report.md").get("verdict") == "accepted":
            errs.append(f"round-after-accept: round {earlier} was accepted; no later round runs")

    latest = present[-1] if present else rnd
    h = m.get("handoff") if isinstance(m.get("handoff"), dict) else {}
    outcome = h.get("outcome")
    want_outcome = outcome if outcome in ("pass", "needs-input") else "needs-input"
    if rnd == latest:
        log = ddir / "questions.md"
        blocks = pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []
        unanswered = [b["id"] for b in blocks if pm.blank(b["fields"].get("answer"))]
        targeted = {t for b in blocks
                    for t in re.findall(r"[A-Za-z]+-\d+", str(b["fields"].get("targets") or ""))}
        need = sorted({i for n in present for i in _needs_pm(rounds_dir / str(n) / "report.md")} - targeted)
        finished = want in ("accepted", "escalated")
        if outcome == "pass":
            if not finished:
                errs.append("premature-pass: pass while the verdict is repeat — run the next round")
            if unanswered:
                errs.append(f"pm-unasked: pass while {', '.join(unanswered)} in docs/delphi/{own}/questions.md "
                            f"is unanswered")
            if need:
                errs.append(f"pm-unasked: {', '.join(need)} needs the PM and no question in "
                            f"docs/delphi/{own}/questions.md targets it")
            if not (docs / "delphi" / f"{own}.md").is_file():
                errs.append(f"missing-artifact: docs/delphi/{own}.md, the summary, is written before the step hands on")
        elif outcome == "needs-input" and finished and not unanswered and not need:
            errs.append("unfinished: needs-input, but the verdict is final and every PM question is answered — pass")
    errs += pm.check_handoff(m, SKILL, want_outcome)
    read = m.get("read")
    errs += pm.read_scope(read if isinstance(read, list) else [], READ_SCOPE, own, SKILL)
    return list(dict.fromkeys(errs))


RETURNED = "returned: the promoted PRD was judged major — candidate 1 again"


def stale(path: Path) -> str:
    """For the walk (prayog check reached_nodes, the frontier's why): a Delphi report of an earlier pass — the
    promoted PRD returned as candidate 1 since — counts for nothing; the panel runs again on the new candidate 1."""
    from prayog.rules.papers import prd as prd_lint
    own = path.parent.parent.parent.name
    cand_dir = path.resolve().parents[4] / "prd" / own
    m = _manifest(path)
    if prd_lint.walk_pass(cand_dir) and m.get("returned", 0) != prd_lint.walk_pass(cand_dir):
        return f"{RETURNED}; {path.name} is of the pass before, written again in this one"
    return ""
