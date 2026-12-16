"""Helpers several test modules share: git in a fixture repo, finding codes, a chore task record and closeout,
and a run of a script against a fake `gh` that answers with a pull request."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# A fake `gh` answers a team read (gh api /orgs/<org>/teams/<team>/members) from the repo's test policy.json
# (fake_gh_teams.py): these lead a fake's sh or Python script.
_TEAMS = ROOT / "tests" / "fake_gh_teams.py"
GH_TEAMS_SH = f'case "$*" in *orgs/*/teams/*/members*) exec "{sys.executable}" "{_TEAMS}" "$@";; esac\n'
GH_TEAMS_PY = (f"import os as _os, sys as _sys\nif any('/teams/' in _a for _a in _sys.argv[1:]):\n"
               f"    _os.execv({sys.executable!r}, [{sys.executable!r}, {str(_TEAMS)!r}, *_sys.argv[1:]])\n")


def independence() -> dict:
    """The contract's independence block as the setup renders it into policy.json."""
    sys.path.insert(0, str(ROOT))
    from prayog import manifest as pm
    ind = pm.contract()["independence"]
    return {k: ind[k] for k in ("merge_commits", "merge_exempt_committers", "merge_exempt_requires")}


def authors(pr: dict, cfg: dict | None = None) -> set[str]:
    """The change's authors (policy.authors) of a pull request in the file shape (prayog/facts/pr.py)."""
    from prayog.facts import pr as pr_facts
    from prayog.rules import policy
    return policy.authors(cfg or independence(), pr_facts.to_facts(pr))


def github_merge(commit: dict) -> bool:
    """policy.github_merge for one commit in the file shape."""
    from prayog.facts import pr as pr_facts
    from prayog.rules import policy
    return policy.github_merge(independence(), pr_facts.to_facts({"commits": [commit]}).commits[0])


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


def fake_gh(tmp: Path, script: str) -> dict:
    """An environment whose `gh` is a Python script (argv in sys.argv[1:])."""
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    gh = bin_dir / "gh"
    gh.write_text(f"#!{sys.executable}\n{GH_TEAMS_PY}import json, sys\nargs = sys.argv[1:]\n{script}\n", encoding="utf-8")
    gh.chmod(0o755)
    return {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}


def fake_gh_run(tmp: Path, pr: dict, rc: int, *args: str, command: str = "attest") -> subprocess.CompletedProcess:
    """Run a script with a fake `gh` on PATH that prints `pr` as JSON (or fails with rc)."""
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    # prayog attest reads the pull request through GraphQL: the same facts in the API's shape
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
    gh.write_text(f"#!/bin/sh\n{GH_TEAMS_SH}[ {rc} -eq 0 ] || exit {rc}\ncat '{bin_dir / 'pr.json'}'\n")
    gh.chmod(0o755)
    env = os.environ | {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), command, *args], capture_output=True, text=True,
                          env=env)



# The one documented question: the chat body of references/question-message.md § Body, every placeholder filled
# with neutral text. A placeholder this table does not know fails the test that fills it (the doc and the parser
# stay one shape, #185).
BODY_FILL = {
    "id": "1", "short title": "How a refusal is worded", "r": "1", "i": "1", "k": "1",
    "the question, one line": "How should a refused request be worded for the person who made it?",
    "scenario: who, what happens, why the artifact cannot decide alone":
        "a person whose request is refused sees a notice; the draft names no words for it",
    "one short paragraph the next artifact can carry": "The notice names the reason and what the person can do next.",
    "A|B|C": "A",
    "why this option and not the others — two sentences max":
        "it tells the person what to do next and keeps the wording a product decision",
    "where": "the draft", "kind": "scope", "owner": "the product manager",
}
BODY_ROWS = (("the notice names the reason and the next step", "the person knows what to do", "longer text"),
             ("the notice names only the refusal", "short", "the person retries blind"),
             ("no notice; the request disappears", "nothing to word", "the person thinks it worked"))
BODY_FACTS = ("a refused request shows a notice", "people retry after a refusal")


def documented_body() -> str:
    """The chat body template from question-message.md with every placeholder filled."""
    import re
    text = (ROOT / "references" / "question-message.md").read_text(encoding="utf-8")
    body = re.search(r"^## Body\n.*?```markdown\n(.*?)```", text, re.S | re.M).group(1)
    rows, facts = iter(BODY_ROWS), iter(BODY_FACTS)
    out = []
    for line in body.splitlines():
        if line.startswith("| **"):
            cells = next(rows)
            line = re.sub(r"\{what happens\} \| \{one line\} \| \{one line\}", " | ".join(cells), line)
        line = re.sub(r"\{fact\}", lambda _m: next(facts), line)
        for k, v in BODY_FILL.items():
            line = line.replace("{" + k + "}", v)
        left = re.findall(r"\{[^}]*\}", line)
        if left:
            raise AssertionError(f"question-message.md § Body has a placeholder no test fills: {left}")
        out.append(line)
    return "\n".join(out) + "\n"
