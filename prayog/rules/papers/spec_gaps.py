#!/usr/bin/env python3
"""prayog lint spec-gaps — the owner's review of the spec before its gate (gap closure): everything still open
across the item that the spec gate would refuse, found on the facts so /resolve-spec puts each to the owner
(references/assumptions.md).

Usage: prayog lint spec-gaps docs/spec/<id>/spec.md [--json]

Entries (each one question in the spec's decision packet, `from: review <check> <ref>`):
  open-assumption    an entry of a register of the item's signed papers or of this repo's work-manifest still
                     open, or handed to a lane up to spec and closed nowhere (assumption-open-at-gate)
  open-spike         a spike of the solution not closed while an entry it closes is open (open-spike)
  open-question      a question of a log the spec gate drops with no answer — a default not yet accepted counts
  assumed-rests-on   a question whose recommendation rests on an `[assumed]` fact the work-manifest's register
                     does not hold — register it, or check it now
Review records (`review_problems`, run on the decision packet by questions_lint):
  unreviewed-gap, bad-review-entry, review-unrecorded — as solution-gaps, on the spec's manifest `review`
Exit 0 when the sweep finds nothing, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import solution_gaps

KIND = "spec-assumption"


def sweep(spec: Path) -> dict:
    """{entries: [{check, ref, kind, what}], comments: [str]} for one repo's spec of the item."""
    from prayog.rules.gates import spec as spec_gate
    item, repo = spec.parent.name, spec.resolve().parents[3]
    entries = [{"check": "open-assumption" if e.startswith("assumption") else "open-spike", "ref": e.split()[1],
                "kind": KIND, "what": e} for e in spec_gate.nothing_open("spec", item, repo, [repo])]
    register = (pm.json_doc(spec.parent / "manifest.yaml")[0] or {}).get("assumptions") or []
    held = {str(a.get("assumption") or "").strip().lower() for a in register if isinstance(a, dict)}
    for rel in pm.gate_question_logs("spec", item):
        log = repo / rel
        for b in pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []:
            ref = f"{log.parent.parent.name}-{log.stem}-{b['id']}"
            if pm.blank(b["fields"].get("answer")):
                entries.append({"check": "open-question", "ref": ref, "kind": KIND,
                                "what": f"{rel} {b['id']} ({b['fields'].get('question') or 'no question text'}) "
                                        f"has no answer"})
            for r in pm.rests_on(b["fields"].get("rests-on", ""))[0] if b["fields"].get("rests-on") else []:
                if r["status"] == "assumed" and r["fact"].strip().lower() not in held:
                    entries.append({"check": "assumed-rests-on", "ref": ref, "kind": KIND,
                                    "what": f"{rel} {b['id']} rests on {r['fact']!r} [assumed], which the "
                                            f"work-manifest's register does not hold — register it, or check it now"})
    return {"entries": entries, "comments": []}


entry_from = solution_gaps.entry_from


def promoted_paper(packet: Path) -> Path:
    """The spec the packet (docs/spec/{id}/decisions.md) is resolved on: docs/spec/{id}/spec.md."""
    return packet.resolve().parent / "spec.md"


def review_problems(packet: Path, text: str, blocks: list[dict]) -> list[str]:
    """The packet's review entries cover the sweep, each is a real question, and a resolved review is in the
    spec."""
    return solution_gaps.review_problems(packet, text, blocks, paper=promoted_paper(packet), find=sweep)


def main(argv: list[str]) -> int:
    return solution_gaps.run(argv, sweep, __doc__)
