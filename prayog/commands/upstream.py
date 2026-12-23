#!/usr/bin/env python3
"""Check a step's upstream before it starts: every paper it consumes that another gate signs, read on its repo's
integration branch.

Usage: prayog upstream <step> <id> [--contract CTR] [--repo PATH]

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
  unsigned-upstream           the paper is not on its repo's integration branch, or the repo is not cloned beside
  stale-upstream              a paper of the step records (sources) a commit whose content differs from the
                              integration branch's now
  unfetched-upstream          the integration branch could not be fetched from the repo's remote
  no-integration-branch / missing-integration-branch   programme.json names no integration branch, or the repo
                              does not have it

On PASS it prints a `source:` line per paper read — artifact, repo, path and the integration branch's commit: the
rows the step records in its manifest `sources`. prayog claim runs this check; so does every gate (prayog check
<gate>). Exit 0 on PASS, 1 when refused, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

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
    if len(args) != 2 or args[0] not in pm.contract()["nodes"] or not pm.item_id_ok(args[1]):
        print(__doc__)
        return 2
    step, iid = args
    repo = Path(opts.get("--repo") or ".").resolve()
    refuse, reads = check(step, iid, repo, opts.get("--contract"))
    for r in refuse:
        print(f"REFUSE  {r}")
    for r in reads if not refuse else []:
        print(r)
    print(f"{'FAIL' if refuse else 'PASS'}  upstream of /{step} for {iid}")
    return 1 if refuse else 0


def check(step: str, iid: str, repo: Path, contract: str | None = None) -> tuple[list[str], list[str]]:
    """(refusals, source lines) for the step's upstream, as the item runs (its kind's path and conditions)."""
    from prayog.commands.frontier import Frontier
    kind, _ = pm.resolve_kind(repo, iid)
    return pm.upstream_refusals(step, iid, repo, kind, Frontier(repo, iid, kind).cond, contract)
