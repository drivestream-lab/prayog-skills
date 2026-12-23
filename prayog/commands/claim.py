#!/usr/bin/env python3
"""Claim a step of an item while you work on it, so nobody (person or agent) starts the same step.

Usage: prayog claim <step> [<id>] [--repo DIR] [--release] [--who]

The branch belongs to the lane (one pull request); the claim belongs to the step:
it is held only while the step is in progress, so a lane passes between people step
by step (the tech lead writes the spec, QA takes write-tests). prayog check releases the
claim when the step passes. A claim is recorded in the repo's git config
(`prayog.claim.<id>.<step>`), the checkout the step runs in; the claimer is the
session's identity (git user.name), never typed.

  prayog claim write-spec            claim it (refused, naming the holder, if someone else has it; a person
                                 takes over a claim held by their own agent)
  prayog claim write-spec --release  release your claim (or a stale one)
  prayog claim write-spec --who      print who holds it
  prayog claim write-contract --contract CTR-01   a contract step names its contract (its branch is per contract)
A step whose upstream is not signed, or changed since the step read it, is refused (prayog upstream: each
upstream paper on its repo's integration branch). Claiming a lane step on any branch but its lane's is refused (the integration
branch, or a branch of the agent's own making), naming the lane's branch to switch to: the papers go to their pull request, never straight
to develop (solution/plan/ux: {kind}/{id}-{lane}; contract:
{kind}/{id}-contract-{contract}; pm and spec: {kind}/{id}).

The item id is optional (inferred like prayog check). Exit 0, 1 when refused, 2 on usage.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from prayog.manifest import item_id_ok


def _git(repo: Path, *a: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def key(iid: str, step: str, inst: str | None = None) -> str:
    """One claim per step — per contract for a contract step (two contracts of one repo are two claims)."""
    return f"prayog.claim.{iid}.{step}" + (f".{inst}" if inst else "")


def holder(repo: Path, iid: str, step: str, inst: str | None = None) -> str | None:
    rc, out = _git(repo, "config", "--get", key(iid, step, inst))
    return out if rc == 0 and out else None


def me(repo: Path) -> str:
    """The session's identity, as prayog stamp gives it: the person, or `<agent runtime> for <person>`."""
    from prayog.commands import stamp
    st, _ = stamp.identity(repo, model="-")
    return f"{st['actor']} for {st['on-behalf-of']}" if st["actor-type"] == "agent" else st["actor"]


def own_agent(holder_: str, person: str) -> bool:
    """The holder is an agent working for this person (`<runtime> for <person>`)."""
    return " for " in holder_ and holder_.rsplit(" for ", 1)[1] == person and " for " not in person


def claim(repo: Path, iid: str, step: str, inst: str | None = None) -> tuple[bool, str]:
    """Claim the step. A person takes over a claim their own agent holds (it works for them) in one step; any
    other holder's claim is theirs to release."""
    who, mine = holder(repo, iid, step, inst), me(repo)
    if who and who != mine and not own_agent(who, mine):
        return False, (f"taken by {who}: /{step} for {iid} in {repo.name} — ask {who}, or release a stale claim "
                       f"with `prayog claim {step} {iid} --release`")
    _git(repo, "config", key(iid, step, inst), mine)
    took = f" — taken over from {who}, your agent" if who and who != mine else ""
    return True, f"claimed /{step} for {iid} in {repo.name} ({mine}){took}"


def release(repo: Path, iid: str, step: str, inst: str | None = None) -> str:
    _git(repo, "config", "--unset", key(iid, step, inst))
    return f"released /{step} for {iid} in {repo.name}"


def lane_branch(step: str, iid: str, kind: str, contract: str | None = None) -> str | None:
    """The branch a step's papers go on (contract branches + the step's lane), or None when the step has no
    paper branch of this kind (build and integrate steps pick task/closeout/integrate branches themselves)."""
    from prayog import manifest as pm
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


def protected(repo: Path) -> set[str]:
    from prayog import manifest as pm
    roles = pm.contract()["branches"]["roles"]
    return {str(r.get("default")) for r in roles.values() if "{" not in str(r.get("default"))}


def main(argv: list[str]) -> int:
    argv = argv[1:]  # argv[0] is the program name
    contract = argv[argv.index("--contract") + 1] if "--contract" in argv else None
    args = [a for a in argv if not a.startswith("--") and a != contract]
    repo = Path(argv[argv.index("--repo") + 1]).resolve() if "--repo" in argv else Path(".").resolve()
    if "--repo" in argv:
        args = [a for a in args if a != argv[argv.index("--repo") + 1]]
    known = {"--contract", "--repo", "--release", "--who"}
    unknown = [a for a in argv if a.startswith("-") and a not in known]
    if not args or unknown or len(args) > 2:
        if unknown or len(args) > 2:
            print(f"claim: refused {' '.join(unknown + args[2:])} — claim takes a step, an optional item id, "
                  f"and {', '.join(sorted(known))}; the claimer is the session's identity, never typed")
        print(__doc__)
        return 2
    step = args[0]
    iid = args[1] if len(args) > 1 else None
    if iid and not item_id_ok(iid):
        print(f"claim: {iid!r} is not an item id (INIT-XXX-nnn and the like, references/ids.md) — nothing claimed")
        return 2
    if not iid:
        from prayog.commands import frontier
        iid, choices = frontier.infer_item(repo)
        if not iid:
            print(f"Which item? {', '.join(choices) if choices else 'none found here'} — prayog claim {step} <id>")
            return 2
    if "--who" in argv:
        print(holder(repo, iid, step, contract) or "unclaimed")
        return 0
    if "--release" in argv:
        print(release(repo, iid, step, contract))
        return 0
    from prayog.commands import frontier
    kind = frontier.Frontier(repo, iid).run().get("kind") or "initiative"
    want = lane_branch(step, iid, kind, contract)
    here = _git(repo, "branch", "--show-current")[1]
    if want and here != want:  # a step works on its lane's branch: never develop, never a branch of its own making
        exists = _git(repo, "rev-parse", "--verify", "-q", want)[0] == 0
        where = f"never straight to {here}" if here in protected(repo) else f"not {here}"
        print(f"REFUSED  on {here}: /{step} papers go on {want} (their pull request), {where} — "
              f"git switch {'' if exists else '-c '}{want}, then claim again")
        return 1
    from prayog.commands import upstream
    refuse, _ = upstream.check(step, iid, repo, contract)   # every handover starts from the integration branch
    if refuse:
        print("\n".join(f"REFUSED  {r}" for r in refuse))
        print(f"REFUSED  /{step} for {iid} starts from its signed upstream (prayog upstream {step} {iid}) — "
              f"nothing claimed")
        return 1
    ok, msg = claim(repo, iid, step, contract)
    print(msg if ok else f"REFUSED  {msg}")
    return 0 if ok else 1
