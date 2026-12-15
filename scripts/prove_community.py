#!/usr/bin/env python3
"""Curated community skills match their provenance record.

Reads skills/community/registry.yaml (policy: docs/community-skills.md) and
checks, for every entry:
  - the upstream license is on license_allow and the pin is a full commit sha
  - every vendored file exists and is byte-for-byte the upstream blob
    (git blob id), and an upstream LICENSE file travels with the skill
  - the folder has one SKILL.md whose frontmatter name is the folder name,
    and no other SKILL.md below it (a mount finds skills by name)
  - the name is unique across skills/ (launchpad mounts by name)
  - a wrapper's SKILL.md is ours (not a vendored file); review.gate_neutral
    is true; status is active or deprecated
And that every folder under skills/community/ has an entry.
Usage: prove_community.py [root]   Exit 0 when clean, 1 otherwise.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("FAIL  PyYAML is required for prove_community.py")
    sys.exit(1)

SHA = re.compile(r"^[0-9a-f]{40}$")
MODES = {"vendor", "wrapper"}
STATUSES = {"active", "deprecated"}


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def frontmatter_name(text: str) -> str:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ""
    meta = yaml.safe_load(m.group(1)) or {}
    return str(meta.get("name") or "")


def vendored_paths(root: Path) -> set[Path]:
    """Every vendored file the registry records (verbatim third-party text)."""
    reg = root / "skills" / "community" / "registry.yaml"
    if not reg.is_file():
        return set()
    data = yaml.safe_load(reg.read_text(encoding="utf-8")) or {}
    out = set()
    for entry in data.get("skills") or []:
        for local in (entry.get("files") or {}):
            out.add(root / "skills" / "community" / str(entry.get("name")) / local)
    return out


def prove(root: Path) -> list[str]:
    errors: list[str] = []
    base = root / "skills" / "community"
    reg_path = base / "registry.yaml"
    if not reg_path.is_file():
        return ["skills/community/registry.yaml missing"]
    reg = yaml.safe_load(reg_path.read_text(encoding="utf-8")) or {}
    allow = set(reg.get("license_allow") or [])
    entries = reg.get("skills") or []
    names = [str(e.get("name") or "") for e in entries]
    other = {p.parent.name for p in (root / "skills").rglob("SKILL.md") if base not in p.parents}
    for name in names:
        if names.count(name) > 1:
            errors.append(f"{name}: listed more than once")
        if name in other:
            errors.append(f"{name}: a skill outside skills/community/ has the same name")
    folders = {p.name for p in base.iterdir() if p.is_dir()}
    for folder in sorted(folders - set(names)):
        errors.append(f"skills/community/{folder}/ has no registry entry")
    contract = root / "delivery-contract.yaml"
    if contract.is_file():  # a lane's support skills are curated entries still in force
        active = {str(e.get("name") or "") for e in entries if e.get("status") == "active"}
        lanes = (yaml.safe_load(contract.read_text(encoding="utf-8")) or {}).get("lanes") or {}
        for lane, spec in sorted(lanes.items()):
            for name in (spec or {}).get("support") or []:
                if name not in active:
                    errors.append(f"lanes.{lane}.support: {name} is not an active registry entry")

    for e in entries:
        name = str(e.get("name") or "")
        where = f"{name}"
        folder = base / name
        up = e.get("upstream") or {}
        if e.get("mode") not in MODES:
            errors.append(f"{where}: mode must be one of {sorted(MODES)}")
        if e.get("status") not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        for key in ("repo", "tag", "commit", "license", "url"):
            if not up.get(key):
                errors.append(f"{where}: upstream.{key} missing")
        if up.get("license") and up["license"] not in allow:
            errors.append(f"{where}: license {up['license']} is not on license_allow")
        if up.get("commit") and not SHA.match(str(up["commit"])):
            errors.append(f"{where}: upstream.commit must be a full 40-character sha")
        review = e.get("review") or {}
        if review.get("gate_neutral") is not True:
            errors.append(f"{where}: review.gate_neutral must be true (a community skill never acts on a gate)")
        for key in ("reviewed", "by", "notes"):
            if not review.get(key):
                errors.append(f"{where}: review.{key} missing")
        files = e.get("files") or {}
        blobs = e.get("blobs") or {}
        if set(files) != set(blobs):
            errors.append(f"{where}: files and blobs name different paths")
        if not any(Path(str(p)).name == "LICENSE" for p in files):
            errors.append(f"{where}: the upstream LICENSE file must be vendored with the skill")
        for local, expected in blobs.items():
            path = folder / local
            if not path.is_file():
                errors.append(f"{where}: vendored file {local} missing")
                continue
            got = blob_id(path.read_bytes())
            if got != str(expected):
                errors.append(f"{where}: {local} differs from upstream blob {expected} (got {got}); "
                              "re-vendor at a reviewed commit, never edit a vendored file")
        if not folder.is_dir():
            errors.append(f"{where}: skills/community/{name}/ missing")
            continue
        skill_md = folder / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{where}: SKILL.md missing")
        elif frontmatter_name(skill_md.read_text(encoding="utf-8")) != name:
            errors.append(f"{where}: SKILL.md frontmatter name must be {name!r}")
        nested = [p for p in folder.rglob("SKILL.md") if p != skill_md]
        for p in nested:
            errors.append(f"{where}: nested {p.relative_to(root)}; rename vendored skill files so a mount finds one skill")
        if e.get("mode") == "wrapper" and "SKILL.md" in files:
            errors.append(f"{where}: a wrapper's SKILL.md is ours; vendor upstream files under upstream/")
        if e.get("mode") == "vendor" and "SKILL.md" not in files:
            errors.append(f"{where}: a vendored skill's SKILL.md must be the upstream file")
    return errors


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors = prove(root)
    if errors:
        print("FAIL  curated community skills match their provenance record")
        for err in errors:
            print(f"      {err}")
        return 1
    print("PASS  curated community skills match their provenance record")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
