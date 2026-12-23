"""Rounds, ledgers and escalation (references/escalation.md), and questions' context."""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'no_entity', 'shape_na', 'check_ledger', 'names_dependency', 'policy_problems',
    'is_blocking', 'escalation_problems', 'check_escalation', 'cites_context', 'uncontextual_questions',
    'answered_questions', 'open_blocking', 'unanswered', 'gate_question_logs', 'stage_rounds', 'granted', 'judge_loop', 'unowned_questions', 'consumer_fits',
]


def no_entity(m: dict) -> bool:
    """The shape keeps no durable entity: lifecycle.entity is null with a why (no stages, no states)."""
    life = m.get("lifecycle")
    return isinstance(life, dict) and "entity" in life and life["entity"] is None and not pm.blank(life.get("why"))


def shape_na(m: dict) -> dict[str, str]:
    """Readiness rows the candidate's shape makes N/A, with why: no durable entity → R17 (states and
    lifecycle); no human-facing actor (user_facing: false) → R16 (user-facing detail)."""
    out = {}
    if no_entity(m):
        out["R17"] = "the shape keeps no durable entity (lifecycle.entity: null)"
    if m.get("user_facing") is False:
        out["R16"] = "no human-facing actor (user_facing: false)"
    return out


def check_ledger(m: dict) -> tuple[list[str], int, list[dict]]:
    """round is an int >= 1 and history keeps every earlier round in order."""
    errs: list[str] = []
    rnd = m.get("round")
    if not isinstance(rnd, int) or rnd < 1:
        return ["bad-manifest: round must be an int >= 1"], 1, []
    hist = [h for h in m.get("history") or [] if isinstance(h, dict)]
    if [h.get("round") for h in hist] != list(range(1, rnd)):
        errs.append(f"lost-history: round {rnd} keeps history for rounds {[h.get('round') for h in hist]}; "
                    f"it must list every earlier round 1..{rnd - 1} (copy the previous round's ledger forward)")
    return errs, rnd, hist


def names_dependency(fields: dict) -> bool:
    """A question of a `dependency:` kind names what it waits on in that field, not true/false."""
    field = pm.dependency_field(str(fields.get("kind") or ""))
    return bool(field) and str(fields.get(field, "")).strip().lower() not in ("", "true", "false")


def policy_problems(fields: dict, qid: str) -> list[str]:
    """`answered-by: policy` names an answer policy the owner recorded; rc.9 records none, so a policy may not
    answer a question that holds the step (`blocks: true`) or an `ask: always` owner decision."""
    if str(fields.get("answered-by") or "").strip() != "policy":
        return []
    kind = pm.decision_kind(str(fields.get("kind") or "")) or {}
    if is_blocking(fields) or kind.get("ask") == "always":
        errs: list[str] = []
        errs.append(f"unrecorded-policy: {qid} is answered by policy, but no answer policy is recorded for it and it "
               f"{'holds the step' if is_blocking(fields) else 'is an owner decision (ask: always)'} — its owner "
               f"answers (answered-by: owner)")
        return errs
    return []


def is_blocking(fields: dict) -> bool:
    """A question that holds the step: `blocks: true`, or a `dependency:` kind naming its dependency."""
    return str(fields.get("blocks", "")).strip().lower() == "true" or names_dependency(fields)


def escalation_problems(fields: dict, qid: str, *, capped_loop: str | None = None) -> list[str]:
    """An escalation (an `escalation: true` kind, or any question raised on the capped loop of
    node `capped_loop`) is answered by its owner in person, never by a policy or by whoever is
    acting; on a capped loop its kind is an escalation kind of that loop's lane."""
    kind = str(fields.get("kind") or "")
    dk = pm.decision_kind(kind) or {}
    if not (dk.get("escalation") or capped_loop):
        return []
    errs = []
    if capped_loop:
        node = pm.contract()["nodes"].get(capped_loop) or {}
        lane, want = node.get("lane"), (node.get("loop") or {}).get("kind")
        if kind not in pm.escalation_kinds(lane):
            errs.append(f"bad-escalation-kind: {qid} is raised on the capped {capped_loop} loop, so it is an "
                        f"escalation; its kind is {kind or 'missing'!r}, not an escalation kind of the {lane} "
                        f"lane — write kind: {want}")
        dk = dk if dk.get("escalation") else pm.decision_kind(str(want)) or {}
    answer, by = str(fields.get("answer") or "").strip(), str(fields.get("answered-by") or "").strip()
    if answer and by != "owner":
        team = f"the {dk['mention']} team" if dk.get("mention") else "the owner"
        errs.append(f"policy-answered-escalation: {qid} is an escalation answered-by {by or 'nobody named'!r}; "
                    f"only its owner ({dk.get('owner', 'the owner')}) answers it in person (answered-by: owner), "
                    f"never a policy or whoever is acting — clear the answer and ask {team}")
    return errs


def check_escalation(m: dict, *, rnd: int, hist: list[dict], cap: int, looping: bool,
                     answered: dict[str, dict], open_critical: list[str],
                     node: str) -> tuple[list[str], str | None]:
    """At the cap, a loop that would go round again asks its owner (escalation). `answered` maps
    each answered question id to its fields; the escalation question is raised on node's capped
    loop, so it is an escalation of the loop's kind whatever kind its record names."""
    errs: list[str] = []
    extended = [h for h in hist if h.get("choice") == "extend"]
    effective = cap + granted(hist)
    esc = m.get("escalation") if isinstance(m.get("escalation"), dict) else None
    if looping and rnd >= effective and esc is None:
        errs.append(f"unescalated-exhaustion: round {rnd} of {effective} would loop again; ask the owner the "
                    f"escalation question (accept / extend / upstream / stop)")
    if esc is None:
        return errs, None
    choice = esc.get("choice")
    if esc.get("q") not in answered:
        errs.append("unescalated-exhaustion: escalation names no answered question in the questions log")
    else:
        errs += escalation_problems(answered[esc["q"]], esc["q"], capped_loop=node)
    if choice not in pm.vocab("escalation_choice"):
        errs.append(f"bad-manifest: escalation.choice {choice!r} not in {pm.vocab('escalation_choice')}")
        return errs, None
    if pm.blank(esc.get("why")):
        errs.append("bad-manifest: escalation.why is the owner's reason, in their words")
    if choice == "extend":
        if extended:
            errs.append("second-extension: a loop is extended once; choose accept, upstream or stop")
        if not isinstance(esc.get("extra_rounds"), int) or esc["extra_rounds"] < 1:
            errs.append("bad-manifest: an extension grants extra_rounds >= 1")
    if choice == "accept":
        covered = {a.get("row") for a in esc.get("accepted") or [] if isinstance(a, dict) and not pm.blank(a.get("risk"))}
        missing = [r for r in open_critical if r not in covered]
        if missing:
            errs.append(f"uncovered-risk: accepting leaves {missing} without an accepted risk and its reason")
    return errs, choice


def cites_context(text: str, repo: Path | None = None) -> bool:
    """True when text cites this initiative: a PRD / spec id, or a path that exists in the repo."""
    if pm.CONTEXT_ID.search(text or ""):
        return True
    return bool(repo) and any((repo / m.group(0)).exists() for m in pm.PATHLIKE.finditer(text or ""))


def uncontextual_questions(blocks: list[dict], repo: Path) -> list[str]:
    """Spec-lane questions whose scenario and example cite nothing of this initiative."""
    return [f"uncontextual-question: {q['id']} scenario and example cite no PRD or spec id and no repo path; "
            f"build them from this initiative" for q in blocks
            if not cites_context(q["fields"].get("scenario", "") + " " + q["fields"].get("example", ""), repo)]


def answered_questions(repo: Path, iid: str) -> dict[str, dict]:
    """Every answered question of the item in this repo, across its question logs: id → fields."""
    out: dict[str, dict] = {}
    for art in pm.contract()["artifacts"]:
        if "question" not in art:
            continue
        for rel in pm.artifact_files(art, iid, repo):
            for q in pm.question_blocks((repo / rel).read_text(encoding="utf-8")):
                if not pm.blank(q["fields"].get("answer")):
                    out[q["id"]] = q["fields"]
    return out


def open_blocking(log: Path, repo: Path) -> list[str]:
    """`unanswered-blocking-question` refusals for one question log: each blocking question with no answer (none
    when the log is missing)."""
    if not log.is_file():
        return []
    return [f"unanswered-blocking-question: {log.relative_to(repo)} {b['id']}"
            for b in pm.question_blocks(log.read_text(encoding="utf-8"))
            if pm.is_blocking(b["fields"]) and not b["fields"].get("answer")]


def unanswered(log: Path, repo: Path) -> list[str]:
    """`unanswered-question` refusals for one question log: each question that does not hold the step with no answer
    (the blocking ones are `open_blocking`'s). Accepting its default records the answer."""
    if not log.is_file():
        return []
    return [f"unanswered-question: {log.relative_to(repo)} {b['id']} — answer it, or accept its default (the "
            f"answer records it); nothing open crosses this gate"
            for b in pm.question_blocks(log.read_text(encoding="utf-8"))
            if not pm.is_blocking(b["fields"]) and pm.blank(b["fields"].get("answer"))]


def gate_question_logs(gate: str, item: str, contract: str = "") -> list[str]:
    """The question logs a gate drops (contract artifacts `*-questions` with `drop-at: <gate>`), as paths relative
    to the gate's repo: every lane question the gate ends must be answered before it passes."""
    return [str(a["path"]).replace("{id}", item).replace("{contract}", contract)
            for name, a in pm.contract()["artifacts"].items()
            if name.endswith("-questions") and a.get("drop-at") == gate]


def granted(hist: list[dict]) -> int:
    """The extra rounds the owner granted at the cap (history rounds whose choice was extend): the loop's
    effective cap is max-rounds plus these."""
    return sum(int(h.get("extra_rounds") or 0) for h in hist if isinstance(h, dict) and h.get("choice") == "extend")


def stage_rounds(hist: list[dict], stage: str) -> list[dict]:
    """The history rounds of a staged judge in one stage of this pass: a major judgement of the promoted paper
    (stage promoted, outcome findings) restarts the walk, so only the rounds after the last one count."""
    last = max((i for i, h in enumerate(hist) if h.get("stage") == "promoted" and h.get("outcome") == "findings"),
               default=-1)
    return [h for h in hist[last + 1:] if h.get("stage") == stage]


def judge_loop(m: dict, node: str, want: str, log: Path, failing: list[str], upstream: str,
               paper: Path, stage: str | None = None) -> tuple[list[str], str]:
    """A lane judge's capped loop (references/escalation.md), shared by the design judges: every earlier round
    kept (lost-history), every row failed last round carried (dropped-finding), at most loop.max-questions asked
    in one round of the lane's log (over-question-cap), and at the cap the owner's escalation question
    (unescalated-exhaustion). A staged judge (`stage`: the workflow stage it ran in) keeps one ledger and counts
    its rounds per stage: each stage's loop has its own cap, and a finding is carried within its stage. Returns
    (findings, the outcome the facts require after the owner's choice): accept → pass (the failing rows in the
    paper's callouts), extend → round again, upstream → `upstream`, stop → failed."""
    errs, rnd, hist = check_ledger(m)
    grnd = rnd                     # the log's questions carry the ledger's round
    if stage is not None:
        errs += [f"bad-manifest: history round {h.get('round')} names no stage and outcome (a staged judge's "
                 f"ledger: {{round, stage, outcome, failed}})" for h in hist
                 if pm.blank(h.get("stage")) or pm.blank(h.get("outcome"))]
        rnd = 1 + len(stage_rounds(hist, stage))
        hist = stage_rounds(hist, stage)
    if hist:
        carried = {c.get("row"): c for c in m.get("carried") or [] if isinstance(c, dict)}
        verdicts = {r.get("id"): r.get("verdict") for r in m.get("rows") or [] if isinstance(r, dict)}
        for f in hist[-1].get("failed") or []:
            c = carried.get(f)
            if c is None or c.get("status") not in ("resolved", "still-open"):
                errs.append(f"dropped-finding: {f} failed in round {rnd - 1}; carry it as resolved (with a quote "
                            f"of the fix) or still-open")
            elif c["status"] == "resolved" and pm.blank(c.get("quote")):
                errs.append(f"dropped-finding: {f} is resolved without a quote of the fix")
            elif c["status"] == "still-open" and verdicts.get(f) != "FAIL":
                errs.append(f"dropped-finding: {f} is carried still-open but this round scores it {verdicts.get(f)}")
    blocks = pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []
    per_round: dict[int, int] = {}
    for q in blocks:
        r = str(q["fields"].get("round", ""))
        if r.isdigit() and not (pm.decision_kind(str(q["fields"].get("kind", ""))) or {}).get("escalation"):
            per_round[int(r)] = per_round.get(int(r), 0) + 1
    qcap = pm.question_cap(node)
    for r, asked in sorted(per_round.items()):
        if qcap and asked > qcap:
            errs.append(f"over-question-cap: round {r} asked {asked} questions in {log.name}; a round asks at most "
                        f"{qcap} (loop.max-questions) — at the cap stop asking and ask the escalation question, "
                        f"recommending accept with the scope cut to what is ready")
    at_qcap = bool(qcap) and per_round.get(grnd, 0) >= qcap
    answered = {b["id"]: b["fields"] for b in blocks if not pm.blank(b["fields"].get("answer"))}
    eerrs, choice = check_escalation(m, rnd=rnd, hist=hist, cap=1 if at_qcap else pm.loop_cap(node),
                                     looping=want != "pass", answered=answered, open_critical=failing, node=node)
    errs += eerrs
    if choice == "accept":
        esc = m.get("escalation") or {}
        errs += pm.acceptance_problems([{**a, "question": esc.get("q")} for a in esc.get("accepted") or []
                                        if isinstance(a, dict)], paper, node, answered)
    if choice:
        want = {"accept": "pass", "extend": want, "upstream": upstream, "stop": "failed"}[choice]
    return errs, want


def unowned_questions(log: Path, lane: str) -> list[str]:
    """A lane with more than one persona names each question's owner (#246 D17): its `kind` is a decision kind of
    the lane (whose `owner` is the role that answers) and its `raiser` is one of the lane's personas."""
    if not log.is_file():
        return []
    personas = set((pm.contract()["lanes"].get(lane) or {}).get("personas") or [])
    errs = []
    for q in pm.question_blocks(log.read_text(encoding="utf-8")):
        kind, raiser = str(q["fields"].get("kind") or ""), str(q["fields"].get("raiser") or "")
        if (pm.decision_kind(kind) or {}).get("lane") != lane:
            errs.append(f"unowned-question: {log.name} {q['id']} names kind {kind or 'none'!r}; name a {lane}-lane "
                        f"decision kind, whose owner (decision_kinds) answers it")
        if raiser not in personas:
            errs.append(f"unowned-question: {log.name} {q['id']} is raised by {raiser or 'nobody'!r}; the raiser is "
                        f"one of the {lane} lane's personas ({', '.join(sorted(personas))})")
    return errs


def consumer_fits(log: Path) -> dict[str, dict]:
    """Each consumer's fit question in a contract's log (kind contract-fit, meta `asked-to`: the consumer repo):
    repo → {id, answered, by, fits}. `fits` when the chosen option's text says fits (#246 D4)."""
    out: dict[str, dict] = {}
    if not log.is_file():
        return out
    for q in pm.question_blocks(log.read_text(encoding="utf-8")):
        f = q["fields"]
        if str(f.get("kind")) != "contract-fit" or pm.blank(f.get("asked-to")):
            continue
        letter = pm.chosen_option(f.get("answer", ""))
        text = str((q.get("options") or {}).get(letter) or "").strip().lower()
        out[str(f["asked-to"]).split("/")[-1]] = {"id": q["id"], "answered": not pm.blank(f.get("answer")),
                                                  "by": str(f.get("answered-by") or ""), "fits": text.startswith("fits")}
    return out

