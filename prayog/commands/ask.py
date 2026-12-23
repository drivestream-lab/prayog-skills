#!/usr/bin/env python3
"""Record an answered question to a person (references/question-message.md).

The question turn is the body in the reply and nothing else; the person
replies in chat. In the answer turn, pipe the same body with a meta block
here: the script checks the body has the full shape (heading, question,
When, the options table with pros and cons, the example, the recommendation
and its why, ids named), appends it to the log in the persisted shape and
runs questions_lint on the log.

  prayog ask check [LOG] < body.md         (before asking: the body alone, as the
                                         person will read it — the same checks
                                         record runs; nothing is written)
  prayog ask record LOG < answered.md
  prayog ask record LOG --open < asked.md   (a pause: the question was asked and
                                         not yet answered; the meta block has
                                         no answer)
  prayog ask amend LOG Q<n> < answered.md  (correct a recorded question: its block
                                         is replaced in place, number kept)

Recording is all or nothing for the question recorded: the new log is checked whole
(prayog lint questions); a finding on this question leaves the log unchanged. A
finding the log already had elsewhere does not stop the record: it is reported
after it, and the exit is 1 until the log is clean.

A pause records each open question with an empty answer (--open). The next
run asks it again in chat, one question per turn, and records the answer the
usual way: an answered question whose text matches an open one in the log
fills that question in place (same number) instead of adding a new one.

The body's `**Rests on:**` line names every fact the recommendation depends on,
each with its status (contract assumption_evidence) and, when observed, its
source: `<fact> [observed: <source>]; <fact> [assumed]`. It is persisted as
the question's `rests-on` field (bad-rests-on).

The meta block, after the body:
  <!-- meta
  raiser: tech-lead
  blocks: true
  round: 1
  applies-to: 1               (candidate numbers in a readiness log; elsewhere
                               one document: 1, the default when left out)
  model: the agent's model (left out for a person) — for the stamp of a
                               new log (below); not stored on the question
  answer: the person's words or the chosen option's full text
  answered-by: owner          (owner in person | acting: whoever does the step |
                               policy: an answer policy the owner recorded |
                               the asked-to role, for a fact it checked)
  targets: ASM-01, R8          (the ids the question clears)
  closes: A=confirmed, B=refuted, C=accepted-risk
                              (an `assumption` question: what each option
                               closes the assumption as; written on each option)
  brought-by: <party>, by <when>   (the owner brings this answer from an outside
                               party: the answer is the working one until then,
                               and the question waits in the decision packet)
  -->

Any other meta key is refused (unknown-meta): the keys are the contract's
records.question.fields and records.question.meta, so nothing is written that
no check reads.

A decision packet (a gate's `packet` artifact, contract decision_packet) is the
same log for its owner. The judge records each entry --open with `from:` (the
question it was answered in, `<artifact> Q<n>`) and `provisional:` (the answer
given for the owner) in the meta block, its round the packet's cycle; a new
packet, or an entry of a later cycle, (re)writes the header lines `- status:`,
`- cycle:` and `- checked-at:` (now). The owner's answer fills the entry in
place (`answered-by: owner`); a send-back is recorded the same way with
`send-back: <the owner's note>` and no answer. After every record the status
line says what the cycle's entries say (awaiting-owner, sent-back, resolved).

The first record into a questions log writes the log's stamp exactly as the
step's own paper is stamped: role from the contract, identity from the session
(prayog stamp), the item's kind as prayog check resolves it, the meta block's model.

An escalation (an `escalation: true` kind such as prd-escalation, spec-change,
blocked or reclassify, or the loop's escalation question at its cap) is recorded
only with `answered-by: owner`: a policy or whoever is acting never answers
it (policy-answered-escalation). A `blocked` question names its dependency in
`blocks` instead of true / false.

Exit 0 when recorded and the log is clean, 1 with the findings otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import questions as questions_lint

BODY = ("total", "title", "question", "scenario", "example", "options", "recommendation", "why", "rests-on", "kind")
META = ("raiser", "blocks", "round", "applies-to")
KNOWN = set(BODY) | set(META) | {"n", "answer", "answered-by", "lane", "i", "k", "total", "closes"}
STAMP_META = ("model",)  # for the log's stamp (an agent's model), never stored on a question


def producer(log: Path) -> str | None:
    """The skill that produces the questions log at this path (lock skills.<s>.produces), or None."""
    art = pm.artifact_at(log)
    return next((s for s, v in pm.contract()["skills"].items() if art and art in (v.get("produces") or [])), None)


def stamp(log: Path, skill: str, q: dict) -> tuple[str, list[str]]:
    """The frontmatter a new log carries — the same stamp the step's own paper carries: role from the contract
    (skill_roles), identity from the session (prayog stamp: actor, actor-type and, for an agent, on-behalf-of and the
    meta block's model), the item's kind as prayog check resolves it. Or why it cannot be written."""
    from prayog.commands import stamp as session
    base = next(d for d in log.parents if d.is_dir())   # a new log's folder may not exist yet
    git = lambda *a: subprocess.run(["git", "-C", str(base), *a], capture_output=True,  # noqa: E731
                                    text=True).stdout.strip()
    top = git("rev-parse", "--show-toplevel")
    repo = pm.find_repo(log) or (Path(top) if top else None)
    iid = log.parent.name
    kind = pm.resolve_kind(repo, iid)[0] if repo else None
    if not kind:
        return "", [f"missing: the item's kind for the stamp of {log.name} — nothing in {repo.name if repo else '?'} "
                    f"names {iid}'s kind yet (its branch {{kind}}/{iid}, or a stamped paper)"]
    who, problem = session.identity(repo, q.get("model"))
    if problem:
        return "", [f"missing: {problem} (model: in the meta block) — the stamp of the new log {log.name}"]
    md = (pm.ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    version = (re.search(r"^\| skill-version \| ([^|]+?) \|$", md, re.M) or [None, ""])[1]
    slug = re.sub(r"\.git$", "", re.sub(r"^.*github\.com[:/]", "", git("config", "--get", "remote.origin.url"))) \
        or "/".join(x for x in (str(pm.programme(pm.programme_meta(repo)).get("org") or ""), repo.name) if x)
    c = pm.contract()
    fields = {"contract-version": '"3"', "skill": skill, "skill-version": version, "kind": kind, "repo": slug,
              "role": c["skill_roles"].get(skill, ""), "lane": pm.lane_of(skill) or "",
              "act": c["stamp_acts"].get(skill, ""), **who}
    keys = list(c["stamp_fields"]) + [k for k in c["stamp_agent_fields"] if k in who and k not in c["stamp_fields"]]
    return "---\n" + "".join(f"{k}: {fields[k]}\n" for k in keys) + "---\n\n", []


def next_id(log: Path | None) -> int:
    if log is None or not log.is_file():
        return 1
    return len(pm.question_blocks(log.read_text(encoding="utf-8"))) + 1


def check(q: dict, n: int, need=BODY) -> list[str]:
    errs = [f"missing: {k}" for k in need if k not in q or q[k] in ("", None, [])]
    opts = q.get("options") or []
    if len(opts) < 2:
        errs.append("thin-option: at least two real options")
    ids = []
    for o in opts:
        ids.append(o.get("id"))
        for k in ("id", "text", "pros", "cons"):
            if pm.blank(str(o.get(k, ""))):
                errs.append(f"thin-option: option {o.get('id', '?')} lacks {k}")
    if q.get("recommendation") not in ids:
        errs.append(f"bad-field: recommendation {q.get('recommendation')!r} is not one of the options {ids}")
    if len(str(q.get("why", "")).split()) < 4:
        errs.append("bare-recommendation: the why says why this option and not the others")
    if q.get("rests-on"):
        facts, ferrs = pm.rests_on(q["rests-on"])
        errs += ferrs
        unchecked = [f["fact"] for f in facts if f["status"] == "none"]
        if unchecked and str(q.get("kind", "")) != "assumption":
            errs.append(f"unchecked-rests-on: the decision rests on {'; '.join(unchecked)} [none] — a fact someone "
                        f"can check is checked before anyone decides on it: ask it first as its own assumption "
                        f"question of whoever can check it (confirmed / refuted), then rest this on "
                        f"[observed: Q<n>]")
    if isinstance(q.get("total"), int) and q["total"] < q.get("n", n):
        errs.append(f"bad-numbering: Q{q.get('n', n)} of {q['total']} — the total is below the id")
    if q.get("n", n) != n:
        errs.append(f"bad-numbering: this is Q{n} (the log has {n - 1}), not Q{q.get('n')}")
    said = " ".join([str(q.get("question", "")), str(q.get("scenario", "")),
                     " ".join(f"{o.get('text', '')} {o.get('pros', '')} {o.get('cons', '')}" for o in opts),
                     str(q.get("example", "")), str(q.get("why", ""))])
    if q.get("kind"):
        kind = str(q["kind"])
        errs += pm.kind_problems(kind, str(q.get("lane") or pm.contract()["decision_kinds_lanes"].get(kind, "")))
    named = pm.unnamed_ids(said)
    if named:
        errs.append(f"unnamed-id: {', '.join(named)} without its name on first mention — {pm.name_them(named)}")
    return errs


def cell(text) -> str:
    return " ".join(str(text).split()).replace("|", "/")


HEAD = re.compile(r"^##\s+Q(\d+)\s+of\s+(\d+)\s+[—–-]\s+(.+?)(?:\s+\(targets:\s*([^)]*)\))?\s*$", re.M)
# `## Q{id} — {title} · round {r}, {i} of {k} (targets: …)`
ROUND_HEAD = re.compile(r"^##\s+Q(\d+)\s+[—–-]\s+(.+?)\s+·\s+round\s+(\d+),\s+(\d+)\s+of\s+(\d+)"
                        r"(?:\s+\(targets:\s*([^)]*)\))?\s*$", re.M)
ROW = re.compile(r"^\|\s*\*\*([A-E])\*\*\s*\|(.*)\|\s*$", re.M)
TABLE_HEAD = re.compile(r"^\|\s*\|(.*)\|\s*$", re.M)   # `| | Choice | Pros | Cons | Edit |`
OPTION_CELLS = {"choice": "text", "option": "text", "text": "text", "pros": "pros", "cons": "cons", "edit": "edit"}


def option_rows(after: str) -> list[dict]:
    """The chat options table → [{id, text, pros, cons[, edit]}], its columns named by the table's header row
    (a review question adds an `edit` column); with no header, the cells are text, pros, cons."""
    head = TABLE_HEAD.search(after)
    cols = [OPTION_CELLS.get(c.strip().lower(), c.strip().lower()) for c in head.group(1).split("|")] if head \
        else ["text", "pros", "cons"]
    return [{"id": r.group(1), **{c: v.strip() for c, v in zip(cols, r.group(2).split("|")) if c}}
            for r in ROW.finditer(after)]


LABEL_END = re.compile(r"^(\*\*[A-Z][^*]*:\*\*|\|)")


def label(text: str, name: str) -> str:
    """A `**Name:**` field and every line under it up to the next label, table or blank line before one — a
    When with bullets keeps its bullets (flattened to one line in the log)."""
    m = re.search(rf"^\*\*{name}:\*\*[ \t]*(.*)$", text, re.M)
    if not m:
        return ""
    lines = [m.group(1).strip()]
    for line in text[m.end():].splitlines()[1:]:
        if LABEL_END.match(line.lstrip()):
            break
        lines.append(line.strip())
    return " ".join(x for x in lines if x).strip()


def unknown_meta(meta: dict) -> list[str]:
    """Meta keys outside the contract's question record (fields and meta): nothing downstream reads them."""
    known = set(pm.contract()["question_fields"]) | set(pm.contract()["question_meta"])
    bad = sorted(k for k in meta if k not in known)
    return [f"unknown-meta: {', '.join(bad)} — a question's meta keys are {', '.join(sorted(known))}"] if bad else []


def parse(text: str) -> tuple[dict, list[str]]:
    """The chat body (and an optional meta block) → the question dict."""
    meta = {}
    mm = re.search(r"<!--\s*meta\s*\n(.*?)-->", text, re.S)
    if mm:
        for line in mm.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[:mm.start()] + text[mm.end():]
    rh = ROUND_HEAD.search(text)
    h = rh or HEAD.search(text)
    if not h:
        return {}, ["bad-numbering: the body starts with '## Q{id} — {title} · round {r}, {i} of {k}'"]
    after = text[h.end():]
    question = next((l.strip() for l in after.splitlines()
                     if l.strip() and not l.lstrip().startswith(("**", "|"))), "")
    if rh:
        head = {"n": int(rh.group(1)), "title": rh.group(2).strip(), "round": rh.group(3), "i": int(rh.group(4)),
                "k": int(rh.group(5)), "total": int(rh.group(1))}
    else:
        head = {"n": int(h.group(1)), "total": int(h.group(2)), "title": h.group(3).strip()}
    if h.group(h.re.groups):   # the heading's `(targets: …)`; the meta's `targets:` wins
        head["targets"] = h.group(h.re.groups).strip()
    q = {**head, "question": question, "scenario": label(after, "When"),
         "example": label(after, "Example to paste"),
         "recommendation": label(after, "Recommendation").strip("* ").split()[0] if label(after, "Recommendation") else "",
         "why": label(after, "Why"),
         "rests-on": label(after, "Rests on"),
         "kind": (label(after, "Decision").split() or [""])[0].strip("`*"),
         "options": option_rows(after)}
    q.update(meta)
    return q, unknown_meta(meta)


def option_closes(q: dict) -> dict[str, str]:
    """An assumption question's meta `closes: A=confirmed, B=refuted, C=accepted-risk`: what each option decides."""
    return {k.strip(): v.strip() for k, _, v in (p.partition("=") for p in str(q.get("closes") or "").split(","))
            if k.strip() and v.strip()}


def persisted(q: dict, n: int) -> str:
    closes = option_closes(q)
    opts = pm.options_table([{"id": o["id"], "text": cell(o.get("text", "")), "pros": cell(o.get("pros", "")),
                              "cons": cell(o.get("cons", "")), "edit": cell(o.get("edit", "")),
                              "closes": closes.get(o["id"], "")} for o in q["options"]])
    blocks = str(q["blocks"]).strip() if pm.names_dependency(q) \
        else "true" if str(q["blocks"]).lower() == "true" else "false"
    by = f"- answered-by: {q['answered-by']}\n" if q.get("answered-by") else ""
    extra = "".join(f"- {k}: {v}\n" for k, v in q.items() if k not in KNOWN and k not in STAMP_META)
    return f"""## Q{n} — {q['title']} · round {q['round']}, {q['i']} of {q['k']}

- question: {cell(q['question'])}
- scenario: {cell(q['scenario'])}
- example: {cell(q['example'])}
- recommendation: {q['recommendation']} — {cell(q['why'])}
- rests-on: {cell(q['rests-on'])}
- options:

{opts}

- raiser: {q['raiser']}
- blocks: {blocks}
- kind: {q['kind']}
- answer: {cell(q.get('answer', ''))}
{by}- round: {q['round']}
- applies-to: {q['applies-to']}
{extra}"""


def open_block(log: Path, q: dict) -> re.Match | None:
    """The log's open (unanswered) block that asks the same question, or None."""
    if not log.is_file():
        return None
    text = log.read_text(encoding="utf-8")
    for b in pm.question_blocks(text):
        if pm.blank(b["fields"].get("answer", "")) and b["fields"].get("question") == cell(q.get("question", "")):
            return re.search(rf"^##\s+{b['id']}\b.*?(?=^##\s+Q\d+\b|\Z)", text, re.M | re.S)
    return None


def recorded_block(log: Path, qid: str) -> re.Match | None:
    """The log's block for `Q<n>`, answered or not (an amend replaces it in place)."""
    if not log.is_file():
        return None
    return re.search(rf"^##\s+{qid}\b.*?(?=^##\s+Q\d+\b|\Z)", log.read_text(encoding="utf-8"), re.M | re.S)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def packet_head(text: str, rnd: str) -> str:
    """The packet's header after a record: a later cycle starts (checked now), and the status says what the
    current cycle's entries say."""
    head = pm.packet_header(text)
    cycle = pm.packet_cycle(head)
    if rnd.isdigit() and int(rnd) > cycle:
        cycle = int(rnd)
        text = re.sub(r"^- cycle:.*$", f"- cycle: {cycle}", text, count=1, flags=re.M)
        text = re.sub(r"^- checked-at:.*$", f"- checked-at: {now()}", text, count=1, flags=re.M)
    status = pm.packet_status(pm.question_blocks(text), cycle)
    return re.sub(r"^- status:.*$", f"- status: {status}", text, count=1, flags=re.M)


def precheck(args: list[str]) -> int:
    """`ask check [LOG]`: the body alone, before it is asked — the same body checks record runs."""
    log = Path(args[1]) if len(args) > 1 else None
    q, errs = parse(sys.stdin.read())
    if not errs:
        errs = check(q, q.get("n", next_id(log)) if log is None else next_id(log), BODY)
    print("FAIL  fix the body before you ask it:" if errs else "PASS  the body is complete; ask it as checked")
    for e in errs:
        print(f"      {e}")
    return 1 if errs else 0


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--open"]
    is_open = "--open" in argv[1:]
    if args[:1] == ["check"] and not any(a in ("-h", "--help") for a in args):
        return precheck(args)
    amend = args[2] if args[:1] == ["amend"] and len(args) > 2 else None
    if len(args) < 2 or args[0] not in ("record", "amend") or (args[0] == "amend" and not amend) \
            or any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 2
    log = Path(args[1])
    q, errs = parse(sys.stdin.read())
    if amend and not errs:
        if not re.fullmatch(r"Q\d+", amend):
            errs = [f"bad-field: amend names a question as Q<n>, not {amend!r}"]
        else:
            q["n"] = int(amend[1:])
    if log.is_file():
        q.setdefault("lane", pm.frontmatter(log.read_text(encoding="utf-8")).get("lane") or "")
    if not log.resolve().parent.parent.name == "readiness" and pm.blank(str(q.get("applies-to", ""))):
        q["applies-to"] = "1"  # one document, no candidates (questions_lint)
    # amend replaces a recorded block, an open one too (--open keeps it open); a plain record fills the open
    # entry it answers, a pause adds one
    resume = None if errs else recorded_block(log, amend) if amend else None if is_open else open_block(log, q)
    if amend and not errs and not resume:
        errs = [f"bad-field: {log} has no {amend} to amend"]
    n = int(resume.group(0)[4:].split()[0]) if resume else next_id(log)
    if resume:  # the open entry's own fields (a packet's from and provisional) stay with its answer
        kept = pm.question_blocks(resume.group(0))[0]["fields"]
        q.update({k: v for k, v in kept.items() if k not in KNOWN and k not in q and k not in BODY})
    if not errs:
        errs = check(q, n, BODY + META)
    if not errs:  # the round never goes down; i of k counts within the round
        logged = pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []
        if resume:
            logged = [b for b in logged if b["id"] != f"Q{n}"]
        rnds = [int(m.group(0)) for b in logged for m in [re.match(r"\d+", str(b["fields"].get("round", "")))] if m]
        r = re.match(r"\d+", str(q.get("round", "")))
        if r and rnds and int(r.group(0)) < max(rnds):
            errs.append(f"bad-numbering: round {r.group(0)} after round {max(rnds)} in this log; rounds only go up "
                        f"(the round is the report's current round)")
        held = ROUND_HEAD.search(resume.group(0)) if resume else None
        if held:  # an open entry answered in place keeps its own place in the round
            q["i"], q["k"] = int(held.group(4)), int(held.group(5))
        else:
            same = sum(1 for x in rnds if r and x == int(r.group(0)))
            q["i"] = same + 1
            q["k"] = max(int(q.get("k") or 0), q["i"])
    if is_open and not pm.blank(str(q.get("answer", ""))):
        errs.append("bad-field: --open records an unanswered question; drop the answer, or record without --open")
    if not is_open and pm.blank(str(q.get("answer", ""))) and pm.blank(str(q.get("send-back", ""))):
        errs.append("missing: answer in the meta block (record only an answered question; on a pause, "
                    "record the open question with --open)")
    if q.get("answered-by") and q["answered-by"] not in pm.answered_by() and pm.blank(q.get("asked-to")):
        errs.append(f"role-answered-choice: answered-by is one of {', '.join(pm.answered_by())}, or the role "
                    f"asked to check a fact (asked-to)")
    if not errs:
        lane = str(q.get("lane") or pm.producer_lane(log) or "pm")
        errs += pm.escalation_problems({k: str(v) for k, v in q.items() if k != "options"}, f"Q{n}",
                                       capped_loop=questions_lint.capped({"round": str(q.get("round", ""))},
                                                                         pm.loop_node(lane), pm.loop_report(
                                                                             log, pm.loop_node(lane) or ""), f"Q{n}"))
    if not errs:  # the escalation rule names its own finding first; then: no unrecorded answer policy
        errs += pm.policy_problems({k: str(v) for k, v in q.items() if k != "options"}, f"Q{n}")
    skill = producer(log)
    head = ""
    if not errs and skill and not (log.is_file() and pm.frontmatter(log.read_text(encoding="utf-8"))):
        head, serrs = stamp(log, skill, q)
        errs += serrs
    if errs:
        print("FAIL  the question is not complete — fix the body or the meta block and run again:")
        for e in errs:
            print(f"      {e}")
        return 1
    packet = pm.artifact_at(log) in pm.packet_artifacts().values()
    title = "Decisions" if packet else "Questions"
    text = head + (log.read_text(encoding="utf-8") if log.is_file() else f"# {title} — {log.parent.name}\n\n")
    if packet and not pm.packet_header(text):  # a new packet: its header, above the first entry
        text = text.rstrip("\n") + f"\n\n- status: awaiting-owner\n- cycle: {q.get('round')}\n- checked-at: {now()}\n\n"
    if resume:
        tail = "\n" if resume.end() < len(text) else ""
        text = text[:resume.start()] + persisted(q, n) + tail + text[resume.end():]
    else:
        sep = "" if text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
        text = text + sep + persisted(q, n)
    before = log.read_text(encoding="utf-8") if log.is_file() else None
    had = set(questions_lint.lint(log)) if before is not None else set()
    made = [d for d in reversed(log.parents) if not d.exists()]   # the folders a first record creates
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(packet_head(text, str(q.get("round", ""))) if packet else text, encoding="utf-8")
    lerrs = questions_lint.lint(log)
    mine = [e for e in lerrs if e not in had and re.search(rf"\bQ{n}\b", e)]
    if mine:  # all or nothing: a finding on this question leaves the log as it was
        if before is None:
            log.unlink()
            for d in reversed(made):
                d.rmdir()
        else:
            log.write_text(before, encoding="utf-8")
        print(f"FAIL  Q{n} not recorded — {log} is unchanged; fix the body or the meta block and run again:")
        for e in mine:
            print(f"      {e}")
        return 1
    what = "amended" if amend else "answered open" if resume else "recorded open" if is_open else "recorded"
    print(("FAIL  " if lerrs else "PASS  ") + f"{what} Q{n} in {log}" + ("; the log still has findings:" if lerrs else ""))
    for e in lerrs:
        print(f"      {e}")
    return 1 if lerrs else 0
