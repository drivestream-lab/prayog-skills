#!/usr/bin/env python3
"""prayog lint prd-review — the owner's review of the promoted PRD (gap closure): what the chosen shape leaves open and
what the lanes after the prd gate will need, found on the facts so /resolve-decisions puts each to the owner.

Usage: prayog lint prd-review docs/prd/<id>.md [--json]

Entries (each one question in the decision packet, `from: review <check> <ref>`):
  unowned-con        a con of the promote option the owner chose is not carried in the PRD: no callout
                     {source: promote, ref: "<q> <option>"} — choosing a shape accepts its cons knowingly
  reason-not-given   promote.why is an option letter or the option's own text, not the owner's reason
  rival-bet-missing  the promoted candidate is the red team's rival and the bet it rests on
                     (red_team.assumption) is not an assumption of the PRD
  moot-assumption    a closed assumption belongs to what the chosen shape dropped, matched by its ASM id
                     (never by shared words): an item (a data flow, an exposure, an adjacent change, an input)
                     only the other candidates had names it, it is the bet of a rival the owner did not
                     choose (red_team.assumption), or another candidate's kill assumption the chosen PRD
                     does not hold as its own — moot here, or still true for another reason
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
from pathlib import Path

from prayog import manifest as pm

ITEMS = ("data_flows", "exposures", "adjacent", "untrusted_input")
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


ASM = re.compile(r"\bASM-\d+\b")


def moot_reason(a: dict, m: dict, repo: Path, iid: str, promote: dict, rt: dict) -> str:
    """Why an assumption belongs to what the chosen shape dropped, by its id; '' when nothing ties it there."""
    aid = str(a.get("id") or "")
    live = {item_key(i) for k in ITEMS for i in m.get(k) or [] if isinstance(i, dict)}
    cands = candidates(repo, iid)
    chosen = promote.get("chosen_n")
    for c in cands.values():
        for k in ITEMS:
            for i in c.get(k) or []:
                if isinstance(i, dict) and item_key(i) not in live and aid in ASM.findall(json.dumps(i)):
                    return f"is named by a {k.replace('_', ' ')} item another candidate had"
    if rt.get("verdict") == "RIVAL" and chosen == 1 and aid in ASM.findall(str(rt.get("assumption") or "")):
        return "is the bet of the red team's rival, not chosen"
    own_kill = bool(a.get("kills_shape"))
    for n, c in cands.items():
        if n != chosen and not own_kill and any(isinstance(x, dict) and x.get("id") == aid and x.get("kills_shape")
                                                for x in c.get("assumptions") or []):
            return f"is candidate {n}'s kill assumption"
    return ""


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
        if bet and not (named & ids) and not any(words(bet) and words(bet) <= words(f"{' '.join(map(str, fo if isinstance(fo := a.get('from_outline'), list) else [fo]))} "
                                                                                     f"{a.get('text')}") for a in asm):
            entries.append({"check": "rival-bet-missing", "ref": "red-team", "kind": "assumption",
                            "what": f"the rival rests on {bet!r}, which is not an assumption of the PRD"})

    for a in asm:
        why = moot_reason(a, m, repo, iid, promote, rt)
        if why and a.get("status") not in (None, "open"):
            entries.append({"check": "moot-assumption", "ref": str(a.get("id")), "kind": "assumption",
                            "what": f"{a.get('id')} ({a.get('status')}) {why}, which this shape dropped — moot "
                                    f"here, or still true for another reason"})

    if isinstance((m.get("success") or {}).get("guardrail"), dict):
        entries.append({"check": "guardrail-fit", "ref": "success", "kind": "success",
                        "what": "does the guardrail measure the harm this shape can cause (judgement)"})
    from prayog.rules.papers import prd as prd_lint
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
                        f"declared_by}}], comments}}" + (f"; missing {', '.join(miss)}" if miss else ""))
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
