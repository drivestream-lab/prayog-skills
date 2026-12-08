#!/usr/bin/env python3
"""The integrate gate for one service repo: refusals only (references/gate-script.md).

Usage: integrate_gate.py REPO ID [--kind KIND] [--ref SHA]

The integrate gate brings the integrate branch `{kind}/{id}-integrate` to the
integration branch (or, on a shortcut, the single task pull request). The
integrate branch is cut from the tip of feature/{id}; its opener (or its agent)
commits the drop and any merge of the integration branch on it, because
feature/{id} takes only task and closeout pull requests. It is the one strict
gate: the decider is kind_flows.<kind>.integrate_decider (release-decider by
default), signing by a person or an agent as autonomy allows. check.py also
checks the signed closeouts and derives the drops (spec, work-manifest, test
cases, task records, closeouts; tests fold into tests/acceptance/{area}/).

Refuses:
  feature-head                the checked-out head is feature/{id}, which never merges into
                              the integration branch itself (cut the integrate branch from it)
  integrate-behind            the head does not contain the integration branch (drift guard:
                              merge it into the integrate branch and re-run)
  feature-not-contained       the head does not contain the tip of feature/{id}
                              (gates.integrate.contains; feature flow only)
  unknown-integration-branch  the integration branch is not in the clone (fetch it)
  missing-artifact            no work-manifest (a kind whose path writes none, e.g. a chore,
                              takes its waves from its task records: none of those)
  missing-closeout            a wave of the work-manifest has no closeout
  closeout-lint               a closeout fails closeout_lint (untraced REQ, unmerged or
                              unverified task, open escalation, …)
  undropped-papers            the upstream gate's papers are still on the tree (its
                              receipt); the repair is /sign-gate <upstream> ID --repair
The branch checks run on a clone (REPO is its top level); a copy at --ref has no
history and is checked at the head before the drop. A feature branch that is
gone (deleted after the integrate merge) has nothing left to contain.
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closeout_lint as cl  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import wave_gate  # noqa: E402


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def _ref(repo: Path, name: str) -> str | None:
    """origin/<name> or <name>, whichever the clone has."""
    return next((r for r in (f"origin/{name}", name)
                 if _git(repo, "rev-parse", "--verify", "--quiet", f"{r}^{{commit}}").returncode == 0), None)


def drift(repo: Path, item: str, kind: str) -> list[str]:
    """The head is the integrate branch (never feature/{id}), contains the integration branch (up to
    date), and on the feature flow contains the tip of feature/{id} (gates.integrate.contains)."""
    top = _git(repo, "rev-parse", "--show-toplevel").stdout.strip()
    if not top or Path(top).resolve() != repo.resolve():
        return []
    head = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    feature = cl.branch("feature", id=item)
    integ = cl.branch("integrate", kind=kind, id=item)
    if head == feature:
        return [f"feature-head: {feature} never merges into {cl.branch('integration')} itself — cut the integrate "
                f"branch from its tip (git switch -c {integ} origin/{feature}; git push -u origin {integ}), open the "
                f"integrate pull request from it, and re-run there"]
    base = cl.branch("integration")
    ref = _ref(repo, base)
    if ref is None:
        return [f"unknown-integration-branch: neither origin/{base} nor {base} is in {repo.name} — "
                f"git fetch origin {base}, then re-run"]
    refuse = []
    if _git(repo, "merge-base", "--is-ancestor", ref, "HEAD").returncode != 0:
        behind = _git(repo, "rev-list", "--count", f"HEAD..{ref}").stdout.strip()
        refuse.append(f"integrate-behind: {head} is {behind} commit(s) behind {ref} — git merge {ref} into {head} "
                      f"(the integrate branch {integ}: its opener or agent commits the merge), push, and re-run (the "
                      f"integration branch requires an up-to-date head)")
    rule = pm.gates()["integrate"].get("contains") or {}
    fref = _ref(repo, feature) if rule and cl.flow(kind, cl.work_waves(repo, item, kind), repo, item) == "feature" else None
    if fref and _git(repo, "merge-base", "--is-ancestor", fref, "HEAD").returncode != 0:
        sha = _git(repo, "rev-parse", "--short=12", fref).stdout.strip()
        refuse.append(pm.PLACEHOLDER.sub(lambda m: {"head": head, "id": item, "sha": sha}.get(m.group(1), m.group(0)),
                                         rule["refuses"]))
    return refuse


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    refuse = drift(repo, item, kind)
    waves = cl.work_waves(repo, item, kind)
    if not waves:
        if pm.produces_on_path(kind, "work-manifest"):
            return refuse + [f"missing-artifact: no work-manifest docs/spec/{item}/manifest.yaml"]
        return refuse + [f"missing-artifact: no task record under docs/spec/{item}/tasks/ (a {kind} path writes no "
                         f"work-manifest: its waves are its task records)"]
    refuse += wave_gate.wave_problems(item, sorted(waves), wave_gate.closeouts(item, repo))
    return refuse + wave_gate.upstream_receipt(item, kind, repo, gate)


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
