#!/usr/bin/env python3
"""Run the lane validators on the artifacts a run left in its workspace.

Returns {validator, path, pass, findings} per artifact found. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prayog import manifest as pm
from prayog.rules.papers import outline as outline_lint
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import questions as questions_lint
from prayog.rules.papers import readiness as readiness_lint


def _words(s: str) -> str:
    return " ".join(str(s).replace("*", "").split()).lower()


def intake_from_prompt(docs: Path, prompt: str) -> dict:
    """An agent PM passes only text a person gave it: every line of each stored intake's `## context` (and of its
    ask) is in the person's prompt, word for word. {validator, pass, findings: [the lines the prompt lacks]}."""
    said = _words(prompt)
    foreign = []
    for path in sorted((docs / "intake").glob("*.md")):
        secs = pm.sections(path.read_text(encoding="utf-8"))
        for ln in secs.get("context", "").splitlines():
            if ln.strip() and not ln.lstrip().startswith("#") and _words(ln) not in said:
                foreign.append(f"{path.name}: {ln.strip()}")
    found = (docs / "intake").is_dir() and any((docs / "intake").glob("*.md"))
    return {"validator": "intake_from_prompt", "pass": bool(found) and not foreign,
            "findings": foreign or ([] if found else ["no stored intake under docs/intake/"])}


def grade(docs: Path, initiative: str) -> list[dict]:
    out = []

    def run(name: str, path: Path, errs: list[str]) -> None:
        out.append({"validator": name, "path": str(path.relative_to(docs.parent)), "pass": not errs, "findings": errs})

    o = docs / "outline" / f"{initiative}.md"
    if o.is_file():
        run("outline_lint", o, outline_lint.lint(o))
    for c in sorted((docs / "prd" / initiative).glob("*.md")) if (docs / "prd" / initiative).is_dir() else []:
        run("prd_lint", c, prd_lint.lint(c) + prd_lint.cross_prd(c)[0])
    live = docs / "prd" / f"{initiative}.md"
    if live.is_file():
        run("prd_lint", live, prd_lint.lint(live) + prd_lint.cross_prd(live)[0])
    r = docs / "readiness" / initiative
    if (r / "questions.md").is_file():
        run("questions_lint", r / "questions.md", questions_lint.lint(r / "questions.md"))
    if (r / "report.md").is_file():
        run("readiness_lint", r / "report.md", readiness_lint.lint(r / "report.md"))
    return out
