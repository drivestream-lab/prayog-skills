#!/usr/bin/env python3
"""docs/skill-provenance.yaml names every skill's job and the open craft it adopts (id, version, url)."""

from __future__ import annotations

import sys
from pathlib import Path

from prove_contract import EXPECTED_SKILLS, load_yaml

ROOT = Path(__file__).resolve().parent.parent
MAPPING = ROOT / "docs" / "skill-provenance.yaml"


def prove_mapping(errors: list[str]) -> None:
    if not MAPPING.is_file():
        errors.append(f"missing {MAPPING.relative_to(ROOT)}")
        return
    skills = load_yaml(MAPPING).get("skills") or {}
    if set(skills) != EXPECTED_SKILLS:
        errors.append(f"provenance skills mismatch extra={sorted(set(skills) - EXPECTED_SKILLS)} "
                      f"missing={sorted(EXPECTED_SKILLS - set(skills))}")
    for name, entry in skills.items():
        if not isinstance(entry, dict) or not str(entry.get("job") or "").strip():
            errors.append(f"provenance {name}: names no job")
            continue
        if set(entry) - {"job", "craft"}:
            errors.append(f"provenance {name}: only job and craft ({sorted(set(entry) - {'job', 'craft'})})")
        for c in entry.get("craft") or []:
            if not all(str((c or {}).get(k) or "").strip() for k in ("id", "version", "url")):
                errors.append(f"provenance {name}: craft {c!r} needs id, version and url")


def main() -> int:
    errors: list[str] = []
    prove_mapping(errors)
    if errors:
        print("FAIL  skill provenance")
        for item in errors:
            print(f"  {item}")
        return 1
    print("PASS  docs/skill-provenance.yaml names every skill's job and adopted craft")
    return 0


if __name__ == "__main__":
    sys.exit(main())
