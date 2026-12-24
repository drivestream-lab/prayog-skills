#!/usr/bin/env python3
"""The task gate for one task pull request: refusals only (references/gate-script.md).

Usage: prayog gate task REPO ID [--kind KIND] [--ref SHA] [--pr N | --pr-json FILE]

REPO is the service repo root. The task is the pull request's head branch
(`branches.task`, `{kind}/{id}-{task}`). No decider signs this gate: its pull
request needs the approval every ruleset requires (on the forge) and the labels
the repo's task gate level adds (contract `task_gates`, the level from
.github/prayog/policy.json `task_gate`, else the contract default). The
`prayog` check enforces the labels on the forge with the same rule
(prayog/rules/policy.py `labels`); this script is the repo-side check a person,
a walker and prayog check run.

The pull request's facts are read with gh (the open pull request of the
checked-out branch, or --pr N). --pr-json FILE gives the same facts without gh:
the `gh pr view --json number,headRefName,baseRefName,headRefOid,isDraft,
author,labels,commits,files` object plus `labelEvents` (the issue timeline's
labeled / unlabeled events as {event, label, actor, created_at}); each commit
may add `parents` (a count), `committer` ({login, name, email}) and
`github_signed`, which the forge read adds from GraphQL (without them a commit
is never a merge GitHub committed and signed, so its author counts). prayog
check passes the same through the environment: PRAYOG_PR_JSON=FILE or
PRAYOG_PR=N.

Refuses:
  no-task-pr / not-a-task-pr   no pull request, or its head is not this item's task branch
  missing-task-record          docs/spec/{id}/tasks/{task}.md is not at the pull request's head
                               (read at headRefOid: the clone's checkout does not matter)
  unreadable-head              the head commit is not in the clone and the forge read failed
  wrong-flow / wrong-base      the kind builds nothing / the base is not feature/{id}
  draft-pr                     a draft pull request
  missing-label / unattributed-label / label-by-author
                               a label the level requires is missing, no label event names who
                               added it, or an author of the pull request added it (the opener, or a
                               commit's git author or committer, merge commits included except one
                               GitHub committed; never a Co-Authored-By co-author)
  unattributed-commit          a commit with no GitHub author: who added the label cannot be told
                               apart from it (fail closed)
  bad-level                    policy.json names a level the contract does not have
  stale-record                 the task record names a commit that is not on the pull request
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from prayog import manifest as pm
from prayog.facts import forge
from prayog.facts import pr as pr_facts
from prayog.rules import policy
from prayog.rules.papers import task as task_lint

FIELDS = "number,headRefName,baseRefName,headRefOid,isDraft,author,labels,commits,files"


def _gh(repo: Path, *args: str) -> str | None:
    r = forge.gh(*args, cwd=repo)
    return r.stdout if r is not None and r.returncode == 0 else None


def fetch(repo: Path, pr: str | None) -> tuple[dict | None, str]:
    """The pull request's facts from the forge: (facts, why not). gh runs in the live clone (PRAYOG_LIVE_REPO,
    set by main), never in the temporary tree --ref checks out."""
    repo = Path(os.environ.get("PRAYOG_LIVE_REPO") or repo)
    if forge.unread():
        return None, f"cannot read the pull request: {forge.unread()} — or pass --pr-json FILE"
    view = _gh(repo, "pr", "view", *([pr] if pr else []), "--json", FIELDS)
    if not view:
        return None, (f"cannot read pull request {pr}" if pr else "no open pull request for the checked-out branch") + \
            " — open the task PR (/open-pr), or pass --pr N / --pr-json FILE"
    facts = json.loads(view)
    nwo = (_gh(repo, "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner") or "").strip()
    lines = _gh(repo, "api", "--paginate", f"repos/{nwo}/issues/{facts['number']}/timeline", "--jq", ".[]") or ""
    events = []
    for line in lines.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("event") in ("labeled", "unlabeled"):
            events.append({"event": e["event"], "label": (e.get("label") or {}).get("name"),
                           "actor": (e.get("actor") or {}).get("login"), "created_at": e.get("created_at")})
    facts["labelEvents"] = events
    # gh's commits carry no parents, committer or signature; the independence rule needs them (policy.authors)
    gql = pr_facts.graphql_commits(repo, facts["number"])
    for cm in facts.get("commits") or []:
        g = gql.get(cm.get("oid"))
        if g:
            cm["parents"], cm["committer"], cm["github_signed"] = g["parents"], g["committer"], g["github_signed"]
    return facts, ""


def load_facts(repo: Path) -> tuple[dict | None, str]:
    src = os.environ.get("PRAYOG_PR_JSON")
    if src:
        try:
            return json.loads(Path(src).read_text(encoding="utf-8")), ""
        except (OSError, json.JSONDecodeError) as e:
            return None, f"cannot read {src} ({e})"
    return fetch(repo, os.environ.get("PRAYOG_PR"))


def head_text(repo: Path, facts: dict, rel: str) -> tuple[str | None, str]:
    """(text of `rel` at the pull request's head, or None when it is not there; a problem when it cannot be
    read). The head is the PR's headRefOid, never whatever this clone has checked out: the local tree when
    it is that commit (or a plain copy with no git), else git at that commit, else the forge's contents API."""
    head = str(facts.get("headRefOid") or "")
    git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)  # noqa: E731
    local = repo / rel
    if not task_lint._own_checkout(repo) or not head or git("rev-parse", "HEAD").stdout.strip() == head:
        return (local.read_text(encoding="utf-8") if local.is_file() else None), ""
    if git("cat-file", "-e", f"{head}^{{commit}}").returncode == 0:
        r = git("show", f"{head}:{rel}")
        return (r.stdout if r.returncode == 0 else None), ""
    nwo = (_gh(repo, "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner") or "").strip()
    r = forge.gh("api", "-H", "Accept: application/vnd.github.raw", f"repos/{nwo}/contents/{rel}?ref={head}",
                 cwd=repo)
    if r is not None and r.returncode == 0:
        return r.stdout, ""
    if r is not None and nwo and ("404" in r.stderr or "Not Found" in r.stderr):
        return None, ""
    return None, (f"unreadable-head: cannot read {rel} at the pull request's head {head[:7]} (not in this clone, "
                  f"and the forge read failed) — git fetch origin {facts.get('headRefName')} and re-run")


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    facts, why = load_facts(repo)
    if facts is None:
        return [f"no-task-pr: {why}"]
    head_ref = str(facts.get("headRefName", ""))
    pat = re.escape(task_lint.branch(kind, item, "TASKID")).replace("TASKID", "(" + pm.id_fragment("TSK") + ")")
    m = re.fullmatch(pat, head_ref)
    if not m:
        return [f"not-a-task-pr: #{facts.get('number')} comes from {head_ref!r}, not a {item} task branch "
                f"({task_lint.branch(kind, item, '<task>')})"]
    task = m.group(1)
    refuse: list[str] = []
    rel = f"docs/spec/{item}/tasks/{task}.md"
    fl = task_lint.flow(repo, kind)
    record, problem = head_text(repo, facts, rel)
    if problem:
        refuse.append(problem)
    elif record is None:
        refuse.append(f"missing-task-record: {rel} is not on {head_ref} at {str(facts.get('headRefOid', ''))[:7]}"
                      f"; run /build-task {item} {task} and commit its record")
    if fl == "none":
        return refuse + [f"wrong-flow: a {kind} item builds no tasks (kind_flows.{kind}.flow none)"]
    want = task_lint.base(item)
    if facts.get("baseRefName") != want:
        refuse.append(f"wrong-base: #{facts.get('number')} targets {facts.get('baseRefName')!r}; the {fl} flow "
                      f"merges {task} into {want} (retarget the pull request)")
    if facts.get("isDraft"):
        refuse.append(f"draft-pr: #{facts.get('number')} is a draft; mark it ready for review")

    pol, c = task_lint.policy(repo), pm.contract()
    level = str(pol.get("task_gate") or c["task_gates"]["default"])
    if level not in c["task_gates"]["levels"]:
        return refuse + [f"bad-level: policy.json task_gate {level!r} is not a task_gates level "
                         f"({', '.join(c['task_gates']['levels'])}); re-apply the programme setup"]
    rules = {"required_labels": {"task": list(c["task_gates"]["levels"][level]["labels"])},
             **{k: c["independence"][k] for k in ("merge_commits", "merge_exempt_committers", "merge_exempt_requires")}}
    refuse += policy.labels(rules, pr_facts.from_view(facts), {"type": "task"})

    if record is not None:
        oids = [str(cm.get("oid", "")) for cm in facts.get("commits") or []]
        for sha in (pm.manifest(record)[0] or {}).get("commits") or []:
            if not any(o.startswith(str(sha)) for o in oids):
                refuse.append(f"stale-record: the task record names {str(sha)[:7]}, which is not on #"
                              f"{facts.get('number')}; re-run /build-task {item} {task}")
    return list(dict.fromkeys(refuse))


def main(argv: list[str]) -> int:
    rest, it = [], iter(argv)
    for a in it:
        if a in ("--pr", "--pr-json"):
            os.environ["PRAYOG_PR" if a == "--pr" else "PRAYOG_PR_JSON"] = next(it, "")
        else:
            rest.append(a)
    pos = [a for i, a in enumerate(rest[1:], 1) if not a.startswith("--") and rest[i - 1] not in ("--kind", "--gate", "--ref")]
    if pos:
        os.environ["PRAYOG_LIVE_REPO"] = str(Path(pos[0]).resolve())
    return pm.gate_main(rest, __name__, __doc__)
