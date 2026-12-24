#!/usr/bin/env python3
"""This session: who steers it, who the person is, who acts, and whether it reads the forge (docs/governor.md).

Usage: prayog session [--repo DIR] [--model ID] [--json]

- mode: attended (PRAYOG_GOVERNOR unset: a person steers in chat) or governed
  (PRAYOG_GOVERNOR=<name>: a governor launched the run; nobody steers it).
- person: governed, PRAYOG_ON_BEHALF_OF; attended, the session's GitHub login, else git user.name.
- actor: what `prayog stamp` writes.
- forge: gh, or none (a governed run without PRAYOG_FORGE=gh); with none, every forge
  read prints NOT CHECKED HERE and the governor checks it.

Exit 0, or 1 when the session cannot stamp its work (it names what is missing). Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

from prayog import session
from prayog.commands import stamp
from prayog.facts import forge

SCHEMA_VERSION = 1


def describe(repo: Path, model: str | None = None) -> dict:
    who, source = session.person(repo)
    st, problem = stamp.identity(repo, model)
    return {"schema_version": SCHEMA_VERSION, "mode": session.mode(), "governor": session.governor() or None,
            "person": who or None, "person_from": source or None, "stamp": st or None,
            "forge": session.forge(), "forge_unread": forge.unread() or None,
            "problems": session.problems() or ([problem] if problem else [])}


def main(argv: list[str]) -> int:
    argv = argv[1:]  # argv[0] is the program name
    repo = Path(argv[argv.index("--repo") + 1]).resolve() if "--repo" in argv else Path(".").resolve()
    d = describe(repo, argv[argv.index("--model") + 1] if "--model" in argv else None)
    if "--json" in argv:
        print(json.dumps(d, indent=2))
    else:
        print(f"mode:    {d['mode']}" + (f" ({d['governor']})" if d["governor"] else ""))
        print(f"person:  {d['person'] or 'unknown'}" + (f"  (from {d['person_from']})" if d["person_from"] else ""))
        if d["stamp"]:
            print("stamp:   " + ", ".join(f"{k}: {v}" for k, v in d["stamp"].items()))
        print(f"forge:   {d['forge']}" + (f" — {d['forge_unread']}" if d["forge_unread"] else ""))
        for p in d["problems"]:
            print(f"MISSING  {p}")
    return 1 if d["problems"] else 0
