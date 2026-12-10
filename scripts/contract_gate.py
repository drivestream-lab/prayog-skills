"""The contract gate for one contract version, in its provider repo: refusals only (references/gate-script.md).

Usage: contract_gate.py REPO ID [--kind KIND] [--ref SHA] [--contract CTR-nn]

REPO is the provider repo root (the meta clone beside it). One gate per contract the
solution names that this repo provides. The provider's design decider and every
consumer repo's design decider sign it (gates.contract.consumers_sign; enforced by
policy-gate and attest.py); this script refuses what the files show.

Refuses:
  missing-artifact      a contract this repo provides, or its review, is missing
  contract-lint / review-lint   a validator fails
  review-not-pass       the review recommends findings
  envelope-mismatch     the contract's version, consumers or breaking differ from the signed solution
  unclaimed-version     the ledger does not hold this item's claim for the version
  solution-unchecked    no meta clone beside the repo to read the solution and ledger from
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contract_lint  # noqa: E402
import contract_review_lint  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import solution_lint  # noqa: E402


def dropped_copy(repo: Path, rel: str) -> Path | None:
    """A paper this branch dropped (the provider signed first: consumers_sign), as it stood before the drop —
    a later signer checks the same review the first one did. None when it was never dropped here."""
    import subprocess
    import tempfile
    def git(*a: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout.strip()
    sha = git("log", "-1", "--format=%H", "--diff-filter=D", "--", rel)
    if not sha:
        return None
    text = git("show", f"{sha}^:{rel}")
    if not text:
        return None
    tmp = Path(tempfile.mkdtemp()) / Path(rel).name
    tmp.write_text(text + "\n", encoding="utf-8")
    return tmp


def meta_clone(repo: Path, item: str) -> Path | None:
    for d in sorted(repo.parent.iterdir()):
        if (d / "docs" / "solution" / f"{item}.md").is_file():
            return d
    return None


def gate(item: str, kind: str, repo: Path, gate: str, instance: dict | None = None) -> list[str]:
    meta = meta_clone(repo, item)
    if meta is None:
        return [f"solution-unchecked: no meta clone beside {repo.name} with docs/solution/{item}.md — clone it "
                f"beside this repo on its integration branch and re-run"]
    sol = pm.manifest((meta / "docs" / "solution" / f"{item}.md").read_text(encoding="utf-8"))[0] or {}
    mine = [c for c in sol.get("contracts") or [] if isinstance(c, dict)
            and str(c.get("provider")).split("/")[-1] == repo.name
            and (not instance or c.get("id") == instance.get("contract"))]
    if instance and not mine:
        return [f"not-provided-here: the signed solution has no {instance.get('contract')} provided by {repo.name}"]
    claims = {(str(c.get("contract")), str(c.get("version")), str(c.get("item")))
              for c in solution_lint.ledger_claims(meta)}
    refuse: list[str] = []
    for env in mine:
        cid, v = env["id"], env["version"]
        path = repo / "contracts" / cid / f"v{v}" / "contract.md"
        review = repo / "docs" / "contracts" / item / f"{cid}-review.md"
        if not review.is_file():
            review = dropped_copy(repo, str(review.relative_to(repo))) or review
        missing = [str(p.relative_to(repo)) if p.is_relative_to(repo) else p.name
                   for p in (path, review) if not p.is_file()]
        if missing:
            refuse.append(f"missing-artifact: {', '.join(missing)}")
            continue
        refuse += [f"contract-lint: {e}" for e in contract_lint.lint(path)]
        refuse += [f"review-lint: {e}" for e in contract_review_lint.lint(review)]
        action = ((pm.manifest(review.read_text(encoding="utf-8"))[0] or {}).get("recommend") or {}).get("action")
        if action != "pass":
            refuse.append(f"review-not-pass: the {cid} review recommends {action!r}")
        m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
        for key in ("version", "breaking"):
            if m.get(key) != env.get(key):
                refuse.append(f"envelope-mismatch: {cid} {key} is {m.get(key)!r}; the signed solution says "
                              f"{env.get(key)!r} — revise the solution, or the contract")
        if sorted(map(str, m.get("consumers") or [])) != sorted(map(str, env.get("consumers") or [])):
            refuse.append(f"envelope-mismatch: {cid} consumers {m.get('consumers')} differ from the solution's "
                          f"{env.get('consumers')}")
        if (cid, str(v), item) not in claims:
            refuse.append(f"unclaimed-version: the ledger holds no claim of {item} on {cid} v{v}")
    return refuse


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
