#!/usr/bin/env python3
"""The wave gate for one service repo: refusals only (references/gate-script.md).

Usage: prayog gate wave REPO ID [--kind KIND] [--ref SHA]

The wave gate signs a wave's closeout pull request ({kind}/{id}-W{wave} into
feature/{id}) when the repo's wave_signoff is `gate` (.github/prayog/policy.json;
with `none` the closeout PR merges on its required checks, with `label` on
wave/accepted on the closeout PR). The wave is the latest closeout's. prayog check also runs the walk
(close-wave: closeout_lint on that closeout), the signed closeout and the drops.

Refuses:
  missing-closeout       no closeout, or an earlier wave without its closeout
  closeout-lint          an earlier wave's closeout fails closeout_lint
  wave-signoff-not-gate  the repo's wave_signoff is none or label: nothing to sign here
  undropped-papers       the upstream gate's papers are still on the tree: they leave
                         through a pull request
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog.rules.papers import closeout as cl
from prayog import manifest as pm


def closeouts(item: str, repo: Path) -> dict[int, Path]:
    """{wave: path} of the item's closeouts in this repo."""
    out = {}
    for rel in pm.artifact_files("closeout", item, repo):
        m = cl.FILE.match(Path(rel).name)
        if m:
            out[int(m.group(1))] = repo / rel
    return out


def upstream_receipt(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """The upstream gates' receipt fact readable from the tree (pm.gate_upstream): their papers are dropped. (A merged
    pull request is prayog receipt's, read from the forge.)"""
    from prayog.commands.frontier import Frontier
    return [f"undropped-papers: {d} should have left with the {up} gate — drop it through a pull request"
            for up in pm.gate_upstream(gate, kind, Frontier(repo, item, kind).cond)
            for d in pm.gate_drops(up, item, kind, repo)[0]]


def wave_problems(item: str, waves: list[int], found: dict[int, Path], skip: int | None = None) -> list[str]:
    """Each wave has its closeout and the closeout lints clean (skip: the one the walk lints)."""
    out = []
    for w in waves:
        if w not in found:
            out.append(f"missing-closeout: wave {w} has no docs/spec/{item}/closeout/W{w}.md — run /close-wave "
                       f"{item} for wave {w}")
        elif w != skip:
            out += [f"closeout-lint: W{w}.md: {e}" for e in cl.lint(found[w])]
    return out


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    found = closeouts(item, repo)
    if not found:
        return [f"missing-closeout: no closeout for {item} in {repo.name} — run /close-wave {item}"]
    wave = max(found)
    refuse = wave_problems(item, list(range(1, wave + 1)), found, skip=wave)
    sign = cl.policy(repo)["wave_signoff"]
    if sign != "gate":
        how = "its required checks" if sign == "none" else f"{pm.contract()['wave_signoff']['label']} on the closeout PR"
        refuse.append(f"wave-signoff-not-gate: {repo.name}'s wave_signoff is {sign}: the closeout PR merges on "
                      f"{how}, with no wave sign (governance wave_signoff: gate to sign waves)")
    return refuse + upstream_receipt(item, kind, repo, gate)
