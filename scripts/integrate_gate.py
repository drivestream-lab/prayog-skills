#!/usr/bin/env python3
"""The integrate gate for one service repo: refusals only (references/gate-script.md).

Usage: integrate_gate.py REPO ID [--kind KIND] [--ref SHA]

The integrate gate brings feature/{id} to the integration branch (or, on a
shortcut, the single task pull request). It is the one strict gate: the
decider is kind_flows.<kind>.integrate_decider (release-decider by default),
signing by a person or an agent as autonomy allows. check.py also checks the
signed closeouts and derives the drops (spec, work-manifest, test cases, task
records, closeouts; tests fold into tests/acceptance/{area}/).

Refuses:
  feature-behind              the head branch does not contain the integration branch
                              (drift guard: merge it in and re-run)
  unknown-integration-branch  the integration branch is not in the clone (fetch it)
  missing-artifact            no work-manifest
  missing-closeout            a wave of the work-manifest has no closeout
  closeout-lint               a closeout fails closeout_lint (untraced REQ, unmerged or
                              unverified task, open escalation, …)
  undropped-papers            the upstream gate's papers are still on the tree (its
                              receipt); the repair is /sign-gate <upstream> ID --repair
The drift guard runs on a clone (REPO is its top level); a copy at --ref has no
history and is checked at the head before the drop.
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


def drift(repo: Path) -> list[str]:
    """The head branch contains the integration branch (feature up to date with integration)."""
    top = _git(repo, "rev-parse", "--show-toplevel").stdout.strip()
    if not top or Path(top).resolve() != repo.resolve():
        return []
    base = cl.branch("integration")
    ref = next((r for r in (f"origin/{base}", base)
                if _git(repo, "rev-parse", "--verify", "--quiet", f"{r}^{{commit}}").returncode == 0), None)
    if ref is None:
        return [f"unknown-integration-branch: neither origin/{base} nor {base} is in {repo.name} — "
                f"git fetch origin {base}, then re-run"]
    if _git(repo, "merge-base", "--is-ancestor", ref, "HEAD").returncode != 0:
        head = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        behind = _git(repo, "rev-list", "--count", f"HEAD..{ref}").stdout.strip()
        return [f"feature-behind: {head} is {behind} commit(s) behind {ref} — git merge {ref} into {head}, "
                f"push, and re-run (the integration branch requires an up-to-date head)"]
    return []


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    refuse = drift(repo)
    waves = cl.work_waves(repo, item)
    if not waves:
        return refuse + [f"missing-artifact: no work-manifest docs/spec/{item}/manifest.yaml"]
    refuse += wave_gate.wave_problems(item, sorted(waves), wave_gate.closeouts(item, repo))
    return refuse + wave_gate.upstream_receipt(item, kind, repo, gate)


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
