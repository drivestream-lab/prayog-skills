#!/usr/bin/env python3
"""Validate a questions log (references/question-message.md; contract records.question).

Usage: questions_lint.py docs/readiness/{id}/questions.md [...]
       questions_lint.py docs/readiness/{id}/decisions.md   (a decision packet: the rules below, and its own)

The log is what `ask.py record` writes (never typed by hand): each `## Q{n}` block is a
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
                       numbers, recommendation names no option, or answered-by
                       is not owner, acting or policy
  unnamed-dependency   a `blocked` question does not name its dependency in
                       `blocks` (an item, task, pull request or repo it waits on)
  bad-escalation-kind  a question raised on the lane's capped loop (round at the
                       loop's max-rounds) names a kind that is not an escalation
                       kind of that lane — it is an escalation whatever its label
  policy-answered-escalation  an escalation (an `escalation: true` kind, or a
                       question raised on a capped loop) answered by policy or by
                       whoever is acting; only its owner answers it in person
                       (answered-by: owner)
  not-a-close          an `assumption` question option that is not a close
  unchecked-close      an assumption answered confirmed or refuted with no `checked-by:`
                       (who checked it, and the source)
                       (confirmed, refuted, accepted-risk, overridden)
  checkable-accepted   an `assumption` question asked to someone who can check it
                       (meta asked-to) that offers an accepted-risk close
  kept-open            an assumption question answered `open` by anyone but acting
                       (open only waits in the decision packet for the owner)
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
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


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


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    blocks = pm.question_blocks(text)
    lane = _lane(text, path)
    loop = pm.loop_node(lane)
    readiness = path.resolve().parent.parent.name == "readiness"
    errs: list[str] = numbering(text, blocks)
    fm = pm.frontmatter(text)
    art = pm.artifact_at(path)
    skill = next((k for k, v in pm.contract()["skills"].items() if art and art in (v.get("produces") or [])), None)
    if skill and fm.get("skill"):  # the stamp ask.py writes on a new log
        errs += pm.check_stamp(fm, skill)
    for q in blocks:
        qid, fields, opts = q["id"], q["fields"], q["options"]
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
            ev = fields.get("evidence")
            if ev not in pm.vocab("assumption_evidence"):
                errs.append(f"bad-field: {qid} is an assumption question; meta `evidence:` is the ASM's evidence "
                            f"({', '.join(pm.vocab('assumption_evidence'))})")
            elif ev == "none":  # a checkable fact: whoever can check it answers, and it can come back either way
                if not {"confirmed", "refuted"} <= set(offered.values()):
                    errs.append(f"no-confirm-option: {qid} closes a checkable fact (evidence none) without both a "
                                f"confirmed and a refuted option; checking it is the first choice")
                if pm.blank(fields.get("asked-to")):
                    errs.append(f"unrouted-check: {qid} closes a checkable fact; meta `asked-to:` names who checks "
                                f"it (the ASM's confirm_by.who), not only the PM")
            chose = pm.chosen_close(q)
            if chose == "open" and fields.get("answered-by") != "acting":
                errs.append(f"kept-open: {qid} keeps its assumption open on an {fields.get('answered-by') or 'unnamed'} "
                            f"answer — `open` only waits in the decision packet: an acting answer the owner brings "
                            f"at /resolve-decisions; the owner's own answer closes it")
            outside = re.sub(r"docs/prd/\S+|\b(?:PDC|REQ|SCP|CAP|MSG|STA|ASM|OPQ)-\d+\b", "",
                             fields.get("checked-by") or "")
            if chose in ("confirmed", "refuted") and "docs/prd/" in (fields.get("checked-by") or "") \
                    and not re.search(r"[\w-]+/[\w./-]+|https?://", outside):
                errs.append(f"unchecked-close: {qid} closes its assumption {chose} citing only the PRD itself in "
                            f"`checked-by:` — a candidate's own decision is not evidence for the assumption it rests "
                            f"on; cite a source outside it, or close it overridden")
            elif chose in ("confirmed", "refuted") and pm.blank(fields.get("checked-by")):
                errs.append(f"unchecked-close: {qid} closes its assumption {chose}, but meta `checked-by:` does not "
                            f"name who checked it and the source (a repo path, a contract, data); a decision with "
                            f"no check is overridden, and a code fact is carried to grounding")
            for o in opts:
                c = (parts.get(o) or {}).get("closes")
                if c not in closes:
                    errs.append(f"not-a-close: {qid} option {o} closes {c!r} — an assumption question's options are "
                                f"its closes ({', '.join(sorted(closes))}), each with its impact; meta "
                                f"`closes: A=confirmed, …`")
        if "applies-to" in fields and not re.fullmatch(r"\d+(\s*,\s*\d+)*", fields["applies-to"]):
            errs.append(f"bad-field: {qid} applies-to must be candidate numbers (e.g. 1 or 1, 2)"
                        if readiness else f"bad-field: {qid} applies-to is 1 here (one document, no candidates)")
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
        if fields.get("answered-by") and fields["answered-by"] not in pm.answered_by():
            errs.append(f"bad-field: {qid} answered-by is one of {', '.join(pm.answered_by())}")
        errs += pm.escalation_problems(fields, qid, capped_loop=capped(fields, loop))
        errs += pm.policy_problems(fields, qid)
    for b in blocks:  # the owner answered on a role's behalf (a declaration): a role the registry lacks warns
        pm.role_warning(str(b["fields"].get("on-behalf-of") or ""), f"{b['id']} on-behalf-of")
    if art in pm.packet_artifacts().values():
        errs += pm.packet_problems(path, text, blocks)
        import importlib
        for g in pm.contract()["gates"].values():  # the gate's review (gap closure) is answered in this packet
            if isinstance(g, dict) and g.get("packet") == art and g.get("review"):
                errs += importlib.import_module(g["review"].removesuffix(".py")).review_problems(path, text, blocks)
    return errs


def capped(fields: dict, loop: str | None) -> str | None:
    """The loop node when the question was raised on that loop at its cap (round >= max-rounds)."""
    rnd = re.match(r"\d+", fields.get("round", ""))
    return loop if loop and rnd and int(rnd.group(0)) >= pm.loop_cap(loop) else None


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
