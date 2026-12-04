#!/usr/bin/env python3
"""Validate acceptance-test coverage (references/prompt-architecture.md: Validate).

Usage: tests_lint.py tests/acceptance/{id}/coverage.md

Reads the spec and work-manifest of the same initiative (which must pass
spec_lint) and checks the declared coverage and red run against them.
Whether a test asserts the right behaviour is a judge row (/review-spec S5).

Findings:
  bad-manifest     missing / invalid manifest, key, type or vocabulary
  missing-section  a required section is missing
  bad-stamp-lane   the stamp does not name write-tests and its lane
  unspecified      the spec is missing or fails spec_lint
  outside-dir      a test file outside tests/acceptance/{id}/ or missing
  phantom-test     a test name that does not occur in its file
  bad-cover        a covered id that is not a spec AT or a work-manifest task
  uncovered        an AT or task neither covered nor declared not covered with why
  no-red-run       no red run, a result other than failed, or a test neither
                   failing nor declared passes_already with why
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
SECTIONS = ("coverage", "red-run", "manifest")
FIXED_READS = ["../*-meta/docs/prd/{own}.md", "docs/spec/{own}/*", "docs/grounding/{own}/*", "tests/*",
               ".harness/profile.yaml", "pyproject.toml", "package.json"]


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    repo = path.resolve().parents[3]
    spec = repo / "docs" / "spec" / own / "spec.md"
    if not spec.is_file():
        return errs + [f"unspecified: no docs/spec/{own}/spec.md"]
    serrs = spec_lint.lint(spec)
    if serrs:
        return errs + [f"unspecified: the spec fails spec_lint ({serrs[0]})"]
    sm = pm.manifest(spec.read_text(encoding="utf-8"))[0] or {}
    wm = pm.json_doc(spec.parent / "manifest.yaml")[0] or {}
    ats = {a["id"] for a in sm.get("acceptance") or []}
    tasks = {t["id"] for w in wm.get("work") or [] for t in w.get("tasks") or []}
    known = ats | tasks

    tdir = f"tests/acceptance/{own}/"
    covered: set[str] = set()
    tests = [t for t in m.get("tests") or [] if isinstance(t, dict)]
    tids = set()
    for t in tests:
        tid, f, name = t.get("id"), t.get("file"), t.get("name")
        tids.add(tid)
        if not isinstance(f, str) or not f.startswith(tdir) or ".." in Path(f).parts or not (repo / f).is_file():
            errs.append(f"outside-dir: {tid} file {f!r} is not a file under {tdir}")
        elif pm.blank(name) or name not in (repo / f).read_text(encoding="utf-8", errors="replace"):
            errs.append(f"phantom-test: {tid} name {name!r} does not occur in {f}")
        for c in t.get("covers") or []:
            if c not in known:
                errs.append(f"bad-cover: {tid} covers {c!r}, not a spec AT or work-manifest task")
            covered.add(c)
        if not t.get("covers"):
            errs.append(f"bad-cover: {tid} covers nothing")
    declared = {n.get("id") for n in m.get("not_covered") or [] if isinstance(n, dict) and not pm.blank(n.get("why"))}
    errs += [f"uncovered: {i} has no test and no not_covered entry with why" for i in sorted(known - covered - declared)]

    rr = m.get("red_run") if isinstance(m.get("red_run"), dict) else {}
    if pm.blank(rr.get("command")) or rr.get("result") not in pm.vocab("red_result"):
        errs.append(f"no-red-run: red_run needs a command and a result in {pm.vocab('red_result')}")
    elif rr["result"] != "failed":
        errs.append(f"no-red-run: the red run {rr['result']}; before the build the new tests must fail")
    failing = set(rr.get("failing") or [])
    already = {p.get("id") for p in rr.get("passes_already") or [] if isinstance(p, dict) and not pm.blank(p.get("why"))}
    errs += [f"no-red-run: {t} is neither failing nor passes_already with why" for t in sorted(tids - failing - already)]
    errs += [f"no-red-run: red_run names {t}, which is not a declared test" for t in sorted((failing | already) - tids)]

    errs += pm.check_handoff(m, SKILL, "pass")
    roots = [r.rstrip("/") + "/*" for r in pm.layout(repo).get("source_roots") or []]
    errs += pm.read_scope(m.get("read"), FIXED_READS + roots, own)
    return list(dict.fromkeys(errs))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
