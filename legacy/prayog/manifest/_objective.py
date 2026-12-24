"""The objective: what the item is for, set in the outline and carried word for word by every PRD candidate.

`objective {outcome, measure, must_hold[{id: OBJ-nn, line}], first_release_must[SCP ids], may_flex[SCP ids or
later items' what], serves {programme, jobs}}` (references/objective.md). A kind in the intake's context_kinds
needs every part; any other kind needs only `outcome` and `must_hold`, and a part it states is checked the same
way. Only structure is refused here: whether an outcome is narrower than the job is readiness's judgement (R1).
"""
from __future__ import annotations

from prayog.manifest import _contract as _c
from prayog.manifest._ids import id_ok
from prayog.manifest._text import blank

__all__ = ['NOT_STATED', 'full_objective', 'objective_problems', 'objective_lines', 'repos_in_pm_lane']


NOT_STATED = "not stated"   # serves.programme when the intake's context states no programme objective
PARTS = ("outcome", "measure", "must_hold", "first_release_must", "may_flex", "serves")


def full_objective(kind) -> bool:
    """Does this kind state the whole objective? Every kind in the intake's context_kinds does, and so does an
    outline whose stamp names no kind; any other kind states its outcome and must_hold."""
    return not kind or kind in _c.contract()["artifacts"]["intake"]["context_kinds"]


def objective_lines(obj) -> set[str]:
    """The OBJ ids the objective's must_hold lines define."""
    rows = obj.get("must_hold") if isinstance(obj, dict) else None
    return {r["id"] for r in rows or [] if isinstance(r, dict) and id_ok("OBJ", r.get("id"))}


def objective_problems(obj, full: bool, scope_in: set, flexible: set, jobs: list | None) -> list[str]:
    """Refusals for the objective's structure. scope_in: the scope's in-scope SCP ids; flexible: what may flex
    (scope_in, and the later items by what); jobs: the job names every objective serves (None: not checked)."""
    if not isinstance(obj, dict) or set(obj) - set(PARTS):
        return [f"missing-objective: objective is {{{', '.join(PARTS)}}} (references/objective.md)"]
    errs = []
    need = PARTS if full else ("outcome", "must_hold")
    absent = [k for k in need if k not in obj]
    if absent:
        errs.append(f"missing-objective: objective has no {', '.join(absent)}")
    for k in ("outcome", "measure"):
        if k in obj and (not isinstance(obj[k], str) or blank(obj[k])):
            errs.append(f"missing-objective: objective.{k} is empty")
    if "must_hold" in obj:
        rows = obj["must_hold"]
        if not isinstance(rows, list) or not rows or not all(
                isinstance(r, dict) and set(r) == {"id", "line"} and id_ok("OBJ", r["id"]) and isinstance(r["line"], str)
                and not blank(r["line"]) for r in rows) or len(objective_lines(obj)) != len(rows):
            errs.append("missing-objective: objective.must_hold is one or more lines {id: OBJ-nn, line}, each id once")
    if "first_release_must" in obj:
        frm = obj["first_release_must"]
        if not isinstance(frm, list) or not frm:
            errs.append("missing-objective: objective.first_release_must names the in-scope items (SCP ids) the "
                        "first release cannot ship without")
        elif out := [x for x in frm if x not in scope_in]:
            errs.append(f"objective-outside-scope: objective.first_release_must {out} is not in scope.in")
    if "may_flex" in obj:
        flex = obj["may_flex"]
        if not isinstance(flex, list):
            errs.append("missing-objective: objective.may_flex is a list (in-scope SCP ids, later items by what)")
        elif out := [x for x in flex if x not in flexible]:
            errs.append(f"objective-outside-scope: objective.may_flex {out} is neither in scope.in nor a later item")
    if "serves" in obj:
        serves = obj["serves"]
        if not isinstance(serves, dict) or set(serves) != {"programme", "jobs"} \
                or not isinstance(serves["programme"], str) or blank(serves["programme"]) \
                or not isinstance(serves["jobs"], list):
            errs.append(f"missing-objective: objective.serves is {{programme: the programme objective as the intake "
                        f"states it, or {NOT_STATED!r}; jobs: the job names}}")
        elif jobs is not None:
            missing = [j for j in jobs if j not in serves["jobs"]]
            unknown = [j for j in serves["jobs"] if j not in jobs]
            if missing or unknown:
                errs.append(f"unserved-job: objective.serves.jobs must name every job: missing {missing}, "
                            f"not a job {unknown}")
    return errs


def repos_in_pm_lane(what: str) -> str:
    """The refusal for repos named in the PM lane (an outline shape, the outline's or the PRD's budget, the PRD's
    scope): the PM lane is about the experience; the design lane finds where the work lands."""
    return (f"repos-in-pm-lane: {what} names repos — the PM lane says what the actor gets and what it is worth, "
            f"never where the work lands (the design lane finds the repos)")
