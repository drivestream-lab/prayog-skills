"""Who is in a programme team, read live through the session's forge (`gh api`).

policy.json names each gate's, guarded path's and the verifiers' team, never its people: they are added to
the teams by hand in the forge. A command reads a team only to judge a person (a declared agent is judged from
policy.json alone) and only the teams it needs. A team it cannot read is TeamsUnreadable: the command says the
membership is not checked here and never guesses it; the policy checks read the same teams on the forge.
"""

from __future__ import annotations

from pathlib import Path

from prayog.facts import forge
from prayog.rules.policy import fill_teams

FIX = "run `gh auth refresh -s read:org` (the session must read the org's teams), then re-run"


class TeamsUnreadable(Exception):
    """A team policy.json names cannot be read; the message names the fix."""


def members(org: str, team: str, cwd: Path) -> list[str]:
    if not org:
        raise TeamsUnreadable(f"policy.json names the team {team} but no org — re-apply the programme setup to "
                              f"the repo, then re-run")
    if forge.unread():
        raise TeamsUnreadable(f"cannot read the team {org}/{team}: {forge.unread()}")
    r = forge.gh("api", "--paginate", f"/orgs/{org}/teams/{team}/members", "--jq", ".[].login", cwd=cwd)
    if r is None:
        raise TeamsUnreadable(f"cannot read the team {org}/{team} (gh is not installed) — install gh, then re-run")
    if r.returncode != 0:
        why = (r.stderr.strip().splitlines() or [f"gh exited {r.returncode}"])[-1]
        raise TeamsUnreadable(f"cannot read the team {org}/{team} ({why}) — {FIX}")
    return r.stdout.split()


def filled(pol: dict, cwd: Path, gates: list[str] | None = None, verifiers: bool = True,
           guarded: bool = True) -> dict:
    """pol with the chosen decider lists and the verifiers read from their teams (policy.fill_teams; each team
    read once)."""
    seen: dict[str, list[str]] = {}

    def read(team: str) -> list[str]:
        if team not in seen:
            seen[team] = members(str(pol.get("org") or ""), team, cwd)
        return seen[team]

    fill_teams(pol, read, gates, verifiers, guarded)
    return pol


def for_signers(pol: dict, cwd: Path, gate: str, logins: list[str]) -> tuple[dict, str]:
    """(pol with the gate's deciders read, what was not checked here). Only a person needs the team: a declared
    agent is judged from policy.json alone, so nothing is read for one. When the team cannot be read, each
    person stands in for its member, so every other rule still judges them, and the membership is named as not
    checked here (the policy checks read it on the forge)."""
    people = sorted({x for x in logins if x and x not in (pol.get("agents") or [])})
    if not people:
        return pol, ""
    try:
        return filled(pol, cwd, gates=[gate], verifiers=False, guarded=False), ""
    except TeamsUnreadable as e:
        rule = (pol.get("gates") or {}).get(gate) or {}
        for entry in [rule, *(rule.get("kinds") or {}).values()]:
            if entry.get("decider_team"):
                entry["deciders"] = people
        return pol, f"{', '.join(people)} in the {gate} deciders' team: {e}"
