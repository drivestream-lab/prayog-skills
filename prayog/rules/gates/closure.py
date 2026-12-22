"""The closure gate for one item: refusals only (references/gate-script.md).

Usage: prayog gate closure REPO ID [--kind KIND] [--ref SHA]

In the solution-design repo, closure releases the item's contract versions: every ledger claim of the item moves from
`claims` to `released` (docs/contracts/ledger.yaml) in the closure pull request, with its published record. A
repo without the ledger has nothing to release.

Refuses:
  unreleased-claim      the ledger still holds a claim of this item: move it to released
  unpublished-release   a released row of this item has no published record: a version nobody signed was never
                        delivered — drop the row from the ledger instead (the item stopped before its contract gate)
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import solution as solution_lint


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    refuse = []
    for c in solution_lint.ledger_claims(repo):
        if str(c.get("item")) == item:
            refuse.append(f"unreleased-claim: {c.get('api')} v{c.get('version')} ({c.get('contract')}) is still "
                          f"claimed by {item} in docs/contracts/ledger.yaml — closure moves it to released")
    for c in solution_lint.ledger_rows(repo, "released"):
        pub = c.get("published")
        if str(c.get("item")) == item and (not isinstance(pub, dict) or pm.blank(pub.get("commit"))):
            refuse.append(f"unpublished-release: {c.get('api')} v{c.get('version')} ({c.get('contract')}) is "
                          f"released with no published record — a version never signed is dropped, not released")
    return refuse
