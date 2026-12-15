#!/usr/bin/env python3
"""prd_review.py — the owner's review of the promoted PRD (gap closure): what the chosen shape leaves open and
what the lanes after the prd gate will need, found on the facts so /resolve-decisions puts each to the owner.

Usage: prd_review.py docs/prd/<id>.md [--json]

Entries (each one question in the decision packet, `from: review <check> <ref>`):
  unowned-con        a con of the promote option the owner chose is not carried in the PRD: no callout
                     {source: promote, ref: "<q> <option>"} — choosing a shape accepts its cons knowingly
  reason-not-given   promote.why is an option letter or the option's own text, not the owner's reason
  rival-bet-missing  the promoted candidate is the red team's rival and the bet it rests on
                     (red_team.assumption) is not an assumption of the PRD
  moot-assumption    a closed assumption speaks of an item (a data flow, an exposure, an adjacent change,
                     an input) the other candidates had and the chosen shape dropped — moot here, or
                     still true for another reason
  guardrail-fit      (judgement, always when the PRD has a guardrail) does the guardrail measure the harm
                     this shape can cause
  later-lane         a refusal of the PRD at its gate (prd_lint --gate prd) the lanes after it rely on
Comments (the review summary, never asked): each assumption carried to a later lane — that lane checks it.

Review records (`review_problems`, run on the decision packet by questions_lint):
  unreviewed-gap     a sweep entry with no question in the packet's review (from: review <check> <ref>)
  bad-review-entry   a review question with no recommendation, or an option with no edit
  review-unrecorded  a resolved review the PRD does not record (manifest review: its cycle, every
                     answered entry by from, status resolved)
Exit 0 when the sweep finds nothing, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

ITEMS = ("data_flows", "exposures", "adjacent", "untrusted_input")
TEXT = ("data", "what", "line", "input")      # the field that names each item
STOP = {"that", "this", "with", "from", "into", "their", "there", "which", "while", "when", "where", "what",
        "will", "would", "does", "have", "been", "were", "only", "each", "every", "other", "than", "them", "they",
        "read", "used", "uses", "shown", "show", "kept", "keep", "stays", "about", "after", "before", "until"}


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{4,}", str(text).lower()) if w not in STOP}


def item_key(i: dict) -> str:
    return json.dumps({k: v for k, v in i.items() if k != "decision"}, sort_keys=True)


def repo_of(prd: Path) -> Path:
    return prd.resolve().parent.parent.parent


def candidates(repo: Path, iid: str) -> dict[int, dict]:
    """The item's PRD candidates: on disk, else as git last had them (promote drops them)."""
    out: dict[int, dict] = {}
    d = repo / "docs" / "prd" / iid
    for p in sorted(d.glob("*.md")) if d.is_dir() else []:
        if p.stem.isdigit():
            out[int(p.stem)] = pm.manifest(p.read_text(encoding="utf-8"))[0] or {}
    if out:
        return out
    rel = f"docs/prd/{iid}/"
    for ref in ("HEAD", f"{pm._git(repo, 'log', '-1', '--diff-filter=D', '--format=%H', 'HEAD', '--', rel) or ''}^"):
        if ref == "^":
            continue
        names = pm._git(repo, "ls-tree", "--name-only", ref, rel) or ""
        for name in names.splitlines():
            stem = Path(name).stem
            if stem.isdigit():
                out[int(stem)] = pm.manifest(pm._git(repo, "show", f"{ref}:{name}") or "")[0] or {}
        if out:
            return out
    return out


def promote_question(repo: Path, iid: str, q: str | None) -> dict | None:
    log = repo / "docs" / "readiness" / iid / "questions.md"
    if not (q and log.is_file()):
        return None
    return next((b for b in pm.question_blocks(log.read_text(encoding="utf-8")) if b["id"] == q), None)


def sweep(prd: Path) -> dict:
    """{entries: [{check, ref, kind, what}], comments: [str]} for the promoted PRD."""
    repo, iid = repo_of(prd), prd.stem
    m = pm.manifest(prd.read_text(encoding="utf-8"))[0] or {}
    promote = m.get("promote") if isinstance(m.get("promote"), dict) else {}
    callouts = [c for c in m.get("callouts") or [] if isinstance(c, dict)]
    asm = [a for a in m.get("assumptions") or [] if isinstance(a, dict)]
    entries: list[dict] = []

    q = promote_question(repo, iid, promote.get("q"))
    answer = str((q or {}).get("fields", {}).get("answer", "")).strip()
    letter = pm.chosen_option(answer) or next((o for o, t in ((q or {}).get("options") or {}).items()
                                              if answer and str(t or "").strip().startswith(answer[:60])), "")
    part = ((q or {}).get("option_parts") or {}).get(letter) or {}
    con = str(part.get("cons") or "").strip()
    if con and f"{promote.get('q')} {letter}" not in {str(c.get("ref")) for c in callouts if c.get("source") == "promote"}:
        entries.append({"check": "unowned-con", "ref": f"{promote.get('q')}-{letter}", "kind": "assumption",
                        "what": f"choosing option {letter} accepts its con, which the PRD does not carry: {con}"})
    why = str(promote.get("why") or "").strip()
    if promote and (re.fullmatch(r"\**[A-E]\**\.?", why) or (letter and why == str(((q or {}).get("options") or {}).get(letter) or "").strip())):
        entries.append({"check": "reason-not-given", "ref": str(promote.get("q")), "kind": "promote",
                        "what": f"promote.why is {why!r}, not the owner's reason for the choice"})

    report = repo / "docs" / "readiness" / iid / "report.md"
    rm = pm.manifest(report.read_text(encoding="utf-8"))[0] or {} if report.is_file() else {}
    rt = rm.get("red_team") if isinstance(rm.get("red_team"), dict) else {}
    if rt.get("verdict") == "RIVAL" and isinstance(promote.get("chosen_n"), int) and promote["chosen_n"] > 1:
        bet = str(rt.get("assumption") or "")
        ids = {a.get("id") for a in asm}
        named = set(re.findall(r"\bASM-\d+\b", bet))
        if bet and not (named & ids) and not any(words(bet) and words(bet) <= words(f"{a.get('from_outline')} "
                                                                                     f"{a.get('text')}") for a in asm):
            entries.append({"check": "rival-bet-missing", "ref": "red-team", "kind": "assumption",
                            "what": f"the rival rests on {bet!r}, which is not an assumption of the PRD"})

    live = {item_key(i) for k in ITEMS for i in m.get(k) or [] if isinstance(i, dict)}
    live_words = set().union(*[words(" ".join(str(i.get(t, "")) for t in TEXT))
                               for k in ITEMS for i in m.get(k) or [] if isinstance(i, dict)] or [set()])
    dropped = [i for c in candidates(repo, iid).values() for k in ITEMS for i in c.get(k) or []
               if isinstance(i, dict) and item_key(i) not in live]
    gone = set().union(*[words(" ".join(str(i.get(t, "")) for t in TEXT)) for i in dropped] or [set()]) - live_words
    for a in asm:
        if a.get("status") in (None, "open"):
            continue
        hit = sorted(words(f"{a.get('from_outline') or ''} {a.get('text') or ''}") & gone)
        if hit:
            entries.append({"check": "moot-assumption", "ref": str(a.get("id")), "kind": "assumption",
                            "what": f"{a.get('id')} ({a.get('status')}) speaks of {', '.join(hit)}, which this shape "
                                    f"dropped — moot here, or still true for another reason"})

    if isinstance((m.get("success") or {}).get("guardrail"), dict):
        entries.append({"check": "guardrail-fit", "ref": "success", "kind": "success",
                        "what": "does the guardrail measure the harm this shape can cause (judgement)"})
    import prd_lint
    for e in prd_lint.lint(prd, "prd"):
        entries.append({"check": "later-lane", "ref": e.split(":", 1)[0], "kind": "scope", "what": e})

    comments = [f"{a.get('id')} is carried to {(a.get('confirm_by') or {}).get('stage')}: "
                f"{(a.get('confirm_by') or {}).get('who')} checks it there" for a in asm if a.get("status") == "carried"]
    return {"entries": entries, "comments": comments}


def entry_from(e: dict) -> str:
    return f"review {e['check']} {e['ref']}"


REVIEW_REF = re.compile(r"^review ([a-z-]+) (\S+)$")


def review_problems(packet: Path, text: str, blocks: list[dict]) -> list[str]:
    """The packet's review entries cover the sweep, each is a real question, and a resolved review is in the PRD."""
    iid = packet.resolve().parent.name
    prd = packet.resolve().parent.parent.parent / "prd" / f"{iid}.md"
    review = [b for b in blocks if REVIEW_REF.match(str(b["fields"].get("from", "")))]
    if not prd.is_file():
        return []
    errs: list[str] = []
    asked = {b["fields"].get("from") for b in review}
    for e in sweep(prd)["entries"]:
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
                        f"the PRD{' (' + ', '.join(no_edit) + ' has none)' if no_edit else ''}")
    cycle = pm.packet_cycle(pm.packet_header(text))
    cur = [b for b in review if str(b["fields"].get("round", "")).strip() == str(cycle)]
    if cur and pm.packet_status(blocks, cycle) == "resolved":
        rec = (pm.manifest(prd.read_text(encoding="utf-8"))[0] or {}).get("review")
        rec = rec if isinstance(rec, dict) else {}
        have = {str(x.get("from")) for x in rec.get("entries") or [] if isinstance(x, dict)}
        miss = [b["fields"].get("from") for b in cur if b["fields"].get("from") not in have]
        if rec.get("status") != "resolved" or rec.get("cycle") != cycle or miss:
            errs.append(f"review-unrecorded: the review (cycle {cycle}) is resolved but docs/prd/{iid}.md does not "
                        f"record it — manifest review {{cycle: {cycle}, status: resolved, entries: [{{q, from, answer, "
                        f"on_behalf_of}}], comments}}" + (f"; missing {', '.join(miss)}" if miss else ""))
    return errs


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
        for c in out["comments"]:
            print(f"NOTE   {c}")
        if not out["entries"]:
            print("nothing found — the owner confirms the review in one line")
    return 1 if out["entries"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
