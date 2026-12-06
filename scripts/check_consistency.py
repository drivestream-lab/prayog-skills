#!/usr/bin/env python3
"""prayog-skills consistency: a v3 pin carries only skills/{name}/ plus the forge
skills the contract's forge_actions name, and no frozen v0.5.6 lanes.

Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
SKILLS_DIR = ROOT / "skills"


def check_v3_clean_tree() -> list[str]:
    """sdd-delivery/v3 carries only skills/{name}/ plus forge helpers."""
    errors: list[str] = []
    for banned in ("requirements", "development", "engg-reviews"):
        if (SKILLS_DIR / banned).is_dir():
            errors.append(f"  v3 pin must not carry skills/{banned}/")
    forge = SKILLS_DIR / "forge"
    lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
    allowed_forge = {a.replace("_", "-") for a in lock.get("forge_actions") or []}
    if forge.is_dir():
        found = {p.name for p in forge.iterdir() if p.is_dir()}
        extra = found - allowed_forge
        missing = allowed_forge - found
        for name in sorted(extra):
            errors.append(f"  skills/forge/{name}/ is not on the v3 pin")
        for name in sorted(missing):
            errors.append(f"  missing skills/forge/{name}/")
    v2_names = {
        "prd-think",
        "prd-quality",
        "validate-requirements",
        "spec-draft",
        "pre-implement",
        "loop-spec",
        "ground-spec",
        "learning-extract",
        "create-board-tickets",
        "purge-initiative-artifacts-app",
        "purge-initiative-artifacts-meta",
    }
    for path in sorted((ROOT / "profiles").glob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        for name in sorted(v2_names):
            if re.search(rf"^- {re.escape(name)}$", text, re.M):
                errors.append(f"  {path.name} still lists {name}")
        listed = re.findall(r"(?m)^  - ([a-z][a-z0-9-]{0,39})$", text)
        for name in listed:
            flat = SKILLS_DIR / name / "SKILL.md"
            forge_md = SKILLS_DIR / "forge" / name / "SKILL.md"
            if not flat.is_file() and not forge_md.is_file():
                errors.append(f"  {path.name} lists {name} but skills/{name}/ is missing")
    return errors


def main() -> int:
    errors = check_v3_clean_tree()
    if errors:
        print("prayog-skills consistency check FAILED\n")
        print("[FAIL] v3 clean tree (no frozen v0.5.6 lanes)")
        for item in errors:
            print(item)
        return 1
    print("prayog-skills consistency check passed (v3 clean tree).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
