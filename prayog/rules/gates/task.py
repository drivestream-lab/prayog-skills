#!/usr/bin/env python3
"""The task gate for one task pull request: refusals only (references/gate-script.md).

Usage: prayog gate task REPO ID [--kind KIND] [--ref SHA] [--pr N | --pr-json FILE]

REPO is the service repo root. The task is the pull request's head branch
(`branches.task`, `{kind}/{id}-{task}`). No decider signs this gate; the repo's
task gate level does (contract `task_gates`, the level from
.github/prayog/policy.json `task_gate`, default `reviewed`). The generated
`policy-review` check enforces the same rule on the forge; this script is the
repo-side check a person, a walker and prayog check run.

The pull request's facts are read with gh (the open pull request of the
checked-out branch, or --pr N). --pr-json FILE gives the same facts without gh:
the `gh pr view --json number,headRefName,baseRefName,headRefOid,isDraft,
author,labels,commits,reviews,files` object plus `labelEvents` (the
issue timeline's labeled / unlabeled / head_ref_force_pushed events as
{event, label, actor, created_at}); each commit may add `parents` (a count)
`committer` ({login, name, email}) and `github_signed`, which the forge
read adds from GraphQL (without them a commit is never a merge GitHub
committed and signed, so its author counts). prayog check and prayog walk pass the
same through the environment: PRAYOG_PR_JSON=FILE or PRAYOG_PR=N.

Levels are cumulative (task_gates.levels.<level>.needs):
  verified             task/verified on the PR, applied after the last push
  approval             an APPROVED review on the current head

Refuses:
  no-task-pr / not-a-task-pr   no pull request, or its head is not this item's task branch
  missing-task-record          docs/spec/{id}/tasks/{task}.md is not at the pull request's head
                               (read at headRefOid: the clone's checkout does not matter); on the
                               single-task shortcut, whose integrate drop removes it on the same
                               pull request, nor at the facts-head (the newest earlier commit of
                               the pull request that has it)
  unreadable-head              the head commit is not in the clone and the forge read failed
  wrong-flow / wrong-base      the kind builds nothing / the base is not feature/{id}
                               (or the integration branch on the single-task shortcut)
  draft-pr                     a draft pull request
  unverified / stale-verified / unattributed-verified
                               no task/verified, or applied before the last push, or
                               no label event names who applied it
  not-independent              the verifier or the approver is an author (the opener, or a
                               commit's git author or committer, merge commits included
                               except one GitHub committed; never a
                               Co-Authored-By co-author) where independence applies
  verifier-not-allowed / reviewer-not-allowed
                               an agent where autonomy says human, or a verifier outside
                               the verifiers team
  needs-approval
  needs-guarded-approval       a guarded path (task_gates.guarded_paths, e.g. .github/)
                               without a fresh independent approval by its deciders, at every level
  no-eligible-verifier / no-eligible-reviewer
                               the gate still needs a verify / an approval and no identity that may
                               give it remains (each is an author, or autonomy does not allow it): a
                               stop (references/stop.md) naming who may act and mentioning the team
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
from prayog.facts import pr as pr_facts
from prayog.facts import teams
from prayog.rules import policy
from prayog.rules.papers import task as task_lint

FIELDS = "number,headRefName,baseRefName,headRefOid,isDraft,author,labels,commits,reviews,files"


def _gh(repo: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["gh", *args], cwd=repo, capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return r.stdout if r.returncode == 0 else None


def fetch(repo: Path, pr: str | None) -> tuple[dict | None, str]:
    """The pull request's facts from the forge: (facts, why not). gh runs in the live clone (PRAYOG_LIVE_REPO,
    set by main), never in the temporary tree --ref checks out."""
    repo = Path(os.environ.get("PRAYOG_LIVE_REPO") or repo)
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
        if e.get("event") in ("labeled", "unlabeled", "head_ref_force_pushed"):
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
    try:
        r = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw",
                            f"repos/{nwo}/contents/{rel}?ref={head}"], cwd=repo, capture_output=True, text=True)
    except FileNotFoundError:
        r = None
    if r is not None and r.returncode == 0:
        return r.stdout, ""
    if r is not None and nwo and ("404" in r.stderr or "Not Found" in r.stderr):
        return None, ""
    return None, (f"unreadable-head: cannot read {rel} at the pull request's head {head[:7]} (not in this clone, "
                  f"and the forge read failed) — git fetch origin {facts.get('headRefName')} and re-run")


def facts_head_text(repo: Path, facts: dict, rel: str) -> str | None:
    """`rel` at the newest commit of the pull request (before its head) that still has it — the facts-head of
    a drop committed on the same pull request — read through git, else the forge; None when no commit has it."""
    git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)  # noqa: E731
    head = str(facts.get("headRefOid") or "")
    oids = [str(c.get("oid") or "") for c in facts.get("commits") or []]
    nwo = None
    for oid in reversed([o for o in oids if o and o != head]):
        if task_lint._own_checkout(repo) and git("cat-file", "-e", f"{oid}^{{commit}}").returncode == 0:
            r = git("show", f"{oid}:{rel}")
            if r.returncode == 0:
                return r.stdout
            continue
        nwo = nwo if nwo is not None else (_gh(repo, "repo", "view", "--json", "nameWithOwner", "-q",
                                                ".nameWithOwner") or "").strip()
        out = _gh(repo, "api", "-H", "Accept: application/vnd.github.raw", f"repos/{nwo}/contents/{rel}?ref={oid}") \
            if nwo else None
        if out is not None:
            return out
    return None


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    facts, why = load_facts(repo)
    if facts is None:
        return [f"no-task-pr: {why}"]
    head_ref = str(facts.get("headRefName", ""))
    pat = re.escape(task_lint.branch(kind, item, "TASKID")).replace("TASKID", r"(TSK-W\d+-\d{2})")
    m = re.fullmatch(pat, head_ref)
    if not m:
        return [f"not-a-task-pr: #{facts.get('number')} comes from {head_ref!r}, not a {item} task branch "
                f"({task_lint.branch(kind, item, '<task>')})"]
    task = m.group(1)
    refuse: list[str] = []
    rel = f"docs/spec/{item}/tasks/{task}.md"
    fl = task_lint.flow(repo, kind, item, also=task)
    record, problem = head_text(repo, facts, rel)
    if record is None and not problem and fl == "shortcut":
        # the shortcut pull request carries the integrate gate, whose drop removes the record at the head: read
        # it at the facts-head, the newest commit of the pull request that still has it
        record = facts_head_text(repo, facts, rel)
    if problem:
        refuse.append(problem)
    elif record is None:
        refuse.append(f"missing-task-record: {rel} is not on {head_ref} at {str(facts.get('headRefOid', ''))[:7]}"
                      + (" nor at any earlier commit of the pull request (the integrate drop's facts-head)"
                         if fl == "shortcut" else "") + f"; run /build-task {item} {task} and commit its record")
    if fl == "none":
        return refuse + [f"wrong-flow: a {kind} item builds no tasks (kind_flows.{kind}.flow none)"]
    want = task_lint.base(kind, item, fl)
    if facts.get("baseRefName") != want:
        refuse.append(f"wrong-base: #{facts.get('number')} targets {facts.get('baseRefName')!r}; the {fl} flow "
                      f"merges {task} into {want} (retarget the pull request)")
    if facts.get("isDraft"):
        refuse.append(f"draft-pr: #{facts.get('number')} is a draft; mark it ready for review")

    pol, c = task_lint.policy(repo) or {}, pm.contract()
    try:
        pol = teams.filled(pol, repo)
    except teams.TeamsUnreadable as e:
        return refuse + [f"teams-unreadable: {e}"]
    level = str(pol.get("task_gate") or c["task_gates"]["default"])
    if level not in c["task_gates"]["levels"]:
        return refuse + [f"bad-level: policy.json task_gate {level!r} is not a task_gates level "
                         f"({', '.join(c['task_gates']['levels'])}); re-apply the programme setup"]
    # what the setup renders from the lock, for a policy.json written before it carried them
    pol.setdefault("task_gate", level)
    pol.setdefault("task_gate_needs", c["task_gates"]["levels"][level]["needs"])
    pol.setdefault("verified_label", next(lb["name"] for lb in c["labels"] if lb.get("set_by") == "verify"))
    pol.setdefault("independent", c["independence"]["verify_independent_default"])
    f = pr_facts.from_view(facts)
    lost = policy.unattributed_problem(pol, f)
    if lost:  # fail closed — an unattributed commit could be the verifier's own
        refuse.append(f"unattributed-commit: {lost}: {policy.UNATTRIBUTED_FIX}")
    found, _ = policy.review_findings(pol, f, kind)
    refuse += [f"{x.code}: {x.detail}" for x in found]
    team = task_lint.mention(repo) or "the design-decider team (no bound team in policy.json)"
    for x in policy.stuck_findings(pol, f, found):
        act = "verify" if x.code.endswith("verifier") else "review"
        refuse.append(f"{x.code}: nobody left to {act} {task}: {x.detail} — stop (references/stop.md) mentioning "
                      f"{team}; who may act: a person who is not an author, added to {team}, or an agent where "
                      f"autonomy.{act} for {kind} is agent")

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
