"""The tests' answer to `gh api --paginate /orgs/<org>/teams/<team>/members --jq .[].login`, offline.

A test's policy.json (in the working directory gh runs in, the repo) lists each team's people beside the team
(`deciders` next to `decider_team`, `verifiers` next to `verifiers_team`); this prints them, one login a line,
as the forge would. A team the file does not list fails as the forge does (HTTP 404). The scripts under test
ignore those lists: they read the team through gh, as in a programme.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def team_members(pol: dict, team: str) -> list[str] | None:
    entries = [*pol.get("guarded_paths", []), *(pol.get("gates") or {}).values(),
               *[k for g in (pol.get("gates") or {}).values() for k in (g.get("kinds") or {}).values()]]
    for e in entries:
        if e.get("decider_team") == team:
            return list(e.get("deciders") or [])
    if pol.get("verifiers_team") == team:
        return list(pol.get("verifiers") or [])
    return None


def main(argv: list[str]) -> int:
    path = next((a for a in argv if re.fullmatch(r"/?orgs/[^/]+/teams/[^/]+/members", a)), "")
    team = path.rstrip("/").split("/")[-2]
    try:
        pol = json.loads(Path(".github/prayog/policy.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        pol = {}
    got = team_members(pol, team) if team else None
    if got is None:
        print(f"gh: Not Found (HTTP 404) {path}", file=sys.stderr)
        return 1
    print("\n".join(got))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
