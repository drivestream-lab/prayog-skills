#!/usr/bin/env python3
"""prayog lint solution-gaps — the owner's review of the promoted solution (gap closure): what the chosen design
leaves open and what the lanes after the solution gate will need, found on the facts so /resolve-solution puts
each to the owner.

Usage: prayog lint solution-gaps docs/solution/<id>.md [--json]

Entries (each one question in the decision packet, `from: review <check> <ref>`):
  unowned-con        a con of the promote option the tech lead chose is not carried in the solution: no callout
                     {source: promote, ref: "<q> <option>"} — choosing a design accepts its cons knowingly
  reason-not-given   promote.why is an option letter or the option's own text, not the owner's reason
  later-lane         a refusal of the promoted solution (prayog lint solution) the contract and plan lanes rely
                     on — never owner-unfolded or review-unfolded: answers the fold applies
  open-assumption    an entry of the PRD's, the impact map's or the solution's register still open, or handed to
                     this lane and closed nowhere (the gate's assumption-open-at-gate; references/assumptions.md)
  open-spike         a spike not closed while an entry it closes is neither closed nor handed on (open-spike)
  assumed-rests-on   a question of the lane's logs whose recommendation rests on an `[assumed]` fact the
                     solution's register does not hold — register it, or check it now
Review records (`review_problems`, run on the decision packet by questions_lint):
  unreviewed-gap     a sweep entry with no question in the packet's review (from: review <check> <ref>)
  bad-review-entry   a review question with no recommendation, or an option with no edit
  review-unrecorded  a resolved review the solution does not record (manifest review: its cycle, every answered
                     entry by from, status resolved)
Exit 0 when the sweep finds nothing, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

FOLDS_OWNER = ("owner-unfolded", "review-unfolded")
REVIEW_REF = re.compile(r"^review ([a-z-]+) (\S+)$")


def promote_question(sol: Path, iid: str, q: str | None) -> dict | None:
    log = sol.resolve().parent / f"{iid}-questions.md"
    if not (q and log.is_file()):
        return None
    return next((b for b in pm.question_blocks(log.read_text(encoding="utf-8")) if b["id"] == q), None)


def sweep(sol: Path) -> dict:
    """{entries: [{check, ref, kind, what}], comments: [str]} for the promoted solution."""
    from prayog.rules.papers import solution as solution_lint
    iid = sol.stem
    m = pm.manifest(sol.read_text(encoding="utf-8"))[0] or {}
    promote = m.get("promote") if isinstance(m.get("promote"), dict) else {}
    callouts = [c for c in m.get("callouts") or [] if isinstance(c, dict)]
    entries: list[dict] = []
    q = promote_question(sol, iid, promote.get("q"))
    answer = str((q or {}).get("fields", {}).get("answer", "")).strip()
    letter = pm.chosen_option(answer) or next((o for o, t in ((q or {}).get("options") or {}).items()
                                              if answer and str(t or "").strip().startswith(answer[:60])), "")
    con = str((((q or {}).get("option_parts") or {}).get(letter) or {}).get("cons") or "").strip()
    if con and f"{promote.get('q')} {letter}" not in {str(c.get("ref")) for c in callouts if c.get("source") == "promote"}:
        entries.append({"check": "unowned-con", "ref": f"{promote.get('q')}-{letter}", "kind": "solution-choice",
                        "what": f"choosing option {letter} accepts its con, which the solution does not carry: {con}"})
    why = str(promote.get("why") or "").strip()
    if promote and (re.fullmatch(r"\**[A-E]\**\.?", why) or (letter and why == str(((q or {}).get("options") or {}).get(letter) or "").strip())):
        entries.append({"check": "reason-not-given", "ref": str(promote.get("q")), "kind": "solution-choice",
                        "what": f"promote.why is {why!r}, not the owner's reason for the choice"})
    for e in solution_lint.lint(sol):
        if e.startswith(FOLDS_OWNER):   # the owner's own answers, waiting for the fold: never a gap to ask
            continue
        entries.append({"check": "later-lane", "ref": e.split(":", 1)[0], "kind": "solution-design", "what": e})
    design = sol.resolve().parents[2]
    papers = pm.item_registers(iid, meta=pm.programme_meta(design), design=design)
    entries += [{"check": "open-assumption", "ref": e.split()[1], "kind": "solution-design", "what": e}
                for e in pm.open_at_gate("solution", papers)]
    entries += [{"check": "open-spike", "ref": e.split()[1], "kind": "solution-design", "what": e}
                for e in pm.open_spikes("solution", m, papers)]
    held = {str(a.get("assumption") or "").strip().lower() for a in m.get("assumptions") or [] if isinstance(a, dict)}
    for log in (design / "docs" / "impact" / f"{iid}-questions.md", design / "docs" / "solution" / f"{iid}-questions.md"):
        for b in pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []:
            for r in pm.rests_on(b["fields"].get("rests-on", ""))[0] if b["fields"].get("rests-on") else []:
                if r["status"] == "assumed" and r["fact"].strip().lower() not in held:
                    entries.append({"check": "assumed-rests-on", "ref": f"{log.stem}-{b['id']}",
                                    "kind": "solution-design",
                                    "what": f"{log.name} {b['id']} rests on {r['fact']!r} [assumed], which the "
                                            f"solution's register does not hold — register it, or check it now"})
    return {"entries": entries, "comments": []}


def entry_from(e: dict) -> str:
    return f"review {e['check']} {e['ref']}"


def promoted_paper(packet: Path) -> Path:
    """The promoted solution the packet (docs/solution/{id}-decisions.md) is resolved on: docs/solution/{id}.md."""
    p = packet.resolve()
    return p.parent / f"{p.name.removesuffix('-decisions.md')}.md"


def review_problems(packet: Path, text: str, blocks: list[dict], paper: Path | None = None, find=None) -> list[str]:
    """The packet's review entries cover the sweep, each is a real question, and a resolved review is in the
    paper (the promoted solution; another gate's review passes its own paper and sweep)."""
    sol = paper or promoted_paper(packet)
    find = find or sweep
    review = [b for b in blocks if REVIEW_REF.match(str(b["fields"].get("from", "")))]
    if not sol.is_file():
        return []
    errs: list[str] = []
    asked = {b["fields"].get("from") for b in review}
    for e in find(sol)["entries"]:
        if entry_from(e) not in asked:
            errs.append(f"unreviewed-gap: {e['check']} {e['ref']} — {e['what']} — has no review question "
                        f"(from: {entry_from(e)}) in the packet")
    for b in review:
        f = b["fields"]
        if pm.blank(f.get("recommendation")):
            errs.append(f"bad-review-entry: {b['id']} has no recommendation (the option first, and why)")
        no_edit = [o for o, p in (b.get("option_parts") or {}).items() if pm.blank(p.get("edit"))]
        if not b.get("option_parts") or no_edit:
            errs.append(f"bad-review-entry: {b['id']} options need an edit column — what each option changes in "
                        f"the paper{' (' + ', '.join(no_edit) + ' has none)' if no_edit else ''}")
    cycle = pm.packet_cycle(pm.packet_header(text))
    cur = [b for b in review if str(b["fields"].get("round", "")).strip() == str(cycle)]
    if cur and pm.packet_status(blocks, cycle) == "resolved":
        rec = (pm.manifest(sol.read_text(encoding="utf-8"))[0] or {}).get("review")
        rec = rec if isinstance(rec, dict) else {}
        have = {str(x.get("from")) for x in rec.get("entries") or [] if isinstance(x, dict)}
        miss = [b["fields"].get("from") for b in cur if b["fields"].get("from") not in have]
        if rec.get("status") != "resolved" or rec.get("cycle") != cycle or miss:
            errs.append(f"review-unrecorded: the review (cycle {cycle}) is resolved but {sol.name} "
                        f"does not record it — manifest review {{cycle: {cycle}, status: resolved, entries: [{{q, "
                        f"from, answer}}], comments}}" + (f"; missing {', '.join(miss)}" if miss else ""))
    return errs


def run(argv: list[str], find, doc: str) -> int:
    """A gate review's sweep CLI: one paper, its entries (or --json), exit 1 when it finds any."""
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(doc)
        return 2
    out = find(Path(args[0]))
    if "--json" in argv:
        print(json.dumps(out, indent=2))
    else:
        for e in out["entries"]:
            print(f"ENTRY  {entry_from(e)} ({e['kind']}): {e['what']}")
        if not out["entries"]:
            print("nothing found — the owner confirms the review in one line")
    return 1 if out["entries"] else 0


def main(argv: list[str]) -> int:
    return run(argv, sweep, __doc__)
