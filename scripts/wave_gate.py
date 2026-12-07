#!/usr/bin/env python3
"""The wave gate for one service repo: refusals only (references/gate-script.md).

Usage: wave_gate.py REPO ID [--kind KIND] [--ref SHA]

The wave gate signs a wave's closeout pull request ({kind}/{id}-W{wave} into
feature/{id}) when the repo's wave_signoff is `gate` (.github/prayog/policy.json;
with `none` the closeout PR merges on its required checks, with `label` on
wave/accepted). The wave is the latest closeout's. check.py also runs the walk
(close-wave: closeout_lint on that closeout), the signed closeout and the drops.

Refuses:
  missing-closeout       no closeout, or an earlier wave without its closeout
  closeout-lint          an earlier wave's closeout fails closeout_lint
  shortcut-closeout      the closeout is a shortcut one (the shortcut has no wave gate)
  wave-signoff-not-gate  the repo's wave_signoff is none or label: nothing to sign here
  undropped-papers       the upstream gate's papers are still on the tree (its receipt);
                         the repair is /sign-gate <upstream> ID --repair
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closeout_lint as cl  # noqa: E402
import prayog_manifest as pm  # noqa: E402


def closeouts(item: str, repo: Path) -> dict[int, Path]:
    """{wave: path} of the item's closeouts in this repo."""
    out = {}
    for rel in pm.artifact_files("closeout", item, repo):
        m = cl.FILE.match(Path(rel).name)
        if m:
            out[int(m.group(1))] = repo / rel
    return out


def upstream_receipt(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """The upstream gate's receipt facts readable from the tree: its papers are dropped.
    (The attestation and digests are receipt.py's, read from the forge.)"""
    up = pm.gates()[gate].get("upstream")
    if not up or up not in pm.kind_path(kind):
        return []
    fix = pm.contract()["receipts"]["repair"].format(gate=up, id=item)
    drops, _ = pm.gate_drops(up, item, kind, repo)
    return [f"undropped-papers: {d} should have left with the {up} gate — repair: {fix}" for d in drops]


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
    m = pm.manifest(found[wave].read_text(encoding="utf-8"))[0] or {}
    if (m.get("handoff") or {}).get("outcome") == "shortcut":
        refuse.append(f"shortcut-closeout: W{wave} is a shortcut closeout; the shortcut goes task → integrate "
                      f"with no wave gate (/sign-gate integrate {item})")
    sign = cl.policy(repo)["wave_signoff"]
    if sign != "gate":
        how = "its required checks" if sign == "none" else f"{pm.contract()['wave_signoff']['label']} on the wave ticket"
        refuse.append(f"wave-signoff-not-gate: {repo.name}'s wave_signoff is {sign}: the closeout PR merges on "
                      f"{how}, with no wave sign (governance wave_signoff: gate to sign waves)")
    return refuse + upstream_receipt(item, kind, repo, gate)


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
