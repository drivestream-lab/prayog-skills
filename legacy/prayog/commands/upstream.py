#!/usr/bin/env python3
"""Check a step before it starts: it runs on its lane's branch, and every paper it consumes that another gate signs
is read on its repo's integration branch.

Usage: prayog upstream <step> [<id>] [--contract CTR] [--repo PATH]

The item id is optional: inferred from the checked-out branch, else the only item in the repo (as prayog check);
several → the choices are listed (exit 2).

Every handover starts from the integration branch (references/sources.md § Upstream). The step's upstream is
derived from the contract: each artifact it consumes (steps.<step>.consumes) that a gate other than its own signs,
instance by instance — the PRD on the meta repo; the impact map, solution and plan on the solution-design repo;
each contract the signed solution gives this repo to provide or consume (every contract, from the solution-design
repo), on its provider; the spec lane's papers of this repo (of every repo the plan covers, from the
solution-design repo). An optional one is required where it is present. A gate off the item's path, or whose `when`
does not hold, is not read. Inputs of the step's own lane (its own gate signs or drops them) are never upstream.

Each paper is read with `git show <integration>:<path>`, the integration branch being the one programme.json names
(origin/<name> when the repo has a remote, fetched first; else <name>) — never the working tree, a lane or work
branch, origin/HEAD, the release branch or HEAD. A directory that is no git checkout is read as it is.

Refusals:
  wrong-branch                a lane step on any branch but its lane's (the integration branch, or a branch of the
                              agent's own making): its papers go to their pull request, never straight to the
                              integration branch — it names the lane's branch to switch to (solution/plan/ux:
                              {kind}/{id}-{lane}; contract: {kind}/{id}-contract-{contract}; pm and spec: {kind}/{id})
  unsigned-upstream           the paper is not on its repo's integration branch, or the repo is not cloned beside
  stale-upstream              a paper of the step records (sources) a commit whose content differs from the
                              integration branch's now
  unfetched-upstream          the integration branch could not be fetched from the repo's remote
  no-integration-branch / missing-integration-branch   programme.json names no integration branch, or the repo
                              does not have it

On PASS it prints a `source:` line per paper read — artifact, repo, path and the integration branch's commit: the
rows the step records in its manifest `sources`. Every step's Start runs it (references/next-step.md § Start); every
gate runs the upstream check again (prayog check <gate>). Exit 0 on PASS, 1 when refused, 2 on a usage error.
Stdlib only.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from prayog import manifest as pm


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--contract", "--repo"):
            opts[a] = next(it, "")
        elif a.startswith("-"):
            print(__doc__)
            return 2
        else:
            args.append(a)
    repo = Path(opts.get("--repo") or ".").resolve()
    if len(args) == 1 and args[0] in pm.contract()["nodes"]:  # the item is optional: inferred like prayog check
        from prayog.item_facts import item_here
        found, choices = item_here(repo)
        if not found:
            print(f"Which item? {', '.join(choices) if choices else 'none found here'} — "
                  f"prayog upstream {args[0]} <id>")
            return 2
        args.append(found)
    if len(args) != 2 or args[0] not in pm.contract()["nodes"] or not pm.item_id_ok(args[1]):
        print(__doc__)
        return 2
    step, iid = args
    refuse, reads = wrong_branch(step, iid, repo, opts.get("--contract")), []
    if not refuse:
        refuse, reads = check(step, iid, repo, opts.get("--contract"))
    for r in refuse:
        print(f"REFUSE  {r}")
    for r in reads if not refuse else []:
        print(r)
    print(f"{'FAIL' if refuse else 'PASS'}  upstream of /{step} for {iid}")
    return 1 if refuse else 0


def check(step: str, iid: str, repo: Path, contract: str | None = None) -> tuple[list[str], list[str]]:
    """(refusals, source lines) for the step's upstream, as the item runs (its kind's path and conditions)."""
    from prayog.item_facts import ItemFacts
    kind, _ = pm.resolve_kind(repo, iid)
    return pm.upstream_refusals(step, iid, repo, kind, ItemFacts(repo, iid).holds, contract)


def wrong_branch(step: str, iid: str, repo: Path, contract: str | None = None) -> list[str]:
    """A lane step runs on its lane's branch: anywhere else (the integration branch, a branch of its own making)
    is refused, naming the branch to switch to. [] for a step with no paper branch, or an item of no known kind."""
    kind, _ = pm.resolve_kind(repo, iid)
    want = lane_branch(step, iid, kind, contract) if kind else None
    here = _git(repo, "branch", "--show-current")
    if not want or here == want:
        return []
    exists = bool(_git(repo, "rev-parse", "--verify", "-q", want))
    roles = pm.contract()["branches"]["roles"]
    fixed = {str(r.get("default")) for r in roles.values() if "{" not in str(r.get("default"))} \
        | {pm.integration_name(repo) or ""}
    where = f"never straight to {here}" if here in fixed else f"not {here}"
    return [f"wrong-branch: on {here or 'no branch'}: /{step} papers go on {want} (their pull request), {where} — "
            f"git switch {'' if exists else '-c '}{want}, then run prayog upstream {step} {iid} again"]


def lane_branch(step: str, iid: str, kind: str, contract: str | None = None) -> str | None:
    """The branch a step's papers go on (contract branches + the step's lane), or None when the step has no
    paper branch of this kind (build and integrate steps pick task/closeout/integrate branches themselves)."""
    c = pm.contract()
    lane = ((c.get("nodes") or {}).get(step) or {}).get("lane")
    b = c["branches"]
    if lane in (b.get("lanes") or []):
        pat = b["lane"].replace("{lane}", lane)
    elif lane == "contract":
        if not contract:
            return None
        pat = b["contract_lane"].replace("{contract}", contract)
    elif lane in ("pm", "spec"):
        pat = b["work"]
    else:
        return None
    return pat.replace("{kind}", kind).replace("{id}", iid)


def _git(repo: Path, *a: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""
