#!/usr/bin/env python3
"""prayog reads nothing of the setup's own and names no setup tool: its lanes read the meta repo's
.prayog/programme.json (the facts the setup wrote) and the delivery file (docs/setup-interface.md), and its texts
say "the setup".

Scans what prayog runs and says (prayog/, bin/, tools/, skills/, references/, profiles/, docs/, README.md,
workflow.yaml, delivery-contract.yaml; not tests, evals or the changelog, which record history) for a reference to
a setup configuration file (`governance-*.yaml`, `harness-<org>.yaml`, `setup-<org>.yaml`, `GovernanceConfig`) or a
setup tool by name (`launchpad`).
Usage: prove_setup_files.py [root]   (root defaults to the skills repo)
Exit 0 when clean, 1 otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SCOPE = ("prayog", "bin", "tools", "skills", "references", "profiles", "docs", "README.md", "workflow.yaml",
         "delivery-contract.yaml")
SETUP_FILE = re.compile(r"\b(?:governance|harness|setup)-(?:\*|<[^>]*>|\{[^}]*\}|[a-z0-9][\w.-]*?)\.ya?ml\b|\bGovernanceConfig\b")
SETUP_TOOL = re.compile(r"\blaunchpad\b", re.I)
SELF = Path(__file__).resolve()


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else SELF.parent.parent
    hits = []
    for top in SCOPE:
        base = root / top
        for p in sorted([base] if base.is_file() else base.rglob("*") if base.is_dir() else []):
            if not p.is_file() or "__pycache__" in p.parts or p.resolve() == SELF:
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for n, line in enumerate(text.splitlines(), 1):
                for m in SETUP_FILE.finditer(line):
                    hits.append(f"{p.relative_to(root)}:{n}: {m.group(0)!r} is the setup's own file — read "
                                f".prayog/programme.json or the delivery file (docs/setup-interface.md)")
                for m in SETUP_TOOL.finditer(line):
                    hits.append(f"{p.relative_to(root)}:{n}: {m.group(0)!r} names a setup tool — say \"the setup\"")
    if hits:
        print("FAIL  prayog reads no setup configuration file and names no setup tool")
        for h in hits:
            print(f"      {h}")
        return 1
    print("PASS  prayog reads no setup configuration file and names no setup tool")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
