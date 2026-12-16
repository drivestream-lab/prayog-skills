#!/usr/bin/env python3
"""The task gate for one task pull request: refusals only (references/gate-script.md).

Usage: task_gate.py REPO ID [--kind KIND] [--ref SHA] [--pr N | --pr-json FILE]

REPO is the service repo root. The task is the pull request's head branch
(`branches.task`, `{kind}/{id}-{task}`). No decider signs this gate; the repo's
task gate level does (contract `task_gates`, the level from
.github/prayog/policy.json `task_gate`, default `reviewed`). The generated
`policy-review` check enforces the same rule on the forge; this script is the
repo-side check a person, a walker and check.py run.

The pull request's facts are read with gh (the open pull request of the
checked-out branch, or --pr N). --pr-json FILE gives the same facts without gh:
the `gh pr view --json number,headRefName,baseRefName,headRefOid,isDraft,
author,labels,commits,reviews,files` object plus `labelEvents` (the
issue timeline's labeled / unlabeled / head_ref_force_pushed events as
{event, label, actor, created_at}); each commit may add `parents` (a count)
`committer` ({login, name, email}) and `github_signed`, which the forge
read adds from GraphQL (without them a commit is never a merge GitHub
committed and signed, so its author counts). check.py and walk_check.py pass the
same through the environment: PRAYOG_PR_JSON=FILE or PRAYOG_PR=N.

Levels are cumulative (task_gates.levels.<level>.needs):
  verified             task/verified on the PR, applied after the last push
  approval             an APPROVED review on the current head
  code-owner-approval  an approval as above from a code owner of every touched path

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
  needs-approval / needs-code-owner-approval / no-code-owner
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
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attest  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import task_lint  # noqa: E402
import teams  # noqa: E402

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
    # gh's commits carry no parents, committer or signature; the independence rule needs them (attest.authors)
    gql = {c["oid"]: c for c in (attest.read_pr(repo, str(facts["number"])) or {}).get("commits") or []}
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


def _t(s) -> datetime | None:
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def _login(x) -> str | None:
    return (x or {}).get("login") if isinstance(x, dict) else x


def allowed(act: str, kind: str, pol: dict) -> str:
    """autonomy.<act> for the kind: human | agent (policy.json autonomy, else the contract default)."""
    for src in (pol.get("autonomy") or {}, pm.contract()["autonomy"]["default"]):
        rule = src.get(act)
        if isinstance(rule, dict):
            for k in (kind, "*"):
                if k in rule:
                    return str(rule[k])
    return "human"


def fresh_approvers(facts: dict) -> tuple[list[str], list[str]]:
    """(approvers on the current head, approvers whose approval is on an older head): each reviewer's
    latest decisive review counts."""
    head, last = facts.get("headRefOid"), {}
    for rv in facts.get("reviews") or []:
        if rv.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            last[_login(rv.get("author"))] = rv
    fresh = [a for a, rv in last.items() if rv["state"] == "APPROVED" and (rv.get("commit") or {}).get("oid") == head]
    stale = [a for a, rv in last.items() if rv["state"] == "APPROVED" and a not in fresh]
    return fresh, stale


def owners_of(path: str, entries: list[dict]) -> list[str] | None:
    """The deciders of the last matching owners line (CODEOWNERS order), or None."""
    hit = None
    for e in entries:
        p = str(e.get("path", "")).lstrip("/")
        if p in ("*", "") or path == p or path.startswith(p.rstrip("/") + "/"):
            hit = list(e.get("deciders") or [])
    return hit


def known_identities(pol: dict) -> set[str]:
    """Every identity policy.json names: the gates' deciders and attesters, the code owners, the guarded
    paths' deciders, the verifiers and the agents."""
    out = {x for g in (pol.get("gates") or {}).values() if isinstance(g, dict)
           for x in [*(g.get("deciders") or []), *(g.get("attesters") or [])]}
    out |= {x for e in [*(pol.get("owners") or []), *(pol.get("guarded_paths") or [])] if isinstance(e, dict)
            for x in e.get("deciders") or []}
    more = [*(pol.get("verifiers") or []), *(pol.get("agents") or [])]
    return {str(_login(x)) for x in [*out, *more] if _login(x)}


def eligible(act: str, kind: str, pol: dict, authors: set[str], independent: bool, agents: set) -> list[str]:
    """Who may still do the act (verify | review) on this task: the verifiers team for verify when governance
    names one, else every identity policy.json names; never an author where independence applies, and an
    agent only where autonomy.<act> allows it."""
    pool = {str(_login(x)) for x in pol.get("verifiers") or []} if act == "verify" and pol.get("verifiers") \
        else known_identities(pol)
    indep = independent if act == "verify" else pm.contract()["independence"]["reviewer"] == "not-an-author"
    return sorted(x for x in pool if not (indep and x.lower() in authors)
                  and not (x in agents and allowed(act, kind, pol) != "agent"))


def nobody_left(repo: Path, kind: str, task: str, pol: dict, needs: list[str], authors: set[str],
                independent: bool, agents: set, refuse: list[str]) -> list[str]:
    """A stop finding when the task gate still needs a verify or an approval and no identity that may give it
    remains (every one is an author, or autonomy does not allow it): the run posts a stop (references/stop.md)
    naming who may act, mentioning the team."""
    out = []
    team = task_lint.mention(repo) or "the design-decider team (no bound team in policy.json)"
    for act, need, codes in (("verify", "verified", ("unverified", "not-independent", "verifier-not-allowed")),
                             ("review", "approval", ("needs-approval", "not-independent", "reviewer-not-allowed"))):
        if need not in needs or not any(r.split(":", 1)[0] in codes for r in refuse):
            continue
        if eligible(act, kind, pol, authors, independent, agents):
            continue
        agent_way = ("an agent identity that is not an author (autonomy." + act + " for " + kind + " is agent)"
                     if allowed(act, kind, pol) == "agent" else
                     f"an agent once autonomy.{act} for {kind} is agent (a recorded decision)")
        team_of = "the verifiers team (governance verifiers)" if act == "verify" and pol.get("verifiers") else team
        out.append(f"no-eligible-{'verifier' if act == 'verify' else 'reviewer'}: nobody left to {act} {task}: every "
                   f"identity that may (policy.json: {', '.join(sorted(known_identities(pol))) or 'none'}) is an author "
                   f"({', '.join(sorted(authors))}) or not allowed — stop (references/stop.md) mentioning {team}; who "
                   f"may act: a person who is not an author, added to {team_of}, or {agent_way}")
    return out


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

    pol, c = task_lint.policy(repo), pm.contract()
    try:
        pol = teams.filled(pol, repo) if pol else pol
    except teams.TeamsUnreadable as e:
        return refuse + [f"teams-unreadable: {e}"]
    level = str(pol.get("task_gate") or c["task_gates"]["default"])
    if level not in c["task_gates"]["levels"]:
        return refuse + [f"bad-level: policy.json task_gate {level!r} is not a task_gates level "
                         f"({', '.join(c['task_gates']['levels'])}); re-run launchpad apply"]
    needs = c["task_gates"]["levels"][level]["needs"]
    head = str(facts.get("headRefOid", ""))
    authors = attest.authors(facts)  # the opener, git authors and committers; never Co-Authored-By co-authors
    independent = bool(pol.get("independent", c["independence"]["verify_independent_default"]))
    lost = attest.unattributed(facts) if independent else []
    if lost:  # fail closed — an unattributed commit could be the verifier's own
        refuse.append("unattributed-commit: " + attest.UNATTRIBUTED.format(shas=", ".join(lost)))
    agents = {_login(a) for a in pol.get("agents") or []}
    label = pol.get("verified_label") or next(lb["name"] for lb in c["labels"] if lb.get("set_by") == "verify")

    fresh, stale = fresh_approvers(facts)
    ok_approvers = []
    for a in fresh:
        if str(a).lower() in authors:
            refuse.append(f"not-independent: {a} approved but is an author of {task} (the opener or a commit "
                          f"author); another identity reviews (independence.reviewer)")
        elif a in agents and allowed("review", kind, pol) != "agent":
            refuse.append(f"reviewer-not-allowed: {a} is an agent and autonomy.review for {kind} is human; "
                          f"a person reviews")
        else:
            ok_approvers.append(a)

    if "verified" in needs:
        if label not in {lb.get("name") for lb in facts.get("labels") or []}:
            refuse.append(f"unverified: {task} has no {label} on {head[:7]} (a push removes it); someone who is "
                          f"not an author verifies the change and adds {label} after the last push")
        else:
            ev = [e for e in facts.get("labelEvents") or [] if e.get("event") == "labeled" and e.get("label") == label]
            by, at = (ev[-1].get("actor"), _t(ev[-1].get("created_at"))) if ev else (None, None)
            pushes = [_t(cm.get("committedDate")) for cm in facts.get("commits") or []] + \
                [_t(e.get("created_at")) for e in facts.get("labelEvents") or [] if e.get("event") == "head_ref_force_pushed"]
            pushes = [p for p in pushes if p]
            if not by:
                refuse.append(f"unattributed-verified: no label event names who added {label}; remove it and "
                              f"add it again")
            elif at and pushes and at < max(pushes):
                refuse.append(f"stale-verified: {by} added {label} before the last push to {head[:7]}; verify "
                              f"again and re-add it")
            elif independent and str(by).lower() in authors:
                refuse.append(f"not-independent: {by} added {label} but is an author of {task} (the opener or a "
                              f"commit author); someone else verifies (independence.verifier)")
            elif by in agents and allowed("verify", kind, pol) != "agent":
                refuse.append(f"verifier-not-allowed: {by} is an agent and autonomy.verify for {kind} is human; "
                              f"a person verifies")
            elif pol.get("verifiers") and by not in pol["verifiers"]:
                refuse.append(f"verifier-not-allowed: {by} is not in the verifiers team; a verifier adds {label}")
    if "approval" in needs and not ok_approvers:
        old = f" (older heads: {', '.join(stale)} — the approval is stale after a push)" if stale else ""
        refuse.append(f"needs-approval: no approval on {head[:7]} by a non-author{old}; a reviewer approves the "
                      f"current head")
    files = [str(f.get("path")) for f in facts.get("files") or [] if isinstance(f, dict)]
    if "code-owner-approval" in needs:
        for f in files:
            own = owners_of(f, pol.get("owners") or [])
            if not own:
                refuse.append(f"no-code-owner: {f} has no code owner in policy.json owners; add a code_owners_extra line "
                              f"in governance and re-run launchpad apply")
            elif not set(own) & set(ok_approvers):
                refuse.append(f"needs-code-owner-approval: {f} needs an approval on {head[:7]} from one of "
                              f"{', '.join(own)}")
    for gp in pol.get("guarded_paths") or []:
        hit = [f for f in files if f.startswith(str(gp.get("path", "")))]
        if hit and not set(gp.get("deciders") or []) & set(ok_approvers):
            refuse.append(f"needs-guarded-approval: {', '.join(hit)} is under {gp.get('path')}; it needs an "
                          f"independent approval on {head[:7]} by a decider of that path, at every level")

    refuse += nobody_left(repo, kind, task, pol, needs, authors, independent, agents, refuse)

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
    return pm.gate_main(rest, __file__, __doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
