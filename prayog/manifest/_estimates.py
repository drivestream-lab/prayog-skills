"""Appetite, estimates and actuals side by side: the gate summary's comparison line.

`appetite 8 wk · impact not estimated · solution 6 wk (2027-W05–2027-W10) · spec fx-api 3 wk · plan 7 wk
(2027-W05–2027-W11) · actual 3 wk (2027-W02–2027-W04; W1 closed 2027-W04)`. Every part is read from the papers
beside the checkout (the PRD in the meta repo, the impact map, solution and plan in the design repo, each repo's
work-manifest) and shown as it is: a missing estimate reads "not estimated", and nothing compares them — a
mismatch is never refused. Actuals are never typed: they come from merge dates on the forge (the PRD gate's
merge starts the count, the closure's merge or today ends it, each wave closes in its closeout's merge week); a
session that reads no forge shows NOT CHECKED HERE.
"""
from __future__ import annotations

import datetime
from pathlib import Path

from prayog import manifest as pm

__all__ = ['comparison_line', 'actual_weeks']


def _manifest(path: Path) -> dict:
    if not path.is_file():
        return {}
    if path.suffix == ".md":
        return pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    return pm.json_doc(path)[0] or {}


def _week(d: datetime.date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _actual(iid: str, kind: str, meta: Path, specs: list[Path], today: datetime.date) -> str:
    """The actual weeks from merge dates: the PRD gate's merge of the work branch in the meta repo starts the count;
    the closure's merge ends it (today while it is open); each wave closes in its closeout's merge week."""
    br = pm.contract()["branches"]
    name = lambda tpl, **v: pm.PLACEHOLDER.sub(lambda m: str({"id": iid, "kind": kind, **v}.get(m.group(1), m.group(0))), tpl)
    start, unread = pm.merged_on(meta, name(br["work"]))
    if unread:
        return "actual " + pm.unchecked_line(unread)
    if start is None:
        return "actual not started (the PRD gate has not merged)"
    end, unread = pm.merged_on(meta, name(br["closure"]))
    if unread:
        return "actual " + pm.unchecked_line(unread)
    span = actual_weeks(start, end or today)
    closed = []
    for repo in specs:
        for wave in sorted(pm.item_waves(repo, iid)):
            on, unread = pm.merged_on(repo, name(br["closeout"], wave=wave))
            if unread:
                return "actual " + pm.unchecked_line(unread)
            if on is not None:
                closed.append(f"{repo.name} W{wave} closed {_week(on)}")
    return f"actual {span[:-1]}{'; ' + ', '.join(closed) if closed else ''})"


def actual_weeks(start: datetime.date, end: datetime.date) -> str:
    """The calendar weeks from the PRD gate's merge to `end` (the closure's merge, or today), both counted:
    '5 wk (2027-W02–2027-W06)'."""
    monday = lambda d: d - datetime.timedelta(days=d.weekday())  # noqa: E731
    return f"{(monday(end) - monday(start)).days // 7 + 1} wk ({_week(start)}–{_week(end)})"


def comparison_line(iid: str, kind: str, repo: Path, today: datetime.date | None = None) -> str:
    meta = pm.programme_meta(repo) or repo   # the PRD's repo: the meta repo, this checkout when none is beside it
    try:
        design = pm.design_repo(repo)
    except pm.DesignRepoError:
        design = None
    budget = _manifest(meta / "docs" / "prd" / f"{iid}.md").get("budget") \
        or _manifest(meta / "docs" / "outline" / f"{iid}.md").get("budget") or {}
    appetite = {k: v for k, v in budget.items() if k in ("weeks", "calendar")} if isinstance(budget, dict) else {}
    parts = [f"appetite {pm.estimate_text(appetite) if appetite else 'not set'}"]
    for lane, art in (("impact", "impact"), ("solution", "solution")):
        est = _manifest(design / "docs" / art / f"{iid}.md").get("estimate") if design else None
        parts.append(f"{lane} {pm.estimate_text(est)}")
    specs = [d for d in ([repo] if (repo / "docs" / "spec" / iid / "manifest.yaml").is_file() else []) +
             [d for d in pm.beside(repo) if d != repo and (d / "docs" / "spec" / iid / "manifest.yaml").is_file()]]
    parts.append("spec " + (", ".join(f"{d.name} {pm.estimate_text(_manifest(d / 'docs' / 'spec' / iid / 'manifest.yaml').get('estimate'))}"
                                     for d in specs) or pm.NOT_ESTIMATED))
    plan = _manifest(design / "docs" / "plan" / f"{iid}.md") if design else {}
    parts.append(f"plan {pm.estimate_text(plan.get('estimate'))}")
    parts.append(_actual(iid, kind, meta, specs, today or datetime.date.today()))
    return " · ".join(parts)
