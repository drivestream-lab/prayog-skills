"""The skills' scripts read who is in a team live, through gh, and refuse when they cannot (prayog/facts/teams.py)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from prayog.commands import attest
from prayog.facts import teams


def _gh(tmp: Path, monkeypatch, body: str) -> None:
    """A gh on PATH that runs `body` (sh) for every call."""
    bin_dir = tmp / "bin"
    bin_dir.mkdir()
    (bin_dir / "gh").write_text(f"#!/bin/sh\n{body}\n")
    (bin_dir / "gh").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")


def _repo(tmp: Path, pol: dict) -> Path:
    (tmp / "repo" / ".github" / "prayog").mkdir(parents=True)
    (tmp / "repo" / ".github" / "prayog" / "policy.json").write_text(json.dumps(pol))
    return tmp / "repo"


POLICY = {"org": "fx-org", "agents": [], "gates": {"spec": {"decider_team": "fx-design", "attesters": []}},
          "verifiers_team": "fx-qa"}


def test_the_people_come_from_the_team_not_the_file(tmp_path, monkeypatch) -> None:
    _gh(tmp_path, monkeypatch, 'case "$*" in *teams/fx-design/*) printf "ana\\nraj\\n";; *) printf "quinn\\n";; esac')
    pol = teams.filled(json.loads(json.dumps(POLICY)), tmp_path)
    assert pol["gates"]["spec"]["deciders"] == ["ana", "raj"] and pol["verifiers"] == ["quinn"]


def test_a_team_gh_cannot_read_refuses_naming_the_fix(tmp_path, monkeypatch) -> None:
    _gh(tmp_path, monkeypatch, 'echo "gh: Bad credentials (HTTP 401)" >&2; exit 1')
    with pytest.raises(teams.TeamsUnreadable, match=r"fx-org/fx-design \(gh: Bad credentials \(HTTP 401\)\).*read:org"):
        teams.filled(json.loads(json.dumps(POLICY)), tmp_path)
    repo = _repo(tmp_path, POLICY)
    opts = {"--signer": "ana", "--actor-type": "human"}
    why = attest.signer_refusal("spec", "initiative", opts, repo)
    assert why and why.startswith("the spec signers cannot be read: cannot read the team fx-org/fx-design")


def test_a_policy_without_an_org_refuses(tmp_path, monkeypatch) -> None:
    _gh(tmp_path, monkeypatch, 'printf "ana\\n"')
    with pytest.raises(teams.TeamsUnreadable, match="names the team fx-design but no org"):
        teams.filled({k: v for k, v in json.loads(json.dumps(POLICY)).items() if k != "org"}, tmp_path)
