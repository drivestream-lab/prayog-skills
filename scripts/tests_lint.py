#!/usr/bin/env python3
"""Validate acceptance test cases (references/prompt-architecture.md: Validate).

Usage: tests_lint.py docs/spec/{id}/test-cases.md

Reads the spec and work-manifest beside it (which must pass spec_lint) and
checks the cases against them: every acceptance item and task covered, every
case observed at a boundary the spec defines, and no case naming the build's
internals. Whether a case asserts the right behaviour is a judge row
(/review-spec S5).

Findings:
  bad-manifest     missing / invalid manifest, key, type or vocabulary
  missing-section  a required section is missing
  bad-stamp-lane   the stamp does not name write-tests and its lane
  unspecified      the spec is missing or fails spec_lint
  bad-boundary     a case observed at something the spec does not define as a
                   contract interface or a behaviour
  internal-detail  a case naming a work-manifest file or module
  thin-case        a case without given, when and then, or missing from the
                   cases section
  bad-cover        a covered id that is not a spec AT or a work-manifest task
  uncovered        an AT or task neither covered nor declared not covered with why
  bad-handoff      handoff does not match the workflow
  borrowed-answer  a declared read outside the read scope
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import spec_lint  # noqa: E402

SKILL = "write-tests"
SECTIONS = ("cases", "coverage", "manifest")
FIXED_READS = ["docs/spec/{own}/*", "docs/grounding/{own}/*", "tests/README.md"]


def internal_names(wm: dict) -> set[str]:
    """Paths and module names the work-manifest's tasks touch."""
    names: set[str] = set()
    for w in wm.get("work") or []:
        for t in w.get("tasks") or []:
            for f in t.get("files") or []:
                p = str((f or {}).get("path") or "")
                if p:
                    names |= {p, Path(p).name}
                    if len(Path(p).stem) > 3 and Path(p).stem not in ("__init__", "index", "main"):
                        names.add(Path(p).stem)
    return names


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    spec = path.parent / "spec.md"
    if not spec.is_file():
        return errs + [f"unspecified: no docs/spec/{own}/spec.md"]
    serrs = spec_lint.lint(spec)
    if serrs:
        return errs + [f"unspecified: the spec fails spec_lint ({serrs[0]})"]
    sm = pm.manifest(spec.read_text(encoding="utf-8"))[0] or {}
    wm = pm.json_doc(spec.parent / "manifest.yaml")[0] or {}
    ats = {a["id"] for a in sm.get("acceptance") or []}
    tasks = {t["id"] for w in wm.get("work") or [] for t in w.get("tasks") or []}
    boundaries = {i.get("ctr") for i in sm.get("interfaces") or []} | {b.get("id") for b in sm.get("behaviour") or []}
    internals = internal_names(wm)

    errs += pm.bad_ids("TCS", [c.get("id") for c in m.get("cases") or [] if isinstance(c, dict)])
    covered: set[str] = set()
    for c in m.get("cases") or []:
        if not isinstance(c, dict):
            errs.append("bad-manifest: each case is an object")
            continue
        cid = c.get("id")
        if c.get("boundary") not in boundaries:
            errs.append(f"bad-boundary: {cid} boundary {c.get('boundary')!r} is not a spec interface or behaviour "
                        f"{sorted(b for b in boundaries if b)}")
        if c.get("path") not in pm.vocab("case_path"):
            errs.append(f"bad-manifest: {cid} path {c.get('path')!r} not in {pm.vocab('case_path')}")
        if any(pm.blank(c.get(k)) for k in ("given", "when", "then")) or cid not in secs.get("cases", ""):
            errs.append(f"thin-case: {cid} needs given, when and then, and an entry in the cases section")
        words = " ".join(str(c.get(k) or "") for k in ("given", "when", "then"))
        named = sorted(n for n in internals if n in words)
        if named:
            errs.append(f"internal-detail: {cid} names {named}; describe the boundary, not the build")
        for x in c.get("covers") or []:
            if x not in ats | tasks:
                errs.append(f"bad-cover: {cid} covers {x!r}, not a spec AT or work-manifest task")
            covered.add(x)
        if not c.get("covers"):
            errs.append(f"bad-cover: {cid} covers nothing")
    declared = {n.get("id") for n in m.get("not_covered") or [] if isinstance(n, dict) and not pm.blank(n.get("why"))}
    errs += [f"uncovered: {i} has no case and no not_covered entry with why"
             for i in sorted((ats | tasks) - covered - declared)]

    if m.get("round") != sm.get("round"):
        errs.append(f"round-mismatch: test cases round {m.get('round')}, spec round {sm.get('round')}; "
                    f"revise the cases with the spec")
    errs += pm.check_handoff(m, SKILL, "pass")
    errs += pm.read_scope(m.get("read"), FIXED_READS, own, SKILL)
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    return pm.next_step(SKILL, "pass", path.parent.name)


def main(argv: list[str]) -> int:
    return pm.run_main(argv, lint, __doc__, after_pass)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
