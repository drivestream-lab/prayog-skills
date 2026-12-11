"""Helpers several test modules share: git in a fixture repo, finding codes, a chore task record and closeout,
and a run of a script against a fake `gh` that answers with a pull request."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def codes(findings) -> set[str]:
    return {str(f).split(":", 1)[0] for f in findings}


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


CHR = "CHR-API-7"
STAMP = ("---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.8\nkind: chore\nrepo: acme/shop-api\n"
         "role: {role}\nlane: {lane}\nact: {act}\nactor: dev-c\nactor-type: human\nmodel: n/a\n---\n")


def chore_record(task: str, sha: str, files: list[str]) -> str:
    br = f"chore/{CHR}-{task}"
    m = {"task": task, "wave": 1, "flow": "shortcut", "branch": br, "base": "develop", "cases": [], "files": files,
         "commits": [sha], "deviations": [],
         "handoff": {"stage": "build-task", "outcome": "shortcut"}}
    return (STAMP.format(skill="build-task", role="software-engineer", lane="build", act="code")
            + f"\n# Task record — {CHR} {task}\n\n## built\nThe run section in the README.\n\n## cases\nNone "
              f"(a chore: the repo's own tests).\n\n## deviations\nNone.\n\n## manifest\n```json\n"
            + json.dumps(m, indent=2) + "\n```\n")


def chore_closeout() -> str:
    m = {"repo": "shop-api", "wave": 1, "reqs": [],
         "tasks": [{"task": "TSK-W1-01", "pull-request": None, "merged": False,
                    "coded": {"actor": "dev-c", "actor-type": "human"}}],
         "risks": ["none: documentation only"], "learnings": [],
         "handoff": {"stage": "close-wave", "outcome": "shortcut",
                     "forge": {"title": f"chore: {CHR}", "body-from": f"docs/spec/{CHR}/closeout/W1.md",
                               "head_ref": f"chore/{CHR}-TSK-W1-01", "base_ref": "develop",
                               "includable": [f"docs/spec/{CHR}/closeout/W1.md"]}}}
    return (STAMP.format(skill="close-wave", role="tech-lead", lane="integrate", act="close")
            + f"\n# Closeout — {CHR} wave 1 (shortcut)\n\n## requirements-met\nNo requirement (a chore): TSK-W1-01."
              f"\n\n## leftover-risk\n- none: documentation only\n\n## manifest\n```json\n"
            + json.dumps(m, indent=2) + "\n```\n")


def fake_gh_run(tmp: Path, pr: dict, rc: int, *args: str, script: str = "attest.py") -> subprocess.CompletedProcess:
    """Run a script with a fake `gh` on PATH that prints `pr` as JSON (or fails with rc)."""
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    # attest.py reads the pull request through GraphQL: the same facts in the API's shape
    user = lambda a: {"user": {"login": (a or {}).get("login", "")}}  # noqa: E731
    gql = {"headRefOid": pr.get("headRefOid"), "isDraft": pr.get("isDraft"), "author": pr.get("author"),
           "commits": {"nodes": [{"commit": {"oid": c.get("oid"), "parents": {"totalCount": c.get("parents", 1)},
                                              "authors": {"nodes": [user(a) for a in c.get("authors") or []]},
                                              "committer": user(c.get("committer")),
                                              "signature": {"isValid": bool(c.get("github_signed")),
                                                            "wasSignedByGitHub": bool(c.get("github_signed"))}}}
                                 for c in pr.get("commits") or []]}}
    (bin_dir / "pr.json").write_text(json.dumps({"data": {"repository": {"pullRequest": gql}}}))
    gh = bin_dir / "gh"
    gh.write_text(f"#!/bin/sh\n[ {rc} -eq 0 ] || exit {rc}\ncat '{bin_dir / 'pr.json'}'\n")
    gh.chmod(0o755)
    env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], capture_output=True, text=True,
                          env=env)

