#!/usr/bin/env python3
"""Validate architecture decision records against MADR 4.0 (structure only).

Usage: adr_lint.py ADR.md [ADR.md ...]

Rules: skills/write-spec/references/adr.md. Whether a trade-off is real is a
judge row (/review-spec S4), not this script.

Findings:
  bad-adr-name      the file is not adr-{nnnn}-{slug}.md
  bad-adr-meta      status / date / concern / decision-makers missing or invalid; the
                    tech-lead (owner of adr decisions) is not a decision-maker
  missing-section   a MADR section is missing
  thin-options      fewer than two considered options, or an option without
                    its pros and cons
  bad-outcome       the chosen option is not one of the considered options
  one-sided         consequences without both a good and a bad
  bad-supersede     supersedes / superseded-by names no existing ADR file
  uncontextual-adr  the context cites no REQ / CTR id, or no path of this repo
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

NAME = re.compile(r"^adr-\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SECTIONS = ("context and problem statement", "decision drivers", "considered options",
            "decision outcome", "pros and cons of the options", "more information")


def bullets(block: str) -> list[str]:
    return [line[2:].strip() for line in block.splitlines() if line.startswith(("* ", "- "))]


def subsections(block: str) -> dict[str, str]:
    parts = re.split(r"^###\s+(.+?)\s*$", block, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1] for i in range(1, len(parts), 2)}


def lint(path: Path) -> list[str]:
    errs: list[str] = []
    if not NAME.match(path.name):
        errs.append(f"bad-adr-name: {path.name} is not adr-{{nnnn}}-{{slug}}.md")
    text = path.read_text(encoding="utf-8")
    fm = pm.frontmatter(text)
    if fm.get("concern") not in pm.vocab("adr_concern"):
        errs.append(f"bad-adr-meta: concern {fm.get('concern')!r} not in {pm.vocab('adr_concern')}")
    status = fm.get("status")
    if status not in pm.vocab("adr_status"):
        errs.append(f"bad-adr-meta: status {status!r} not in {pm.vocab('adr_status')}")
    if not DATE.match(fm.get("date", "")):
        errs.append("bad-adr-meta: date must be YYYY-MM-DD")
    makers = [x.strip() for x in fm.get("decision-makers", "").split(",") if x.strip()]
    if "tech-lead" not in makers:
        errs.append("bad-adr-meta: decision-makers must include tech-lead (owner of adr decisions)")
    for key in ("supersedes", "superseded-by"):
        ref = fm.get(key, "")
        if ref and not (path.parent / ref).is_file():
            errs.append(f"bad-supersede: {key} {ref!r} is not an ADR file beside this one")
    if status == "superseded" and not fm.get("superseded-by"):
        errs.append("bad-supersede: a superseded ADR names superseded-by")
    if not re.search(r"^#\s+\S", pm.body(text), re.M):
        errs.append("missing-section: title (# heading)")

    secs = pm.sections(pm.body(text))
    errs += [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    ctx = secs.get("context and problem statement", "")
    repo = pm.find_repo(path)
    if not re.search(r"\b(?:REQ|CTR)-\d{2}\b", ctx) or (repo and not any(
            (repo / m.group(0)).exists() for m in pm.PATHLIKE.finditer(ctx))):
        errs.append("uncontextual-adr: the context must cite the REQ / CTR ids it serves and a path of this repo "
                    "from the grounding")
    options = bullets(secs.get("considered options", ""))
    if len(options) < 2:
        errs.append(f"thin-options: {len(options)} considered option(s); MADR needs at least two")
    outcome = secs.get("decision outcome", "")
    chosen = re.search(r'Chosen option:\s*"([^"]+)"', outcome)
    if not chosen or chosen.group(1).strip() not in options:
        errs.append("bad-outcome: 'Chosen option: \"…\"' must name one of the considered options")
    sub = subsections(outcome)
    cons = sub.get("consequences", "")
    if "Good, because" not in cons or "Bad, because" not in cons:
        errs.append("one-sided: consequences need at least one 'Good, because' and one 'Bad, because'")
    if not sub.get("confirmation", "").strip():
        errs.append("missing-section: confirmation (how compliance is checked)")
    pros = subsections(secs.get("pros and cons of the options", ""))
    for opt in options:
        block = pros.get(opt.lower(), "")
        if "Good, because" not in block or "Bad, because" not in block:
            errs.append(f"thin-options: option {opt!r} has no pros and cons")
    return errs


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
