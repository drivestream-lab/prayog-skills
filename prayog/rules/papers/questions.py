#!/usr/bin/env python3
"""Validate a questions log (references/question-message.md; contract records.question).

Usage: prayog lint questions docs/readiness/{id}/questions.md [...]
       prayog lint questions docs/readiness/{id}/decisions.md   (a decision packet: the rules below, and its own)

The log is what `prayog ask record` writes (never typed by hand): each `## Q{n}` block is a
list of `- field: value` lines, and `- options:` is a markdown table with the columns
option | text | pros | cons (plus closes on an assumption question), one row per option,
the option letter in bold. The fields come from the contract (records.question.fields).
Structure only; the judge rates the content.

Findings:
  short-question       a question block is missing a contract field
  thin-option          fewer than two options, or an option row without its pros and cons cells
  bare-recommendation  recommendation is a letter with no why
  bad-rests-on         rests-on does not name each fact the recommendation
                       depends on as `<fact> [<status>]` (status from the
                       contract's assumption_evidence; an observed fact names
                       its source)
  unnamed-id           an id cited without its name on first mention (a person
                       reads these; references/ids.md names every prefix)
  missing-kind         a question names no decision kind
  bad-kind             a kind outside the contract, or one the log's lane does not ask
  bad-field            blocks is not true/false, applies-to is not candidate
                       numbers, or recommendation names no option
  role-answered-choice answered-by is not owner, acting or policy, and not the role that checked a fact
                       (an assumption question asked to it, closed confirmed or refuted with checked-by)
  unnamed-dependency   a `blocked` question does not name its dependency in
                       `blocks` (an item, task, pull request or repo it waits on)
  bad-escalation-kind  the loop's escalation question (the one its judge's report
                       names, or a question past the loop's cap plus the owner's
                       extension) names a kind that is not an escalation kind of
                       that lane — it is an escalation whatever its label
  policy-answered-escalation  an escalation (an `escalation: true` kind, or a
                       loop's escalation question) answered by policy or by
                       whoever is acting; only its owner answers it in person
                       (answered-by: owner)
  untargeted           a question with no meta `targets:` naming the ids it clears (an ASM, an OPQ, a decision
                       PDC / SLD / SDC, or a rubric row); a review entry's target is its `from`, and an
                       intake question (an ops-lane kind: triage) makes the item, so it has none
  bad-target           a target that is none of those, or an id the item's papers in this repo do not define (an
                       answered question of an earlier round is history: its ids may since be closed)
  unregistered-assumed a rests-on fact marked `[assumed]` that does not name its entry in the lane paper's
                       assumptions register (`[assumed: ASM-nn]`, references/assumptions.md)
  not-a-close          an `assumption` question option that is not a close
  unchecked-close      an assumption answered confirmed or refuted with no `checked-by:`
                       (who checked it, and the source)
                       (confirmed, refuted, accepted-risk, overridden)
  checkable-accepted   an `assumption` question asked to someone who can check it
                       (meta asked-to) that offers an accepted-risk close
  grouped-close        an answered `assumption` question targeting several ASMs without
                       meta `item-closes:` giving each its own close (ASM-11=confirmed,
                       ASM-01=open); `evidence:` may be one per ASM the same way
  no-confirm-option    an `assumption` question on a checkable fact (meta evidence:
                       none) without both a confirmed and a refuted option
  unrouted-check       the same question names no `asked-to` (who checks the fact:
                       the ASM's confirm_by.who)
  bad-numbering        `Q{n} of {total}` headings: ids not in order, a total
                       below its id, totals that differ inside one round or
                       shrink, or a final total below the number of questions

A decision packet (a gate's `packet` artifact, contract decision_packet) also:
  bad-packet-header    no `- status:` (packet_status), `- cycle:` or `- checked-at:` line
                       above the first question, or a cycle with no entries
  packet-status-drift  the status line differs from what the cycle's entries say
  bad-packet-entry     an entry without `from` (`<artifact> Q<n>`, where it was answered)
                       or `provisional` (the answer given for the owner)
  not-owner-answer     an entry answered or sent back by anyone but its owner
  batched-owner-decision
                       an owner decision (ask: always) that does not hold the packet
                       (blocks: true): only on-fail defaults are accepted together
  roots-not-first      a root decision (decision_packet.roots) after another entry
  packet-over-cap      more owner decisions than decision_packet.cap and the packet does
                       not open with a scope-change question recommending a smaller phase
  send-back-limit      a send-back past decision_packet.send_backs (the way out is the
                       loop's escalation)
  fact-in-packet       an entry from a question its checker answered (a fact, answered-by the role
                       asked): the packet holds the owner's choices (roots, policy, the objective) and
                       the facts the PM brings from an outside party (brought-by), never a checked fact;
                       packet-over-cap counts the choices only
  resolve-before-promote
                       a gate whose review is of the promoted paper (gates.<gate>.review: the
                       pm lane's prd gate, the solution gate): an owner's answer in the packet's
                       current cycle while the promoted paper does not exist — the owner resolves
                       after promote (checked by the lane's resolve step, never by the judge
                       collecting the packet)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm


# the id is global; "i of k" counts within the round the heading names
ROUND_HEAD = re.compile(r"^##\s+Q(\d+)\s+[—–-]\s+.+?\s+·\s+round\s+(\d+),\s+(\d+)\s+of\s+(\d+)\s*$", re.M)


def round_numbering(text: str, blocks: list[dict]) -> list[str]:
    """The rc.9 heading `## Q{id} — {title} · round {r}, {i} of {k}`: ids run on, rounds only go up (a round's
    questions sit together), the heading's round is the question's, and i counts 1.. within the round with
    k never below i nor shrinking."""
    errs: list[str] = []
    heads = [tuple(int(x) for x in m.groups()) for m in ROUND_HEAD.finditer(text)]
    prev = (0, 0, 0, 0)
    for (n, rnd, i, k), b in zip(heads, blocks):
        if n != prev[0] + 1:
            errs.append(f"bad-numbering: Q{n} follows Q{prev[0]}; ids run on without gaps across rounds")
        if str(b["fields"].get("round", "")).strip() not in ("", str(rnd)):
            errs.append(f"bad-numbering: Q{n}'s heading says round {rnd}, its record says round {b['fields']['round']}")
        if rnd < prev[1]:
            errs.append(f"bad-numbering: Q{n} is round {rnd} after round {prev[1]}; rounds only go up")
        same = rnd == prev[1]
        if i != (prev[2] + 1 if same else 1):
            errs.append(f"bad-numbering: Q{n} is {i} of round {rnd}; it should be {prev[2] + 1 if same else 1}")
        if k < i or (same and k < prev[3]):
            errs.append(f"bad-numbering: Q{n} '{i} of {k}' — k is the round's questions known, never below i or "
                        f"shrinking")
        prev = (n, rnd, i, k)
    return errs


def rounds_go_up(blocks: list[dict]) -> list[str]:
    """Whatever the heading, a log's rounds never go down (a walk recorded Q6–Q8 as round 4 after Q5's
    round 5)."""
    errs, top = [], 0
    for b in blocks:
        m = re.match(r"\d+", str(b["fields"].get("round", "")))
        if not m:
            continue
        r = int(m.group(0))
        if r < top:
            errs.append(f"bad-numbering: {b['id']} is round {r} after round {top}; rounds only go up")
        top = max(top, r)
    return errs


def numbering(text: str, blocks: list[dict]) -> list[str]:
    """One heading form: `## Q{id} — {title} · round {r}, {i} of {k}`."""
    other = [m.group(1) for m in re.finditer(r"^##\s+(Q\d+)\b", text, re.M)
             if not ROUND_HEAD.match(text, m.start())]
    errs = [f"bad-numbering: {q} heading must read `## Q{{id}} — {{title}} · round {{r}}, {{i}} of {{k}}` "
            f"(references/question-message.md § Numbering)" for q in other]
    if ROUND_HEAD.search(text):
        errs += round_numbering(text, blocks)
    return errs


def _lane(text: str, path: Path) -> str:
    """The asker's lane: the log's `lane:` stamp, else the lane of the skill that produces the
    artifact at this path (a spec questions log is the spec lane's, a task record the build lane's)."""
    return pm.frontmatter(text).get("lane") or pm.producer_lane(path) or "pm"


def lint(path: Path, review: bool = True) -> list[str]:
    """review=False: a lane judge reading the packet it collects into (the gate's review entries are
    /resolve-decisions', checked by it and by the gate)."""
    text = path.read_text(encoding="utf-8")
    blocks = pm.question_blocks(text)
    lane = _lane(text, path)
    loop = pm.loop_node(lane)
    report = pm.loop_report(path, loop) if loop else {}
    arts = pm.contract()["artifacts"]   # a lane that writes candidates ({n}) asks per candidate (applies-to)
    candidates = any(arts.get(a, {}).get("n-max") for v in pm.contract()["nodes"].values() if v.get("lane") == lane
                     for a in v.get("produces") or [])
    errs: list[str] = numbering(text, blocks)
    fm = pm.frontmatter(text)
    art = pm.artifact_at(path)
    writers = [k for k, v in pm.contract()["skills"].items() if art and art in (v.get("produces") or [])]
    if writers and fm.get("skill"):  # the stamp prayog ask writes on a new log: a skill that writes this paper
        errs += pm.check_stamp(fm, fm["skill"] if fm["skill"] in writers else writers[0])
    known, register = pm.lane_ids(path)
    rows = set(pm.check_rows(*pm.contract()["ids"]["checks"]))
    current = current_round(blocks)
    for q in blocks:
        qid, fields, opts = q["id"], q["fields"], q["options"]
        # an answered question of an earlier round is history: its targets were defined when it was recorded,
        # and a later revise may close them (a settled OPQ is replaced everywhere it was cited)
        settled = qid not in current and not pm.blank(fields.get("answer"))
        errs += target_problems(q, None if settled else known, rows)
        errs += [f"unregistered-assumed: {qid} rests on {r['fact']!r} [assumed] — name its entry in the lane "
                 f"paper's assumptions register (`[assumed: ASM-nn]`, references/assumptions.md); an assumed fact "
                 f"never disappears with the answer" for r in pm.rests_on(fields.get("rests-on", ""))[0]
                 if r["status"] == "assumed" and not (pm.id_ok("ASM", r["source"])
                                                      and (register is None or r["source"] in register))]
        missing = [f for f in pm.contract()["question_fields"] if f not in fields and f not in ("kind", "answered-by")]
        if missing:
            errs.append(f"short-question: {qid} lacks {', '.join(missing)}")
        if len(opts) < 2:
            errs.append(f"thin-option: {qid} has {len(opts)} option(s); needs at least two")
        parts = q.get("option_parts") or {}
        for o in opts:
            if not ((parts.get(o) or {}).get("pros") and (parts.get(o) or {}).get("cons")):
                errs.append(f"thin-option: {qid} option {o} lacks its pros and cons (the options table's pros and cons cells)")
        rec = fields.get("recommendation", "")
        m = re.match(r"^([A-E])\b\s*[—\-:]?\s*(.*)$", rec)
        if rec and not m:
            errs.append(f"bad-field: {qid} recommendation names no option")
        elif m and len(m.group(2).split()) < 4:
            errs.append(f"bare-recommendation: {qid} recommendation has no why")
        elif m and opts and m.group(1) not in opts:
            errs.append(f"bad-field: {qid} recommends {m.group(1)}, which is not an option")
        if "rests-on" in fields:
            errs += [f"{e} ({qid})" for e in pm.rests_on(fields["rests-on"])[1]]
        if fields.get("kind") == "assumption":  # each option decides how the assumption closes, never "keep it open"
            closes = set(pm.vocab("assumption_status"))
            offered = {o: (parts.get(o) or {}).get("closes") for o in opts}
            if not pm.blank(fields.get("asked-to")) and "accepted-risk" in offered.values():
                errs.append(f"checkable-accepted: {qid} is asked to {fields['asked-to']}, so the fact can be checked "
                            f"before the gate: no option closes it accepted-risk (a bet only real use settles). The "
                            f"PM brings the answer — confirmed / refuted, declared on the party's behalf — or it "
                            f"waits (`open`, answered acting) in the decision packet for /resolve-decisions")
            evs = pm.per_item(fields.get("evidence")) or {"": fields.get("evidence")}
            ev = "none" if "none" in evs.values() else next(iter(evs.values()))
            if any(v not in pm.vocab("assumption_evidence") for v in evs.values()):
                errs.append(f"bad-field: {qid} is an assumption question; meta `evidence:` is the ASM's evidence "
                            f"({', '.join(pm.vocab('assumption_evidence'))}), or one per assumption "
                            f"(`ASM-11=observed, ASM-01=none`)")
            elif ev == "none":  # a checkable fact: whoever can check it answers, and it can come back either way
                if not {"confirmed", "refuted"} <= set(offered.values()):
                    errs.append(f"no-confirm-option: {qid} closes a checkable fact (evidence none) without both a "
                                f"confirmed and a refuted option; checking it is the first choice")
                if pm.blank(fields.get("asked-to")):
                    errs.append(f"unrouted-check: {qid} closes a checkable fact; meta `asked-to:` names who checks "
                                f"it (the ASM's confirm_by.who), not only the PM")
            chose = pm.chosen_close(q)
            outside = re.sub(r"docs/prd/\S+|\b" + pm.PRODUCT_ID + r"\b", "",
                             fields.get("checked-by") or "")
            if chose in ("confirmed", "refuted") and "docs/prd/" in (fields.get("checked-by") or "") \
                    and not re.search(r"[\w-]+/[\w./-]+|https?://", outside):
                errs.append(f"unchecked-close: {qid} closes its assumption {chose} citing only the PRD itself in "
                            f"`checked-by:` — a candidate's own decision is not evidence for the assumption it rests "
                            f"on; cite a source outside it, or close it overridden")
            elif chose in ("confirmed", "refuted") and pm.blank(fields.get("checked-by")):
                errs.append(f"unchecked-close: {qid} closes its assumption {chose}, but meta `checked-by:` does not "
                            f"name who checked it and the source (a repo path, a contract, data); a decision with "
                            f"no check is overridden, and a code fact is asked of whoever can read the code")
            cited = sorted({t for t in pm.targets(fields) if t.startswith("ASM-")}, key=pm.id_key)
            if len(cited) > 1 and not pm.blank(fields.get("answer")):  # a grouped question: one close per item
                ic = pm.item_closes(q)
                missing = [a for a in cited if a not in ic]
                wrong = [f"{a}={v}" for a, v in ic.items() if v not in closes | {"open"}]
                if missing or wrong:
                    errs.append(f"grouped-close: {qid} closes {', '.join(cited)} together; meta `item-closes:` "
                                f"records each one's close (`{cited[0]}=confirmed, {cited[1]}=open`)"
                                f"{'; missing ' + ', '.join(missing) if missing else ''}"
                                f"{'; not a close ' + ', '.join(wrong) if wrong else ''}")
            for o in opts:
                c = (parts.get(o) or {}).get("closes")
                if c not in closes:
                    errs.append(f"not-a-close: {qid} option {o} closes {c!r} — an assumption question's options are "
                                f"its closes ({', '.join(sorted(closes, key=pm.id_key))}), each with its impact; meta "
                                f"`closes: A=confirmed, …`")
        if "applies-to" in fields and not re.fullmatch(r"\d+(\s*,\s*\d+)*", fields["applies-to"]):
            errs.append(f"bad-field: {qid} applies-to must be candidate numbers (e.g. 1 or 1, 2)"
                        if candidates else f"bad-field: {qid} applies-to is 1 here (one document, no candidates)")
        said = " ".join([fields.get("question", ""), fields.get("scenario", ""), " ".join(opts.values()),
                         fields.get("example", ""), fields.get("recommendation", "")])
        named = pm.unnamed_ids(said)
        if named:
            errs.append(f"unnamed-id: {qid} cites {', '.join(named)} without its name on first mention — "
                        f"{pm.name_them(named)}")
        if not fields.get("kind"):
            errs.append(f"missing-kind: {qid} names no decision kind (kind: <a contract decision kind>)")
        else:
            errs += [f"{e} ({qid})" for e in pm.kind_problems(fields["kind"], lane)]
        dep = pm.dependency_field(fields.get("kind", ""))
        if dep and not pm.names_dependency(fields):
            errs.append(f"unnamed-dependency: {qid} is a {fields['kind']} question; {dep} names what it waits on "
                        f"(an item, task, pull request or repo), not {fields.get(dep) or 'nothing'!r}")
        elif not dep and "blocks" in fields and fields["blocks"].lower() not in ("true", "false"):
            errs.append(f"bad-field: {qid} blocks must be true or false")
        errs += pm.answered_by_problems(q)
        errs += pm.escalation_problems(fields, qid, capped_loop=capped(fields, loop, report, qid))
        errs += pm.policy_problems(fields, qid)
    for b in blocks:  # the owner answered on a role's behalf (a declaration): a role the registry lacks warns
        pm.role_warning(str(b["fields"].get("declared-by") or ""), f"{b['id']} declared-by")
    if art in pm.packet_artifacts().values():
        errs += pm.packet_problems(path, text, blocks)
        for g in pm.contract()["gates"].values():  # the gate's review (gap closure) is answered in this packet
            if review and isinstance(g, dict) and g.get("packet") == art and g.get("review"):
                errs += pm.rule(g["review"]).review_problems(path, text, blocks)
                errs += resolved_before_promote(path, text, blocks, g)
    return errs


def current_round(blocks: list[dict]) -> set[str]:
    """The questions of the log's current round: the trailing run of blocks that share the last block's round and
    candidate (applies-to). A log's rounds follow one another in order, so a later stage's round 1 after an
    earlier stage's round 2 is still the current one."""
    key = lambda q: (str(q["fields"].get("round", "")).strip(), str(q["fields"].get("applies-to", "")).strip())
    run: set[str] = set()
    for q in reversed(blocks):
        if run and key(q) != key(blocks[-1]):
            break
        run.add(q["id"])
    return run


def target_problems(q: dict, known: set[str] | None, rows: set[str]) -> list[str]:
    """Each question names what it clears (`targets:`), and each target is an unknown of the item's papers: an
    assumption register entry, an open question, a decision, or a rubric row (references/question-message.md
    § Targets). A review entry (`from: review <check> <ref>`) is targeted by its `from`."""
    qid, fields = q["id"], q["fields"]
    if pm.REVIEW_FROM.match(str(fields.get("from", ""))) or \
            (pm.decision_kind(str(fields.get("kind") or "")) or {}).get("lane") == "ops":
        return []   # a review entry is targeted by its `from`; an intake question makes the item, no paper yet
    got = pm.targets(fields)
    if not got:
        return [f"untargeted: {qid} names no `targets:` — the ids it clears (an ASM, an OPQ, a decision, a rubric "
                f"row); a question that clears no named unknown is not asked"]
    errs = []
    for t in got:
        kind = t.split("-", 1)[0] if "-" in t else ""
        if t in rows:
            continue
        if kind not in pm.TARGET_KINDS:
            errs.append(f"bad-target: {qid} targets {t}, which is not an assumption, open question, decision or "
                        f"rubric row")
        elif known is not None and t not in known:
            errs.append(f"bad-target: {qid} targets {t}, which the item's papers do not define")
    return errs


def resolved_before_promote(path: Path, text: str, blocks: list[dict], g: dict) -> list[str]:
    """A gate with a review of the promoted paper (the pm lane's prd gate, the solution gate): the owner resolves
    its packet and the review in one sitting after promote, so an owner's answer in the current cycle needs the
    promoted paper (the review module's promoted_paper)."""
    promoted = pm.rule(g["review"]).promoted_paper(path)
    cur = pm.packet_current(blocks, pm.packet_cycle(pm.packet_header(text)))
    mine = [b["id"] for b in cur if b["fields"].get("answered-by") == "owner"
            and not (pm.blank(b["fields"].get("answer")) and pm.blank(b["fields"].get("send-back")))]
    if not mine or promoted.is_file():
        return []
    return [f"resolve-before-promote: {', '.join(mine)} answered by the owner while "
            f"{promoted.relative_to(pm.docs_root(path)).as_posix()} does not exist — the owner resolves the packet "
            f"after promote, with the review of the promoted paper; until then each entry stays open"]


def capped(fields: dict, loop: str | None, report: dict | None = None, qid: str | None = None) -> str | None:
    """The loop node when the question is raised on that loop as its owner's: the escalation question its judge's
    report names (escalation.q), or a question past the loop's effective cap (max-rounds plus the rounds the owner
    granted), its round counted as the judge counts it (a staged judge's round_at: within the stage). A routine
    question of the cap round, or of a granted round, stays routine. A round the report does not record yet is
    not past the cap (the judge's own check holds the cap when it does)."""
    rnd = re.match(r"\d+", fields.get("round", ""))
    if not (loop and rnd):
        return None
    report = report or {}
    esc = report.get("escalation") if isinstance(report.get("escalation"), dict) else {}
    if qid and esc.get("q") == qid:
        return loop
    r = int(rnd.group(0))
    validator = (pm.contract()["nodes"].get(loop) or {}).get("validator")
    mod = pm.rule(validator) if validator else None
    if hasattr(mod, "round_at"):
        at = mod.round_at(report, r)
        if at is None:
            return None
        r, extra = at
    else:
        extra = pm.granted([h for h in report.get("history") or [] if isinstance(h, dict)
                            and isinstance(h.get("round"), int) and h["round"] < r])
    return loop if r > pm.loop_cap(loop) + extra else None
