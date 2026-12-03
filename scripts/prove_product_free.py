#!/usr/bin/env python3
"""Skill prompts describe the lane, never a product.

Scans skills/**/SKILL.md, skills/**/references/*.md and references/*.md
(not evals, fixtures or CHANGELOG) for:
  - any term in tests/product-terms.txt (whole word, case-insensitive)
  - a real initiative id (INIT-<PROG>-<nnn>) other than the placeholder
    programme XXX (INIT-XXX-001 …) or an elided id (INIT-…)
Usage: prove_product_free.py [root]   (root defaults to the skills repo)
Exit 0 when clean, 1 otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

INIT = re.compile(r"\bINIT-([A-Z][A-Z0-9]*)-\d{3}\b")


def prompt_files(root: Path) -> list[Path]:
    out = []
    for p in sorted(root.glob("skills/**/*.md")):
        if "evals" in p.parts:
            continue
        if p.name == "SKILL.md" or "references" in p.parts:
            out.append(p)
    out += sorted((root / "references").glob("*.md"))
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    terms_file = Path(__file__).resolve().parent.parent / "tests" / "product-terms.txt"
    terms = [t.strip() for t in terms_file.read_text(encoding="utf-8").splitlines()
             if t.strip() and not t.startswith("#")]
    pattern = re.compile(r"(?<!\w)(" + "|".join(re.escape(t) for t in terms) + r")(?!\w)", re.I)
    hits = []
    for p in prompt_files(root):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for m in pattern.finditer(line):
                hits.append(f"{p.relative_to(root)}:{n}: product term {m.group(0)!r}")
            for m in INIT.finditer(line):
                if m.group(1) != "XXX":
                    hits.append(f"{p.relative_to(root)}:{n}: real initiative id {m.group(0)!r} (use INIT-XXX-nnn)")
    if hits:
        print("FAIL  skill prompts are product-free")
        for h in hits:
            print(f"      {h}")
        return 1
    print("PASS  skill prompts are product-free")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
