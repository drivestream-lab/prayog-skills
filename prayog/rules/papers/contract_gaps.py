#!/usr/bin/env python3
"""prayog lint contract-gaps — the owner's review of a contract before its gate (gap closure): what is still open
on it, found on the facts so /resolve-decisions puts each to the owner (references/assumptions.md).

Usage: prayog lint contract-gaps contracts/<id>-<CTR>/v<n>/contract.md [--json]

Entries (each one question in the contract's decision packet, `from: review <check> <ref>`):
  open-assumption    an entry of the contract's register (or one handed to the contract lane) still open
                     (assumption-open-at-gate)
  open-question      a question in the contract's log (docs/contracts/<id>/<CTR>-questions.md) with no answer —
                     a default not yet accepted counts
Review records (`review_problems`, run on the decision packet by questions_lint):
  unreviewed-gap     a sweep entry with no question in the packet's review (from: review <check> <ref>)
  bad-review-entry   a review question with no recommendation, or an option with no edit
  review-unrecorded  a resolved review the contract does not record (manifest review: its cycle, every answered
                     entry by from, status resolved)
Exit 0 when the sweep finds nothing, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import solution_gaps

ASM = re.compile(r"^assumption-open-at-gate: (\S+)")


def sweep(contract: Path) -> dict:
    """{entries: [{check, ref, kind, what}], comments: [str]} for one contract version."""
    from prayog.rules.gates import contract as contract_gate
    m = pm.manifest(contract.read_text(encoding="utf-8"))[0] or {}
    item, cid = str(m.get("item")), str(m.get("contract"))
    repo = contract.resolve().parents[3]
    design = contract_gate.design_solution(repo, item)[0]
    papers = pm.item_registers(item, meta=pm.programme_meta(design) if design else None, design=design,
                               contracts=[contract])
    entries = [{"check": "open-assumption", "ref": ASM.match(e).group(1), "kind": "contract-scope", "what": e}
               for e in pm.open_at_gate("contract", papers)]
    log = repo / "docs" / "contracts" / item / f"{cid}-questions.md"
    if log.is_file():
        entries += [{"check": "open-question", "ref": b["id"], "kind": b["fields"].get("kind") or "contract-scope",
                     "what": f"{b['id']} ({b['fields'].get('question') or 'no question text'}) has no answer"}
                    for b in pm.question_blocks(log.read_text(encoding="utf-8")) if pm.blank(b["fields"].get("answer"))]
    return {"entries": entries, "comments": []}


entry_from = solution_gaps.entry_from


def promoted_paper(packet: Path) -> Path:
    """The contract the packet (docs/contracts/{id}/{CTR}-decisions.md) is resolved on: its newest version in the
    provider repo (contracts/{id}-{CTR}/v<n>/contract.md)."""
    p = packet.resolve()
    item, cid, repo = p.parent.name, p.name.removesuffix("-decisions.md"), p.parents[3]
    home = repo / "contracts" / f"{item}-{cid}"
    versions = sorted((int(d.name[1:]), d) for d in home.glob("v*") if d.name[1:].isdigit()) if home.is_dir() else []
    return (versions[-1][1] if versions else home / "v1") / "contract.md"


def review_problems(packet: Path, text: str, blocks: list[dict]) -> list[str]:
    """The packet's review entries cover the sweep, each is a real question, and a resolved review is in the
    contract."""
    return solution_gaps.review_problems(packet, text, blocks, paper=promoted_paper(packet), find=sweep)


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    out = sweep(Path(args[0]))
    if "--json" in argv:
        print(json.dumps(out, indent=2))
    else:
        for e in out["entries"]:
            print(f"ENTRY  {entry_from(e)} ({e['kind']}): {e['what']}")
        if not out["entries"]:
            print("nothing found — the owner confirms the review in one line")
    return 1 if out["entries"] else 0
