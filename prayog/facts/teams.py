"""Who is in a programme team, read live through the user's forge session.

policy.json names each gate's, guarded path's and the verifiers' team, never its people: they are added to
the teams by hand in the forge. The skills' scripts check a signer or a reviewer the way the policy checks do,
so they read the same teams (`gh api`); a team they cannot read refuses (TeamsUnreadable), never guesses.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from prayog.rules.policy import fill_teams

FIX = "run `gh auth refresh -s read:org` (the session must read the org's teams), then re-run"


class TeamsUnreadable(Exception):
    """A team policy.json names cannot be read; the message names the fix."""


def members(org: str, team: str, cwd: Path) -> list[str]:
    if not org:
        raise TeamsUnreadable(f"policy.json names the team {team} but no org — re-apply the programme setup to "
                              f"the repo, then re-run")
    r = subprocess.run(["gh", "api", "--paginate", f"/orgs/{org}/teams/{team}/members", "--jq", ".[].login"],
                       cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        why = (r.stderr.strip().splitlines() or [f"gh exited {r.returncode}"])[-1]
        raise TeamsUnreadable(f"cannot read the team {org}/{team} ({why}) — {FIX}")
    return r.stdout.split()


def filled(pol: dict, cwd: Path) -> dict:
    """pol with every decider list and the verifiers read from their teams (each team read once)."""
    seen: dict[str, list[str]] = {}

    def read(team: str) -> list[str]:
        if team not in seen:
            seen[team] = members(str(pol.get("org") or ""), team, cwd)
        return seen[team]

    fill_teams(pol, read)
    return pol
