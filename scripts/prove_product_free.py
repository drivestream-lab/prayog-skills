#!/usr/bin/env python3
"""Skill prompts describe the lane, never a product.

Scans skills/**/SKILL.md, skills/**/references/*.md and references/*.md
(not evals, fixtures or CHANGELOG) for:
  - any term in tests/product-terms.txt (whole word, case-insensitive)
  - any term in tests/walk-flavour-terms.txt: scenario terms from walks that a
    prompt must not hardcode (examples are built from the initiative itself)
  - any term in tests/tech-terms.txt in a skill prompt (not skills/forge/) or a
    lane reference: the stack comes from the repo's profile and build manifest,
    forge commands from references/forge-reads.md
  - a real initiative id (INIT-<PROG>-<nnn>) other than the placeholder
    programme XXX (INIT-XXX-001 …) or an elided id (INIT-…)
Vendored community files (skills/community/registry.yaml `files`) are
verbatim upstream text, pinned by blob id in prove_community.py; the prompt
scans skip them. A wrapper's own SKILL.md is scanned like any skill.
And it scans everything the repo ships (docs, changelog, scripts, tests,
fixtures, evals) for tests/programme-terms.txt: our own throwaway test
programmes never appear in what we ship.
Usage: prove_product_free.py [root]   (root defaults to the skills repo)
Exit 0 when clean, 1 otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

INIT = re.compile(r"\bINIT-([A-Z][A-Z0-9]*)-\d{3}\b")


def prompt_files(root: Path) -> list[Path]:
    from prove_community import vendored_paths

    vendored = vendored_paths(root)
    out = []
    for p in sorted(root.glob("skills/**/*.md")):
        if "evals" in p.parts or p in vendored:
            continue
        if p.name == "SKILL.md" or "references" in p.parts:
            out.append(p)
    out += sorted((root / "references").glob("*.md"))
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    tests = Path(__file__).resolve().parent.parent / "tests"

    def terms_of(name: str) -> re.Pattern:
        terms = [t.strip() for t in (tests / name).read_text(encoding="utf-8").splitlines()
                 if t.strip() and not t.startswith("#")]
        return re.compile(r"(?<!\w)(" + "|".join(re.escape(t) for t in terms) + r")(?!\w)", re.I)

    pattern = terms_of("product-terms.txt")
    flavour = terms_of("walk-flavour-terms.txt")
    tech = terms_of("tech-terms.txt")
    lane_refs = {"prompt-architecture.md", "manifest-core.md", "question-message.md"}
    hits = []
    for p in prompt_files(root):
        rel = p.relative_to(root).parts
        stack_free = (rel[0] == "skills" and "forge" not in rel) or p.name in lane_refs
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for m in pattern.finditer(line):
                hits.append(f"{p.relative_to(root)}:{n}: product term {m.group(0)!r}")
            for m in flavour.finditer(line):
                hits.append(f"{p.relative_to(root)}:{n}: hardcoded walk example {m.group(0)!r} "
                            f"(state the rule; build examples from the initiative)")
            for m in tech.finditer(line) if stack_free else ():
                hits.append(f"{p.relative_to(root)}:{n}: stack or forge name {m.group(0)!r} "
                            f"(read the stack from the repo; forge commands live in references/forge-reads.md)")
            for m in INIT.finditer(line):
                if m.group(1) != "XXX":
                    hits.append(f"{p.relative_to(root)}:{n}: real initiative id {m.group(0)!r} (use INIT-XXX-nnn)")
    programmes = terms_of("programme-terms.txt")
    lists = {"tests/programme-terms.txt", "tests/product-terms.txt"}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if (not p.is_file() or rel.parts[0] in {".git", ".venv"} or "__pycache__" in rel.parts
                or rel.as_posix() in lists):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for m in programmes.finditer(line):
                hits.append(f"{rel}:{n}: test programme name {m.group(0)!r} (use fx-meta / fx-api / fx-web)")
    if hits:
        print("FAIL  skill prompts are product-free; shipped files name no test programme")
        for h in hits:
            print(f"      {h}")
        return 1
    print("PASS  skill prompts are product-free; shipped files name no test programme")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
