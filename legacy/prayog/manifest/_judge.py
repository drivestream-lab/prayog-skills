"""Judges' rows and reasons, and the owner's decision packet."""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'PACKET_REF', 'PACKET_HEAD', 'REVIEW_FROM', 'packet_artifacts', 'node_packet', 'packet_header',
    'packet_cycle', 'packet_current', 'packet_status', 'chosen_option', 'packet_changed', 'lane_answers',
    'owner_answers_owed', 'lane_packet', 'packet_resolver', 'owner_unresolved', 'review_unresolved', 'unresolved_before_judged', 'packet_owed', 'packet_unfolded', 'packet_problems', 'acceptance_problems', 'judge_rows', 'reason_problems',
    'judge_close', 'chosen_close', 'source_files', 'JUDGE_BRIEF', 'brief_ok',
    'judge_context', 'item_closes', 'per_item', 'answered_by_problems', 'checker_answered',
]


PACKET_REF = re.compile(r"^([a-z][a-z-]*) (Q\d+)$")


PACKET_HEAD = ("status", "cycle", "checked-at")


REVIEW_FROM = re.compile(r"^review [a-z-]+ \S+$")   # a review entry (gates.<gate>.review): `review <check> <ref>`


def packet_artifacts() -> dict[str, str]:
    """gate → the artifact its owner resolves before it (gates.<gate>.packet, decision_packet)."""
    return {g: v["packet"] for g, v in pm.contract()["gates"].items() if isinstance(v, dict) and v.get("packet")}


def node_packet(node: str) -> str | None:
    """The packet artifact this node writes (a lane judge), or None."""
    made = (pm.contract()["nodes"].get(node) or {}).get("produces") or []
    return next((a for a in packet_artifacts().values() if a in made), None)


def packet_header(text: str) -> dict[str, str]:
    """The packet's `- status:` / `- cycle:` / `- checked-at:` lines, above its first question."""
    head = re.split(r"^##\s+Q\d+\b", pm.body(text), maxsplit=1, flags=re.M)[0]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^-[ \t]*([a-z-]+):[ \t]*(.*)$", head, re.M)
            if m.group(1) in PACKET_HEAD}


def packet_cycle(header: dict) -> int:
    return int(header["cycle"]) if str(header.get("cycle", "")).isdigit() else 0


def packet_current(blocks: list[dict], cycle: int) -> list[dict]:
    """The entries of the packet's current cycle (each cycle is one round of the log)."""
    return [b for b in blocks if str(b["fields"].get("round", "")).strip() == str(cycle)]


def packet_status(blocks: list[dict], cycle: int) -> str:
    """What the current cycle's entries say: any sent back → sent-back; any unanswered → awaiting-owner."""
    cur = packet_current(blocks, cycle)
    if any(not pm.blank(b["fields"].get("send-back")) for b in cur):
        return "sent-back"
    if any(pm.blank(b["fields"].get("answer")) for b in cur):
        return "awaiting-owner"
    return "resolved"


def chosen_option(text: str) -> str:
    """The option letter an answer or a provisional answer leads with ('' for the owner's own words)."""
    m = re.match(r"^\**([A-E])\**(?:\b|$)", str(text or "").strip())
    return m.group(1) if m else ""


def packet_changed(entry: dict) -> bool:
    """The owner's answer is not the provisional one: another option, their own words, or a send-back."""
    f = entry["fields"]
    if not pm.blank(f.get("send-back")):
        return True
    if pm.blank(f.get("answer")):
        return False
    mine = chosen_option(f.get("answer"))
    return not mine or mine != chosen_option(f.get("provisional"))


def _one_contract(art: str, rel: str, iid: str, contract: str) -> bool:
    """A file of a per-contract artifact ({contract} in its path) belongs to the given contract ('' = any)."""
    tpl = str(pm.contract()["artifacts"][art]["path"])
    return not contract or "{contract}" not in tpl or rel == tpl.replace("{id}", iid).replace("{contract}", contract)


def lane_answers(repo: Path, iid: str, lane: str, contract: str = "") -> list[dict]:
    """Every answered question of the item in the lane's papers (its question logs, and the `questions` of its
    manifests — the outline's), the packet excepted: [{ref, kind, answered_by}]. The ref is `<artifact> Q<n>`.
    `contract`: only that contract's papers (a lane with one paper per contract)."""
    packets = set(packet_artifacts().values())
    out: list[dict] = []
    for node, n in pm.contract()["nodes"].items():
        if n.get("lane") != lane:
            continue
        for art in n.get("produces") or []:
            if art in packets or art not in pm.contract()["artifacts"]:
                continue
            for rel in pm.artifact_files(art, iid, repo):
                if not _one_contract(art, rel, iid, contract):
                    continue
                text = (repo / rel).read_text(encoding="utf-8")
                if "question" in art:
                    out += [{"ref": f"{art} {b['id']}", "kind": b["fields"].get("kind", ""),
                             "answered_by": b["fields"].get("answered-by") or "owner",
                             "waits": (b["fields"].get("kind") == "assumption"
                                       and (chosen_close(b) == "open" or "open" in item_closes(b).values()))
                                      or not pm.blank(b["fields"].get("brought-by"))}
                            for b in pm.question_blocks(text) if not pm.blank(b["fields"].get("answer"))]
                    continue
                for q in pm.artifact_doc(repo / rel).get("questions") or []:
                    if isinstance(q, dict) and isinstance(q.get("id"), str) and not pm.blank(q.get("answer")):
                        out.append({"ref": f"{art} {q['id']}", "kind": "",
                                    "answered_by": q.get("answered_by") or "owner",
                                    "waits": not pm.blank(q.get("brought_by"))})
    seen: set[str] = set()
    return [a for a in out if not (a["ref"] in seen or seen.add(a["ref"]))]


def same_role(a: str, b: str) -> bool:
    norm = lambda w: re.sub(r"[\s_-]+", " ", str(w or "").strip().lower())   # noqa: E731
    return bool(norm(a)) and norm(a) == norm(b)


def checker_answered(block: dict) -> bool:
    """A fact answered by the role that checks it: an assumption question closed confirmed or refuted, with who
    checked it and the source (`checked-by`), recorded as that role's answer (`answered-by: <asked-to>`) — a fact,
    never an owner decision: it never waits in the packet (references/decision-packet.md)."""
    f = block["fields"]
    return f.get("kind") == "assumption" and same_role(f.get("answered-by"), f.get("asked-to")) \
        and chosen_close(block) in ("confirmed", "refuted") and not pm.blank(f.get("checked-by"))


def answered_by_problems(block: dict) -> list[str]:
    """`answered-by` is owner, acting or policy (references/question-message.md § Who answers), or — for a fact
    its checker closed — the checking role (`role-answered-choice` otherwise)."""
    by = str(block["fields"].get("answered-by") or "").strip()
    if not by or by in pm.answered_by() or checker_answered(block):
        return []
    return [f"role-answered-choice: {block['id']} is answered by {by!r} — a role answers only the fact it checks "
            f"(an assumption question asked to it, closed confirmed or refuted with `checked-by:`); every other "
            f"answer is the owner's, acting or by policy ({', '.join(pm.answered_by())})"]


def owner_answers_owed(repo: Path, iid: str, lane: str, contract: str = "") -> list[dict]:
    """The lane's owner decisions someone other than the owner answered (acting, policy), and the answers the owner
    brings later from an outside party (an assumption closed `open`, or any question with `brought-by`): each waits
    in the packet for its owner. A question with no kind is a challenge check's (an outline's): the owner's."""
    out = []
    for a in lane_answers(repo, iid, lane, contract):
        dk = pm.decision_kind(a["kind"]) or {}
        if (a["answered_by"] == "owner" and not a.get("waits")) or dk.get("escalation") \
                or a["answered_by"] not in pm.answered_by():   # a fact its checker answered: never owed
            continue
        if not a["kind"] or dk.get("ask") in ("always", "on-fail"):
            out.append(a)
    return out


def packet_problems(path: Path, text: str, blocks: list[dict]) -> list[str]:
    """The decision packet's own rules (decision_packet): its header, every entry the owner's, owner
    decisions never batched, roots first, the cap, and the send-back limit."""
    errs: list[str] = []
    dp = pm.contract()["decision_packet"]
    head = packet_header(text)
    cycle = packet_cycle(head)
    if head.get("status") not in pm.vocab("packet_status") or cycle < 1 or pm.blank(head.get("checked-at")):
        errs.append(f"bad-packet-header: the packet opens with `- status:` ({', '.join(pm.vocab('packet_status'))}), "
                    f"`- cycle:` (1, 2, …) and `- checked-at:` (when its facts were checked)")
        return errs
    now = packet_status(blocks, cycle)
    if head["status"] != now:
        errs.append(f"packet-status-drift: status is {head['status']}, its entries say {now}")
    cur = packet_current(blocks, cycle)
    if not cur:
        errs.append(f"bad-packet-header: cycle {cycle} has no entries (each cycle is one round of the packet)")
    roots, seen_other = set(dp["roots"]), None
    slots = pm.path_slots(path)
    facts = {a["ref"] for a in lane_answers(pm.docs_root(path), str(slots.get("id") or ""),
                                            str(pm.producer_lane(path) or ""), slots.get("contract") or "")
             if a["answered_by"] not in pm.answered_by()} if slots.get("id") else set()
    for b in blocks:
        f, qid = b["fields"], b["id"]
        review = REVIEW_FROM.match(str(f.get("from", "")))   # the owner's review: asked, never answered for them
        if not review and (not PACKET_REF.match(str(f.get("from", ""))) or pm.blank(f.get("provisional"))):
            errs.append(f"bad-packet-entry: {qid} names `from` (the question it was answered in: `<artifact> Q<n>`) "
                        f"and `provisional` (the answer given for the owner)")
        if (not pm.blank(f.get("answer")) or not pm.blank(f.get("send-back"))) and f.get("answered-by") != "owner":
            errs.append(f"not-owner-answer: {qid} is answered by {f.get('answered-by') or 'nobody named'}; only "
                        f"its owner answers the packet (answered-by: owner)")
        if str(f.get("from", "")) in facts:
            errs.append(f"fact-in-packet: {qid} is {f['from']}, a fact its checker answered (answered-by the role "
                        f"asked, closed with checked-by) — the packet holds the owner's choices, never a checked fact")
        dk = pm.decision_kind(str(f.get("kind", ""))) or {}
        if dk.get("ask") == "always" and str(f.get("blocks", "")).lower() != "true":
            errs.append(f"batched-owner-decision: {qid} is an owner decision ({f.get('kind')}); it holds the "
                        f"packet (blocks: true) and is answered on its own, never accepted with the defaults")
    for b in cur:
        if b["fields"].get("kind") in roots:
            if seen_other:
                errs.append(f"roots-not-first: {b['id']} ({b['fields'].get('kind')}) comes after {seen_other}; "
                            f"the roots ({', '.join(dp['roots'])}) are decided first")
        elif seen_other is None:
            seen_other = b["id"]
    owner_now = [b for b in cur if str(b["fields"].get("blocks", "")).lower() == "true"   # choices: a brought
                 and pm.blank(b["fields"].get("brought-by"))]                              # fact is not one
    if len(owner_now) > dp["cap"] and (not cur or cur[0]["fields"].get("kind") != "scope-change"):
        errs.append(f"packet-over-cap: {len(owner_now)} owner decisions in one packet (cap {dp['cap']}); the "
                    f"packet opens with a scope-change question recommending a smaller phase")
    if cycle > dp["send_backs"] and any(not pm.blank(b["fields"].get("send-back")) for b in cur):
        errs.append(f"send-back-limit: cycle {cycle} is past the {dp['send_backs']} send-backs; the owner's way "
                    f"out is the loop's escalation (promote, cut to what is ready, or stop)")
    return errs


def acceptance_problems(accepted: list[dict], paper: Path | None, stage: str, answered: dict[str, dict]) -> list[str]:
    """#206 rule 3: a failing row the owner accepts is recorded as accepted, never as a pass or an override —
    it names the owner's question, answered in person (answered-by: owner), and a reason; and it is copied into
    the signed paper's callouts ({source: <stage>, ref: <row>, what, effect, accepted_by}) so it outlives the
    review the gate drops."""
    errs: list[str] = []
    refs = {str(co.get("ref")) for co in (pm.artifact_doc(paper).get("callouts") or [] if paper and paper.is_file() else [])
            if isinstance(co, dict) and co.get("source") == stage}
    for a in accepted:
        rid, q = str(a.get("id") or a.get("row")), str(a.get("question") or a.get("q") or "")
        if q not in answered:
            errs.append(f"unanswered-acceptance: {rid} is accepted but names no answered question of its owner ({q or 'none'})")
        elif str(answered[q].get("answered-by") or "").strip() != "owner":
            errs.append(f"policy-answered-acceptance: {rid} rests on {q}, answered-by "
                        f"{answered[q].get('answered-by')!r}; only its owner accepts a failing row, in person")
        if pm.blank(a.get("reason") or a.get("risk")):
            errs.append(f"bad-manifest: accepted {rid} needs the owner's reason")
        if rid not in refs:
            errs.append(f"uncopied-acceptance: copy accepted {rid} into {paper.name if paper else 'the signed paper'}'s "
                        f"callouts as {{source: {stage}, ref: {rid}, what, effect, accepted_by}} — the review is dropped "
                        f"at the gate, the paper is not")
    return errs


# a judge launched from the author's chat gets exactly this and nothing more: the author's context must not reach it
JUDGE_BRIEF = "Run /{skill} {args}{at}. Read only the files your read scope allows; you have no other context."
JUDGE_AT = " in the repo at <path>"  # the one variable part: where the repo is (a judge that does not start in it)


def brief_ok(brief: str, skill: str, args: str, at: str | None = None) -> bool:
    """The brief is exactly the fixed sentence, with the repo location the record names in `judge.at` (one path,
    no spaces) — compared as strings, never matched as a pattern."""
    if at is not None and (not str(at).strip() or len(str(at).split()) != 1):
        return False
    want = JUDGE_BRIEF.format(skill=skill, args=args, at=JUDGE_AT.replace("<path>", str(at)) if at else "")
    return " ".join(str(brief or "").split()) == want


def judge_context(m: dict, skill: str, args: str) -> list[str]:
    """A judge runs in another context than the author's (#246 D13, D14): `judge {mode: new-chat | sub-agent,
    brief, at?}`, and a sub-agent's brief is exactly JUDGE_BRIEF (`leaked-brief`)."""
    judge = m.get("judge") if isinstance(m.get("judge"), dict) else {}
    if judge.get("mode") not in pm.vocab("judge_mode"):
        return [f"leaked-brief: judge.mode must be one of {pm.vocab('judge_mode')} — it runs in a new chat or "
                f"a sub-agent, never in the author's context"]
    if judge["mode"] == "sub-agent" and not brief_ok(judge.get("brief"), skill, args, judge.get("at")):
        return [f"leaked-brief: a sub-agent's brief is exactly "
                f"{JUDGE_BRIEF.format(skill=skill, args=args, at=JUDGE_AT)!r}, with the repo location named in "
                f"judge.at (or neither); anything more carries the author's context"]
    return []


def source_files(m: dict, repo: Path) -> list[Path]:
    """The files of a paper's `sources` that exist in this repo or a clone beside it."""
    out = []
    for s in m.get("sources") or []:
        if isinstance(s, dict) and s.get("path") and ".." not in Path(str(s["path"])).parts:
            p = pm.source_repo(repo, s.get("repo")) / str(s["path"])
            if p.is_file():
                out.append(p)
    return out


def judge_rows(m: dict, rows: tuple[str, ...], review: Path, paper_art: str, stage: str) -> tuple[dict, list[str]]:
    """A judge's rows: each PASS, FAIL or ACCEPTED (the owner accepts a failing row) with a quote read back — it
    occurs verbatim in a source paper, or the row cites the code it rests on (`evidence`, read back with git);
    returns {row: verdict} and the findings, the acceptance problems included."""
    errs, got = [], {}
    repo = pm.docs_root(review)
    papers = " ".join(" ".join(p.read_text(encoding="utf-8", errors="replace").split())
                      for p in source_files(m, repo))
    for rid in rows:
        r = next((x for x in m.get("rows") or [] if isinstance(x, dict) and str(x.get("id")) == rid), {})
        quote = " ".join(str(r.get("quote") or "").split())
        if r.get("verdict") not in ("PASS", "FAIL", "ACCEPTED") or not quote:
            errs.append(f"missing-row: {rid} needs a PASS / FAIL / ACCEPTED verdict and a quote from the files")
        elif isinstance(r.get("evidence"), dict):
            errs += pm.citation_problems(repo.parent, [r["evidence"]], rid)
        elif quote not in papers:
            errs.append(f"unquoted-verdict: {rid} quote {quote[:60]!r} does not occur verbatim in a source paper "
                        f"(sources) — quote the file, or cite the code it rests on (evidence)")
        got[rid] = r.get("verdict")
    accepted = [x for x in m.get("rows") or [] if isinstance(x, dict) and x.get("verdict") == "ACCEPTED"]
    if accepted:
        src = next((s for s in m.get("sources") or [] if isinstance(s, dict) and s.get("artifact") == paper_art), {})
        paper = repo / str(src["path"]) if src.get("path") else None
        errs += acceptance_problems(accepted, paper, stage, pm.answered_questions(repo, str(m.get("item") or "")))
    return got, errs


def reason_problems(m: dict, rows: tuple[str, ...]) -> list[str]:
    """A judge's recommend.reasons: each {id, text, rows} names the rows it rests on (a field, not a phrase)."""
    rs = (m.get("recommend") or {}).get("reasons")
    if not isinstance(rs, list) or not rs:
        return ["unnumbered-reasons: recommend.reasons needs [{id, text, rows}, ...]"]
    return [f"unanchored-reason: reason {r.get('id') if isinstance(r, dict) else r} names no rows "
            f"(rows: [{rows[0]}, …])" for r in rs
            if not (isinstance(r, dict) and r.get("text") and r.get("rows") and set(map(str, r["rows"])) <= set(rows))]


def judge_close(m: dict, rows: tuple[str, ...], skill: str, want: str, by: str = "the rows",
                stage: str | None = None) -> list[str]:
    """The end every row judge shares: reasons anchored to rows, recommend.action is what the rows (and the
    judge's own extra facts: `by`) require, and the handoff carries the outcome (at the workflow stage the judge
    ran in, for a staged judge)."""
    errs = reason_problems(m, rows)
    got = (m.get("recommend") or {}).get("action")
    if got != want:
        errs.append(f"wrong-next-step: recommend.action is {got!r}; {by} require {want!r}")
    return errs + pm.check_handoff(m, skill, (m.get("handoff") or {}).get("outcome"), stage=stage)


def chosen_close(block: dict) -> str:
    """The close an answered assumption question chose: its option's `closes` cell, or the meta `closes:` map."""
    letter = chosen_option(block["fields"].get("answer", ""))
    cell = ((block.get("option_parts") or {}).get(letter) or {}).get("closes")
    if cell:
        return cell
    got = dict(x.strip().split("=", 1) for x in (block["fields"].get("closes") or "").split(",") if "=" in x)
    return got.get(letter, "")


def item_closes(block: dict) -> dict[str, str]:
    """A grouped assumption question's answer, one close per assumption: meta `item-closes: ASM-11=confirmed,
    ASM-01=open` (walk 216, L9). Empty when the question closes one assumption through its chosen option."""
    raw = str(block["fields"].get("item-closes") or "")
    return {k.strip(): v.strip() for k, _, v in (p.partition("=") for p in raw.split(",")) if k.strip() and v.strip()}


def per_item(raw: str) -> dict[str, str]:
    """`ASM-11=observed, ASM-01=none` → {ASM-11: observed, ASM-01: none}; a plain value → {}."""
    return {k.strip(): v.strip() for k, eq, v in (p.partition("=") for p in str(raw or "").split(","))
            if eq and k.strip()}


def lane_packet(gate: str, iid: str, repo: Path, contract: str = "") -> Path | None:
    """The gate's decision packet (gates.<gate>.packet) for the item (and contract), or None when the gate has
    none. The path whether or not the file exists."""
    art = packet_artifacts().get(gate)
    if not art:
        return None
    return repo / str(pm.contract()["artifacts"][art]["path"]).replace("{id}", iid).replace("{contract}", contract)


def packet_owed(gate: str, iid: str, repo: Path, contract: str = "") -> list[str]:
    """The refs of the lane's owner decisions answered for the owner (acting, policy) that are not in the gate's
    packet: each must wait there for its owner (decision_packet). The judge writes them before it hands over."""
    packet = lane_packet(gate, iid, repo, contract)
    if packet is None:
        return []
    text = packet.read_text(encoding="utf-8") if packet.is_file() else ""
    have = {b["fields"].get("from") for b in pm.question_blocks(text)}
    return [a["ref"] for a in owner_answers_owed(repo, iid, pm.contract()["gate_lanes"][gate], contract)
            if a["ref"] not in have]


def packet_resolver(gate: str) -> str:
    """The step the owner resolves the gate's packet in: the lane's own (its handoff_from is the packet — the pm
    lane's /resolve-decisions, the solution lane's /resolve-solution), else /resolve-decisions."""
    art = packet_artifacts().get(gate)
    return next((n for n, v in pm.contract()["nodes"].items() if art and v.get("handoff_from") == art),
                "resolve-decisions")


def review_unresolved(live: Path, item: str, gate: str) -> list[str]:
    """The owner reviewed the promoted paper (gap closure, gates.<gate>.review): its manifest records a resolved
    review, and every gap the sweep finds now was asked in it. The record lives in the paper, so it holds after
    the packet drops."""
    script = (pm.gates().get(gate) or {}).get("review")
    if not script or not live.is_file():
        return []
    sweep = pm.rule(script)
    rv = (pm.manifest(live.read_text(encoding="utf-8"))[0] or {}).get("review")
    rv = rv if isinstance(rv, dict) else {}
    found = sweep.sweep(live)["entries"]
    who = packet_resolver(gate)
    if rv.get("status") != "resolved":
        what = "; ".join(f"{e['check']} {e['ref']}" for e in found) or "nothing found — confirm it in one line"
        return [f"review-unresolved: the owner has not reviewed the promoted paper {live.name} ({len(found)} "
                f"entr{'y' if len(found) == 1 else 'ies'}: {what}) — /{who} {item}, a human skill: the owner, in "
                f"person"]
    asked = {str(x.get("from")) for x in rv.get("entries") or [] if isinstance(x, dict)}
    return [f"review-unresolved: {sweep.entry_from(e)} — {e['what']} — is not in the owner's review; run "
            f"/{who} {item} again" for e in found if sweep.entry_from(e) not in asked]


def unresolved_before_judged(gate: str, own: str, repo: Path, live: Path, paper: str) -> list[str]:
    """The promoted paper (`live`, the `paper` it is: "PRD", "solution") is judged after its owner resolved the
    packet and reviewed it (the packet's resolve step, after promote): the gate refuses nothing on the owner's
    answers or the review now, and no packet cycle opened after the one the owner resolved."""
    errs = []
    packet = lane_packet(gate, own, repo)
    if packet is not None and packet.is_file():   # the owner resolved once; this judge asks the owner in session
        text = packet.read_text(encoding="utf-8")
        cycle = pm.packet_cycle(pm.packet_header(text))
        rv = (pm.manifest(live.read_text(encoding="utf-8"))[0] or {}).get("review") if live.is_file() else None
        seen = rv.get("cycle") if isinstance(rv, dict) and isinstance(rv.get("cycle"), int) else None
        if seen is not None and cycle > seen and pm.packet_status(pm.question_blocks(text), cycle) != "resolved":
            errs.append(f"promoted-packet-cycle: the decision packet has cycle {cycle} open after the owner "
                        f"resolved cycle {seen} — on the promoted {paper} a new owner decision is asked of the owner "
                        f"in this session and answered in the question log, never a new cycle")
    return errs + [f"judged-before-resolved: {e} — the promoted {paper} is judged once the owner has resolved"
                   for e in owner_unresolved(own, repo, gate) + review_unresolved(live, own, gate)]


def owner_unresolved(item: str, repo: Path, gate: str, contract: str = "") -> list[str]:
    """The gate's decision packet (decision_packet) is resolved, and every owner decision someone answered for
    the owner has the owner's own answer in it. No packet and nothing answered for the owner: nothing owed."""
    packet = lane_packet(gate, item, repo, contract)
    if packet is None:
        return []
    text = packet.read_text(encoding="utf-8") if packet.is_file() else ""
    blocks = pm.question_blocks(text)
    out = []
    status = packet_header(text).get("status")
    if packet.is_file() and status != "resolved":
        out.append(f"owner-decisions-unresolved: the decision packet is {status or 'without a status'} — the owner "
                   f"resolves it (/{packet_resolver(gate)}, {packet.relative_to(repo).as_posix()})")
    mine = {b["fields"].get("from") for b in blocks
            if b["fields"].get("answered-by") == "owner" and not pm.blank(b["fields"].get("answer"))}
    owed = [a["ref"] for a in owner_answers_owed(repo, item, pm.contract()["gate_lanes"][gate], contract)
            if a["ref"] not in mine]
    if owed:
        out.append(f"owner-decisions-unresolved: {', '.join(owed)} answered for the owner (acting or policy) with "
                   f"no owner's answer in the decision packet")
    return out


def packet_unfolded(gate: str, iid: str, repo: Path, folded, contract: str = "") -> list[str]:
    """The packet entries whose owner's answer changed the provisional one (another option, their own words, a
    send-back) and that the author has not folded (`folded: [Q<n>]` in its manifest): the judge sends them back."""
    packet = lane_packet(gate, iid, repo, contract)
    if packet is None or not packet.is_file():
        return []
    done = {str(q) for q in folded or []}
    return [b["id"] for b in pm.question_blocks(packet.read_text(encoding="utf-8"))
            if packet_changed(b) and b["id"] not in done]
