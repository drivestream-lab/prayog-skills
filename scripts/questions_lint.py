#!/usr/bin/env python3
"""Validate a questions log (references/question-message.md; contract records.question).

Usage: questions_lint.py docs/readiness/{id}/questions.md [...]

Each `## Q{n}` block is a list of `- field: value` lines; options are indented
`- A: text. Pros: … Cons: …` lines. The fields come from the contract
(records.question.fields). Structure only; the judge rates the content.

Findings:
  short-question       a question block is missing a contract field
  thin-option          fewer than two options, or an option without Pros and Cons
  bare-recommendation  recommendation is a letter with no why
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
  bad-numbering        `Q{n} of {total}` headings: ids not in order, a total
                       below its id, totals that differ inside one round or
                       shrink, or a final total below the number of questions
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


HEAD = re.compile(r"^##\s+Q(\d+)\s+of\s+(\d+)\b", re.M)
# rc.9 (#185): the id is global; "i of k" counts within the round the heading names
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
    if ROUND_HEAD.search(text):
        return round_numbering(text, blocks)
    errs: list[str] = rounds_go_up(blocks)
    fm = pm.frontmatter(text)
    have = pm.version_key(fm.get("skill-version"))
    if HEAD.search(text) and have is not None and have >= pm.version_key(
            pm.contract()["stamp_since"]["question-heading"]):  # only a log stamped by an rc.9+ skill
        errs.append("legacy-heading: write `## Q{id} — {title} · round {r}, {i} of {k}` "
                    "(references/question-message.md § Numbering)")
    heads = [(int(m.group(1)), int(m.group(2))) for m in HEAD.finditer(text)]
    bare = [m.group(1) for m in re.finditer(r"^##\s+(Q\d+)\b(?!\s+of\s+\d+\s+[—–-]\s+\S)", text, re.M)]
    errs += [f"bad-numbering: {q} heading must read 'Q{{n}} of {{total}} — {{title}}' (references/question-message.md)"
             for q in bare]
    if not heads:
        return errs
    rounds = [b["fields"].get("round", "") for b in blocks]
    by_round: dict[str, set[int]] = {}
    prev_n, prev_total = 0, 0
    for (n, total), rnd in zip(heads, rounds):
        if n != prev_n + 1:
            errs.append(f"bad-numbering: Q{n} follows Q{prev_n}; ids run on without gaps across rounds")
        if total < n:
            errs.append(f"bad-numbering: Q{n} of {total} — the total is below the id")
        if total < prev_total:
            errs.append(f"bad-numbering: Q{n} of {total} — the total shrank from {prev_total}")
        by_round.setdefault(rnd, set()).add(total)
        prev_n, prev_total = n, total
    by_round_q: dict[str, list[tuple[int, int]]] = {}
    for (n, total), rnd in zip(heads, rounds):
        by_round_q.setdefault(rnd, []).append((n, total))
    for rnd, qs in by_round_q.items():
        totals = sorted({t for _, t in qs})
        running = len(qs) > 1 and all(n == t for n, t in qs)
        if len(totals) > 2 or running:
            errs.append(f"bad-numbering: round {rnd or '?'} uses totals {totals}; the total is the questions known "
                        f"once the round's list is set, raised at most once mid-round — never a running count")
    if prev_total < len(heads):
        errs.append(f"bad-numbering: the last total {prev_total} is below the {len(heads)} questions in the log")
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
        for o, t in opts.items():
            if not (re.search(r"\bPros?:", t) and re.search(r"\bCons?:", t)):
                errs.append(f"thin-option: {qid} option {o} lacks Pros and Cons")
        rec = fields.get("recommendation", "")
        m = re.match(r"^([A-E])\b\s*[—\-:]?\s*(.*)$", rec)
        if rec and not m:
            errs.append(f"bad-field: {qid} recommendation names no option")
        elif m and len(m.group(2).split()) < 4:
            errs.append(f"bare-recommendation: {qid} recommendation has no why")
        elif m and opts and m.group(1) not in opts:
            errs.append(f"bad-field: {qid} recommends {m.group(1)}, which is not an option")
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
