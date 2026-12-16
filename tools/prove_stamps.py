#!/usr/bin/env python3
"""Skill stamps must name the release a skill last changed in.

Rule (guide: "A skill bump canaries new items only"):
- skill-version == the latest v3 tag in which skills/{name}/ changed
  (SKILL.md or references/), and
- if skills/{name}/ differs from the latest tag in this tree, the stamp must be
  newer than that tag (the unreleased next version).

Needs git history; prints SKIP and exits 0 without it (shallow CI clone).
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAMP = re.compile(r"\|\s*skill-version\s*\|\s*([0-9][^\s|]*)\s*\|")
TAG = re.compile(r"^v3\.0\.0-rc\.\d+(?:\.\d+)?$")


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True
    ).stdout


def rc(version: str) -> tuple[int, int]:
    """An rc's order: rc.9 < rc.9.1 < rc.10 (a lane release, rc.N.M, sits between rc.N and rc.N+1)."""
    m = re.match(r"^3\.0\.0-rc\.(\d+)(?:\.(\d+))?$", version)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (-1, -1)


def normalise(text: str) -> str:
    """The stamp value is metadata about the change, not the change."""
    return STAMP.sub("| skill-version | X |", text)


def behaviour_tree(ref: str | None, rel: str) -> str:
    """SKILL.md + references/ content at ref (None = working tree), stamp ignored."""
    parts = []
    if ref is None:
        base = ROOT / rel
        for p in sorted(base.rglob("*")):
            if p.is_file():
                parts.append(f"{p.relative_to(base)}\0{normalise(p.read_text(encoding='utf-8', errors='replace'))}")
        return "\n".join(sorted(parts))
    try:
        listing = git("ls-tree", "-r", "--name-only", f"{ref}:{rel}")
    except subprocess.CalledProcessError:
        return ""
    for path in listing.splitlines():
        parts.append(f"{path}\0{normalise(git('show', f'{ref}:{rel}/{path}'))}")
    return "\n".join(sorted(parts))


def skill_dirs() -> list[str]:
    out = []
    for skill_md in sorted((ROOT / "skills").rglob("SKILL.md")):
        out.append(str(skill_md.parent.relative_to(ROOT)))
    return out


def main() -> int:
    try:
        tags = sorted(
            (t for t in git("tag", "--list", "v3.0.0-rc.*").split() if TAG.match(t)),
            key=lambda t: rc(t[1:]),
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("SKIP  stamps: no git history")
        return 0
    if not tags:
        print("SKIP  stamps: no v3 tags")
        return 0
    latest = tags[-1]
    errors: list[str] = []
    for rel in skill_dirs():
        text = (ROOT / rel / "SKILL.md").read_text(encoding="utf-8")
        m = STAMP.search(text)
        if not m:
            continue  # forge helpers carry no stamp table
        stamp = m.group(1)
        last, prev = None, None
        for t in tags:
            cur = behaviour_tree(t, rel)
            if cur and cur != prev:
                last = t
            prev = cur
        dirty = behaviour_tree(None, rel) != behaviour_tree(latest, rel)
        name = rel.split("/")[-1]
        if dirty:
            if rc(stamp) <= rc(latest[1:]):
                errors.append(f"{name}: changed since {latest} but stamps {stamp}; bump to the next rc")
        elif last and stamp != last[1:]:
            errors.append(f"{name}: last changed in {last} but stamps {stamp}")
    if errors:
        print("FAIL  skill stamps name the release that last changed the skill")
        for e in errors:
            print(f"      {e}")
        return 1
    print("PASS  skill stamps name the release that last changed the skill")
    return 0


if __name__ == "__main__":
    sys.exit(main())
