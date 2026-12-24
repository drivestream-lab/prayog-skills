"""Validate a cross-repo build plan: every repo planned its own waves; this reconciles them.

Usage: prayog lint plan docs/plan/{id}.md

Lives in the solution-design repo; reads each covered repo's work-manifest from its clone beside
the design repo (docs/spec/{id}/manifest.yaml: waves with `provides` / `needs` as CTR-n@vN) and
the signed solution (each contract's type). An api or event need is built against the
signed contract, so it orders nothing for building; a library need is built on the
provider's code, so the providing wave comes first. Nothing is switched on for users
before every wave it depends on is live — the providers it needs, and the waves the
order says must come first (`after`: a reader that must accept before a writer sends).

Manifest (```json under ## manifest):
  {item, covers: [repo, ...], waiting: [repo, ...],
   order: [{repo, wave, enables?: ["<what the wave switches on for users>"],
            after?: [{repo, wave}], estimate?: {weeks?, calendar?}}, ...],   # earliest first; after: waves that
                                     # must be live before it switches on; estimate: the wave's, best effort
   estimate?: {weeks?, calendar?},   # the critical path's total, best effort
   handoff: {stage: plan-build, outcome: pass | needs-input, next}}

Findings:
  bad-manifest      missing / invalid manifest
  bad-stamp-lane    the stamp does not name plan-build and its lane
  unknown-spec      a covered repo has no work-manifest beside the design repo
  archived-repo     the plan covers or orders an archived repo
  external-repo     the plan covers or orders an external repo (a reference only)
  unplanned-wave    a wave of a covered repo is not in the order
  unmet-need        a wave needs a contract no wave (covered or waiting) provides
  release-order     a wave needs a library contract before the wave that builds it in the order
  cycle             library needs make the waves wait on each other
  early-enable      a wave switches something on for users before a wave it depends on is live: a provider
                    of an api or event it needs, or a wave its `after` names
  malformed-weeks   a wave's estimate or the critical path's total is present and malformed: not whole weeks,
                    or not an ISO week range (a missing one reads "not estimated", never refused)
  missing-section   a schema section is absent (skills/plan-build/references/plan-schema.md)
  bad-handoff       handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

from prayog import manifest as pm

SKILL = "plan-build"
SECTIONS = ("summary", "order", "waits", "waiting", "callouts", "manifest")


def waves(root: Path, repo: str, item: str) -> list[dict] | None:
    """A covered repo's waves, from its work-manifest as signed on its integration branch (None when not there)."""
    text = pm.signed_text(root / repo if (root / repo).is_dir() else None, f"docs/spec/{item}/manifest.yaml")
    if text is None:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    return [w for w in data.get("work") or [] if isinstance(w, dict) and isinstance(w.get("wave"), int)]


def contract_types(design: Path, item: str) -> dict[str, str]:
    """Each contract's type, from the solution as signed on the design repo's integration branch."""
    text = pm.signed_text(design, f"docs/solution/{item}.md")
    if text is None:
        return {}
    sol = pm.manifest(text)[0] or {}
    return {f"{c.get('id')}@v{c.get('version')}": str(c.get("type")) for c in sol.get("contracts") or []
            if isinstance(c, dict)}


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or path.stem)
    design = path.resolve().parents[2]
    root = design.parent
    covers = [str(r).split("/")[-1] for r in m.get("covers") or []]
    waiting = [str(r).split("/")[-1] for r in m.get("waiting") or []]
    order = [(str(o.get("repo")).split("/")[-1], o.get("wave")) for o in m.get("order") or [] if isinstance(o, dict)]
    errs += pm.target_problems(pm.programme_meta(design), covers + [r for r, _ in order], "the plan")
    errs += pm.register_problems(m.get("assumptions"), "plan", "the plan")
    errs += pm.unclosed("plan", pm.handed_to("plan", pm.item_registers(
        item, "plan", meta=pm.programme_meta(design), design=design, specs=[root / r for r in covers])), m.get("assumptions"))
    errs += pm.estimate_problems(m.get("estimate"), "estimate (the critical path's total)")
    for o in m.get("order") or []:
        if isinstance(o, dict):
            errs += pm.estimate_problems(o.get("estimate"), f"{o.get('repo')} wave {o.get('wave')} estimate")
    types = contract_types(design, item)
    planned: dict[tuple[str, int], dict] = {}
    for r in covers:
        ws = waves(root, r, item)
        if ws is None:
            errs.append(f"unknown-spec: {r} has no docs/spec/{item}/manifest.yaml beside the design repo")
            continue
        for w in ws:
            planned[(r, w["wave"])] = w
    pos = {k: i for i, k in enumerate(order)}
    for k in sorted(planned):
        if k not in pos:
            errs.append(f"unplanned-wave: {k[0]} wave {k[1]} is not in the order")
    providers: dict[str, tuple[str, int]] = {}
    for k, w in planned.items():
        for ref in w.get("provides") or []:
            providers[str(ref)] = k
    deps: dict[tuple[str, int], set[tuple[str, int]]] = {k: set() for k in planned}
    for k, w in planned.items():
        for ref in map(str, w.get("needs") or []):
            prov = providers.get(ref)
            if prov is None:
                if not any(ref in [str(x) for x in (waves(root, r, item) or [{}])[0].get("provides") or []]
                           for r in waiting):
                    errs.append(f"unmet-need: {k[0]} wave {k[1]} needs {ref}, which no covered or waiting wave "
                                f"provides")
                continue
            if types.get(ref) == "library":
                deps[k].add(prov)
                if k in pos and prov in pos and pos[prov] > pos[k]:
                    errs.append(f"release-order: {k[0]} wave {k[1]} needs library {ref} before {prov[0]} wave "
                                f"{prov[1]} builds it — move the provider earlier")
    enables = {(str(o.get("repo")).split("/")[-1], o.get("wave")): o.get("enables")
               for o in m.get("order") or [] if isinstance(o, dict) and o.get("enables")}
    after = {(str(o.get("repo")).split("/")[-1], o.get("wave")): [
        (str(a.get("repo")).split("/")[-1], a.get("wave")) for a in o.get("after") or [] if isinstance(a, dict)]
        for o in m.get("order") or [] if isinstance(o, dict)}
    for k, firsts in after.items():
        for f in firsts:
            if f not in pos:
                errs.append(f"bad-manifest: {k[0]} wave {k[1]} is after {f[0]} wave {f[1]}, which is not in the order")
    for k, what in enables.items():
        for ref in map(str, (planned.get(k) or {}).get("needs") or []):
            prov = providers.get(ref)
            if prov and types.get(ref) in ("api", "event") and k in pos and prov in pos and pos[prov] > pos[k]:
                errs.append(f"early-enable: {k[0]} wave {k[1]} switches on {', '.join(map(str, what))} but needs "
                            f"{ref}, which {prov[0]} wave {prov[1]} makes live later — order the provider first")
        for f in after.get(k) or []:
            if k in pos and f in pos and pos[f] > pos[k]:
                errs.append(f"early-enable: {k[0]} wave {k[1]} switches on {', '.join(map(str, what))} but must "
                            f"come after {f[0]} wave {f[1]}, which is later in the order — order it first")
    secs = pm.sections(text)
    for s in SECTIONS:
        if s not in secs:
            errs.append(f"missing-section: ## {s}")
    seen, stack = set(), set()

    def visit(n):
        if n in stack:
            return True
        if n in seen:
            return False
        seen.add(n)
        stack.add(n)
        hit = any(visit(d) for d in deps.get(n, ()))
        stack.discard(n)
        return hit
    if any(visit(n) for n in deps):
        errs.append("cycle: library needs make waves wait on each other — one tech lead re-waves (a spec change)")
    errs += pm.check_handoff(m, SKILL, (m.get("handoff") or {}).get("outcome"))
    return errs
