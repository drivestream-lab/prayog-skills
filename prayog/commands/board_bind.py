#!/usr/bin/env python3
"""The programme board's binding (number and url) for /sync-board, from programme.json or the forge.

Usage: prayog board-bind [--repo DIR] [--json]

The setup records the board in the meta repo's `.prayog/programme.json` (`board`). When it carries the
board's number and url, those are the binding. When it carries only the name (a setup that created the
Project by name and wrote nothing back), the board is looked up by that name among the programme org's
Projects (`gh project list --owner <org>`), read-only: exactly one Project with that title binds; none or
several is unbound, naming which. Nothing is written.

Prints `BOUND  #<number> <url>` (JSON: {schema_version, bound, number, url, name, source, problem}).
Exit 0 when bound, 1 when unbound (`unbound-board`: the stop names it), 4 when the forge cannot be read
(NOT CHECKED HERE). Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

from prayog import manifest as pm

SCHEMA_VERSION = 1


def bind(repo: Path) -> dict:
    """{bound, number, url, name, source: programme.json | forge, problem, unread}."""
    meta = pm.programme_meta(repo.resolve())
    prog = pm.programme(meta)
    board = prog.get("board") or {}
    name, number, url = str(board.get("name") or ""), board.get("number"), str(board.get("url") or "")
    out = {"bound": False, "number": None, "url": None, "name": name or None, "source": None, "problem": "",
           "unread": ""}
    if not prog:
        return out | {"problem": "unbound-board: no .prayog/programme.json beside this repo — the setup writes it"}
    if number and url:
        return out | {"bound": True, "number": int(number), "url": url, "source": "programme.json"}
    if not name:
        return out | {"problem": "unbound-board: programme.json names no board (board.name, or number and url) — "
                                 "the setup binds it"}
    from prayog.facts import forge
    org = str(prog.get("org") or "")
    if forge.unread():
        return out | {"unread": f"the board {name!r} by name among {org}'s Projects: {forge.unread()}"}
    r = forge.gh("project", "list", "--owner", org, "--format", "json", "--limit", "200", cwd=repo, timeout=30)
    try:
        projects = (json.loads(r.stdout) or {}).get("projects") if r is not None and r.returncode == 0 else None
    except ValueError:
        projects = None
    if projects is None:
        return out | {"unread": f"the board {name!r} by name among {org}'s Projects: gh could not list them "
                                f"(gh auth with the project scope, the network)"}
    hits = [p for p in projects if str(p.get("title") or "") == name and not p.get("closed")]
    if len(hits) != 1:
        found = ", ".join(f"#{p.get('number')}" for p in hits)
        return out | {"problem": f"unbound-board: {len(hits)} open Projects of {org} are titled {name!r}"
                                 f"{' (' + found + ')' if found else ''} — the setup binds exactly one (or writes its "
                                 f"number and url into programme.json)"}
    return out | {"bound": True, "number": int(hits[0]["number"]), "url": str(hits[0].get("url") or ""),
                  "source": "forge"}


def main(argv: list[str]) -> int:
    args = argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 2
    repo = Path(args[args.index("--repo") + 1]).resolve() if "--repo" in args else Path(".").resolve()
    b = bind(repo)
    if "--json" in args:
        print(json.dumps({"schema_version": SCHEMA_VERSION, **b}, indent=2))
    elif b["unread"]:
        print(pm.unchecked_line(b["unread"]))
    elif b["bound"]:
        print(f"BOUND  #{b['number']} {b['url']}  (from {b['source']})")
    else:
        print(f"FAIL  {b['problem']}")
    return pm.UNCHECKED_EXIT if b["unread"] else 0 if b["bound"] else 1
