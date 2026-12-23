"""Context gaps: the questions a context fact would have answered, for a kind that brings its context.

A question the PM's context (the intake's `## context`, contract artifacts.intake.context_parts) would have
answered carries `context-gap: <part>` (an outline question's `context_gap`); the outline and the readiness
report count them per round (`context_gaps: {"<round>": n}`). An objective that serves no stated programme
objective (`serves.programme: "not stated"`) is a context gap of `objective`. Nothing here stops a run: the
gaps are warnings, shown at the gate (the facts to supply next time) and on the gate pull request's context
line. Only a malformed tag or count is refused (bad-context-gap), and a cited intake line the intake does not
hold (bad-intake-cite).
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

__all__ = ['context_gap_problems', 'intake_cite_problems', 'context_gaps', 'context_gap_callouts',
           'context_line', 'context_kind', 'context_state']

CITE = re.compile(r"^intake\s*§\s*context\b\s*,?\s*(.*)$", re.I)   # `[observed: intake § Context, <line>]`


def _spec() -> dict:
    return pm.contract()["artifacts"]["intake"]


def context_kind(kind) -> bool:
    """Does this kind bring its context at triage (the intake's context_kinds)?"""
    return kind in _spec()["context_kinds"]


def _norm(s: str) -> str:
    return " ".join(str(s).strip().strip("\"'“”‘’`").split()).lower()


def _cited(rests_on: str) -> list[str]:
    """The intake context lines a rests-on cites (`[observed: intake § Context, <line>]`)."""
    facts, _ = pm.rests_on(rests_on or "")
    return [m.group(1) for f in facts if f["status"] == "observed" for m in [CITE.match(f["source"])] if m]


def context_gap_problems(where: str, kind, tags: list[tuple[str, object, object]], counts) -> list[str]:
    """Refusals for the tags [(question id, its context-gap part, its round)] and the paper's per-round counts
    (`context_gaps`), for a paper of this kind."""
    parts = _spec()["context_parts"]
    errs = []
    if tags and kind and not context_kind(kind):
        errs.append(f"bad-context-gap: {where} tags {', '.join(q for q, _p, _r in tags)} with a context gap, but a "
                    f"{kind} item brings no context (context_kinds: {', '.join(_spec()['context_kinds'])})")
    for qid, part, _r in tags:
        if part not in parts:
            errs.append(f"bad-context-gap: {qid}'s context gap {part!r} is not a context part ({', '.join(parts)})")
    got: dict[str, int] = {}
    for qid, _p, rnd in tags:
        if not str(rnd).isdigit():
            errs.append(f"bad-context-gap: {qid} is tagged with a context gap but names no round")
            continue
        got[str(int(rnd))] = got.get(str(int(rnd)), 0) + 1
    if counts is not None and (not isinstance(counts, dict) or not all(
            str(k).isdigit() and isinstance(v, int) and v >= 0 for k, v in counts.items())):
        return errs + [f"bad-context-gap: {where}'s context_gaps is {{\"<round>\": count}}, got {counts!r}"]
    have = {str(int(k)): v for k, v in (counts or {}).items() if v}
    if have != got:
        errs.append(f"bad-context-gap: {where}'s context_gaps {have or {}} does not count its tagged questions "
                    f"{got or {}} (per round)")
    return errs


def intake_cite_problems(qid: str, rests_on: str, tagged: bool, intake: Path) -> list[str]:
    """A question that cites the intake's context is answered from it, so it is no context gap; and every line it
    cites is in the intake's `## context`."""
    cited = _cited(rests_on)
    if not cited:
        return []
    errs = [f"bad-context-gap: {qid} rests on the intake's context ([observed: intake § Context, …]) and is "
            f"tagged a context gap — a fact the context gave is no gap"] if tagged else []
    if not intake.is_file():
        return errs + [f"bad-intake-cite: {qid} cites the intake's context, but there is no intake at {intake}"]
    ctx = pm.sections(intake.read_text(encoding="utf-8")).get("context", "")
    # the PM's words as running text: a sentence the intake wraps over two lines is one line of the context
    paras = re.split(r"\n\s*\n|\n(?=\s*(?:[-*+]|\d+\.)\s)",
                     "\n".join(ln for ln in ctx.splitlines() if not ln.lstrip().startswith("#")))
    lines = [_norm(p) for p in paras if p.strip()]
    for line in cited:
        if not _norm(line) or not any(_norm(line) in ln for ln in lines):
            errs.append(f"bad-intake-cite: {qid} cites intake § Context {line!r}, which is no line of "
                        f"{intake.name}'s ## context — cite the PM's words as the intake holds them")
    return errs


def _manifest(path: Path) -> dict:
    return (pm.manifest(path.read_text(encoding="utf-8"))[0] or {}) if path.is_file() else {}


def context_gaps(repo: Path, iid: str) -> dict[str, list[str]]:
    """{part: [its sources]} — the outline's tagged questions, the readiness log's, and an objective that serves
    no stated programme objective (the live PRD's, else the outline's) — from the papers in this checkout."""
    docs = repo / "docs"
    gaps: dict[str, list[str]] = {}
    outline = _manifest(docs / "outline" / f"{iid}.md")
    for q in outline.get("questions") or []:
        if isinstance(q, dict) and q.get("context_gap"):
            gaps.setdefault(str(q["context_gap"]), []).append(f"outline {q.get('id')}")
    log = docs / "readiness" / iid / "questions.md"
    for q in pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []:
        if q["fields"].get("context-gap"):
            gaps.setdefault(q["fields"]["context-gap"], []).append(f"readiness {q['id']}")
    prd = _manifest(docs / "prd" / f"{iid}.md")
    obj = (prd or outline).get("objective")
    serves = obj.get("serves") if isinstance(obj, dict) else None
    if isinstance(serves, dict) and serves.get("programme") == pm.NOT_STATED:
        gaps.setdefault("objective", []).append(f"{'PRD' if prd else 'outline'} objective.serves.programme "
                                                f"{pm.NOT_STATED}")
    return gaps


def context_gap_callouts(repo: Path, iid: str) -> list[str]:
    """The facts to supply next time, one line per context part, with its sources."""
    return [f"facts to supply next time: {part} ({'; '.join(src)})" for part, src in context_gaps(repo, iid).items()]


def context_state(text: str, kind) -> str | None:
    """What the stored intake's context check found: supplied (every part given), partial or missing (none
    given); None for a kind that brings no context. The board's Context field and the gate's context line."""
    from prayog.rules.papers import intake
    check = intake.context_check(text, kind)
    if check is None:
        return None
    given = sum(v == "given" for v in check.values())
    return "supplied" if given == len(check) else "partial" if given else "missing"


def context_line(repo: Path, iid: str, kind) -> str | None:
    """The gate's context line for a kind that brings its context: the intake's context check and the gaps;
    None for any other kind."""
    if not context_kind(kind):
        return None
    from prayog.rules.papers import intake
    path = repo / "docs" / "intake" / f"{iid}.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else None
    state = context_state(text, kind) if text is not None else f"unread (no docs/intake/{iid}.md here)"
    check = f"{state} ({intake.check_line(intake.context_check(text, kind))})" if state == "partial" else state
    gaps = context_gaps(repo, iid)
    return f"context {check} · " + (f"{sum(map(len, gaps.values()))} context gap(s): "
                                    + ", ".join(f"{p} ({'; '.join(s)})" for p, s in gaps.items())
                                    if gaps else "no context gaps")
