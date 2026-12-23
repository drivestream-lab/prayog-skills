#!/usr/bin/env python3
"""Validate a PRD candidate or live PRD (references/prompt-architecture.md: Validate).

Usage: prayog lint prd [--gate prd] docs/prd/{id}.md [docs/prd/{id}/{n}.md ...]

Candidate 1 and the live PRD are /write-prd's; candidate 2 is /write-prd-red's (prd-candidate n-max 2):
its manifest carries the red team's record, `red_team` {verdict, attacks [{claim, attack}], why}. A
`no-rival` verdict is the record alone: candidate 2 is then its stamp and manifest (candidate, red_team,
handoff, read, sources), no PRD sections, and is closed — readiness never judges it.

A major judgement of the promoted PRD (readiness at stage promoted, outcome findings) returns it as candidate 1:
docs/prd/{id}.md moves back to docs/prd/{id}/1.md with `returned` (how many times the walk went back) and the
walk restarts at candidate 1. The papers of the earlier pass stay until the signing pull request drops them;
a candidate 2 or an evaluation that does not carry candidate 1's `returned` is that earlier pass's
(superseded): the walk writes it again.

Every rule is a lookup over the PRD's `## manifest` json block, its stamp, id
tokens and headings in the prose, and the contract (delivery-contract.lock.json).
Whether the prose is true to the manifest is judged by /run-readiness (H1).

--gate prd   also fail an assumption due by promote or the prd gate that is
             still open (the prd gate's check runs this on the live PRD).

Findings:
  missing-section            a schema section heading is absent
  bad-manifest               missing / invalid manifest, key, type or contract vocabulary
  bad-stamp-lane             the stamp does not name the candidate's author (write-prd; candidate 2:
                             write-prd-red) and its lane
  red-team-unattacked        candidate 2 names no attack on candidate 1's load-bearing claims (red_team
                             attacks [{claim, attack}]): the red team attacks before it drafts or declines
  unanchored-attack          an attack whose claim names no id candidate 1 defines
  thin-no-rival              a no-rival record with fewer attacks than steps.write-prd-red.red-team
                             .no-rival-min-attacks, or an attack without holds (why the claim held)
  same-shape                 a rival whose shape (data flows, exposures, adjacent lines, untrusted input, live
                             shape decisions) is candidate 1's: it differs only in wording
  state-without-entity       lifecycle.entity is null (no durable entity, with a why) but states or
                             lifecycle stages are named
  message-without-user       user_facing is false (no human-facing actor) but messages are named
  message-link               a message that requirement rows show names a different requirement (a link
                             left stale when requirements were split or renumbered)
  unsettled-message          a message with no text waits on an open question that does not block:
                             what a person is told is the PM's (OPQ kind user-visible, blocking)
  wrong-kind                 the stamp's kind (as triage recorded it) has no write-prd on its path:
                             only an initiative runs the PM lane (triage routes the others)
  bad-handoff                handoff.next is not the workflow target of the outcome
  manifest-drift             ids defined in the prose tables differ from the manifest
  dangling-id                a cited id (prose or manifest) is not defined
  unqualified-external-id    another PRD's id written with only the last part of its
                             item id ("005 REQ-02") instead of the full id
  bad-item-id                the item id does not match the contract's item_id pattern
  uncovered-cap              a CAP with no REQ or no journey
  negative-path-gap          a CAP missing a negative-path category, or waiting
                             without a bound
  decision-without-question  an outline / readiness / owner (decision packet) decision with no Q id
  outline-answer-lost        an outline question not carried into decisions
  outline-amended            an outline question added after this candidate (a reshape amended the outline) has
                             no decision; the revise carries it
  unasked-owner-decision     a decision of a kind its owner must make (contract
                             decision_kinds, ask: always) that the owner did not
                             make; in candidate 2, a `write-prd-red` decision is
                             pending until readiness asks
  assumption-without-confirm evidence none with no confirm_by
  assumption-open-at-gate    any assumption still open on the live PRD or at the gate (--gate prd)
  open-question-at-gate      (--gate prd) an OPQ-* still open: a signed PRD carries no open product question
  refuted-kill-assumption    the assumption the shape rests on is refuted: reshape, never forward
  uncalled-risk              an accepted-risk assumption with no callout in the PRD
  checkable-accepted         an accepted-risk assumption that is not a bet only real use
                             settles (confirm_by.stage release, shown_false_by)
  unevidenced-close          an assumption confirmed or refuted whose evidence is not observed or declared
  declared-without-role      evidence declared with no declared_by (the role the owner declared for); a role
                             the registry lacks is a warning (unknown-role), never a refusal
  bad-review                 (live) a review record that is not {cycle, status, entries [{q, from, answer}],
                             comments}
  carried-without-plan       a carried assumption without a downstream lane that checks it (carry_stage),
                             its who, its if_false, or a callout
  uncopied-acceptance        (live) a row the owner accepted in readiness is not in the PRD's callouts
  success-is-output          success counted_by is not actor
  bad-destination            success lands_in is not a defined CTR or pm-notes
  data-flow-undecided        a data_flows entry with no defined decision (a candidate may name the
                             open question readiness asks instead: open_question OPQ-nn)
  input-undecided            an untrusted_input entry with no defined decision (or, in a candidate,
                             its open question)
  adjacent-undecided         an adjacent effect other than stands with no decision (or its open question)
  exposure-undecided         an exposure with no decision (or, in a candidate, its open question)
  bad-pending                an item waits on an open question that does not name the decision kind
                             readiness asks for it (the item's kind; a contract kind for an input)
  carried-to-outside-party   a carried assumption's confirm_by.who is not a delivery role:
                             an outside party's answer is the PM's to bring (declared)
  bad-replacement            replaced_by names an undefined decision, another kind,
                             or a decision its owner did not make
  conflicting-decisions      two live (not replaced) `shape` decisions
  missing-challenge          a challenge verdict (outline check rows, ids.md) is absent
  missing-budget             no budget: the appetite (weeks; by optional) with a decision of kind budget
  repos-in-pm-lane           the budget or the scope names repos: where the work lands is the design lane's
  missing-objective          no objective, or a part of it missing or malformed (references/objective.md)
  objective-outside-scope    first_release_must not in scope.in, or may_flex neither in scope.in nor later
  objective-changed          (candidate) the objective is not the outline's word for word, or candidate 2's
                             is not candidate 1's: a rival meets the same objective with another shape
  malformed-weeks            the appetite's weeks are not whole weeks (at least 1), or its calendar is not an
                             ISO week range
  missing-scope              no scope: the phase, in-scope items (SCP ids), won't items and later
                             items, each with a why
  scope-lost                 a candidate drops an outline scope item (SCP id) or later item
  answer-unfolded            a candidate the readiness report sends to revise has no decision for an
                             answered question that applies to it (the revise folds every answer); the
                             folded live PRD, the same for the promoted candidate (an answer the PM gave in
                             the promoted PRD's session too)
  carried-words-changed      an ASM carrying one outline fact (from_outline) says something else
  scope-stance-undecided     a candidate's won't or later item that is not the outline's and names no
                             scope-change decision (a stance the author invented)
  in-scope-only              a CAP cites no in-scope item (ids.caps[].scope: [SCP-nn])
  scope-grew                 a candidate's in-scope item the outline does not have, with no
                             scope-change decision bringing it in
  undecided-scope            a discovered surface with no choice (cut / later / bring-in), or
                             with no scope-change decision (a candidate may name the
                             open question readiness asks instead)
  missing-guardrail          success names no guardrail (counted, threshold, window)
  problem-lost               the problem's evidence (frequency, cost, source, evidence,
                             workaround) is not carried from the outline
  undecided-state            a domain state neither quoted from the brief nor settled by a
                             domain-state decision (a candidate may name the open question
                             readiness asks instead; the live PRD names the decision)
  undecided-stage            a lifecycle stage in or out with no scope decision (a candidate
                             may name an open question instead; on the live PRD: the owner's
                             decision), or out / n/a without a why
  outline-assumption-lost    (candidate, while the outline exists) an outline assumption
                             not carried as an ASM (from_outline: one fact, or the facts it merges)
  missing-supersedes         manifest supersedes differs from frontmatter supersedes
  bad-supersedes             supersedes is not an item id (a path or other text)
  unsuperseded-revision      a revision's PRD (INIT-XXX-010-001) does not supersede the item before it (#248)
  summary-too-long           summary over 10 non-blank lines
  uncarried-answer           (candidate n > 1) an answer settled for an earlier candidate is not
                             carried: an assumption closed there is open here, or a readiness
                             decision is missing — carry it, or name it in `reopens`
                             [{ref: ASM-nn | decision id, why}] with what this shape changes
  bad-reopen                 a reopens ref an earlier candidate did not settle, or one this shape
                             does not change (the assumption closed, the decision kept, or its
                             items — exposures, data flows, adjacent, inputs — only kept or dropped)
  fold-unapplied             (live) a fold readiness recorded is not in the PRD: no decision for its
                             question, a target not defined, or an open question it closes still open
  promote-mismatch           the promote block has no why (the PM's answer to the promote question), or
                             names another question or candidate than the evaluation's promote_decision
  promote-unasked            (live, while the walk's papers exist) no evaluation of this pass with the PM's
                             promote_decision behind the promote
  fold-after-major           (live) folded while readiness's judgement of the promoted PRD is major
                             (findings): the PRD returns as candidate 1, it is not folded
  review-unfolded            (live) folded without a decision {source_stage: owner, q} for an answered review
                             entry whose chosen option has an edit (an edit `none…` changes nothing)
  owner-unfolded             (live) folded without a decision {source_stage: owner, q} for an answer the owner
                             changed in the decision packet (not a root: a changed root is major)
  returned-live-left         a returned candidate 1 while docs/prd/{id}.md still exists: the return moves it
  superseded-candidate       a candidate 2 that does not carry candidate 1's returned: written for an earlier
                             pass, drafted again
  kill-drift                 an assumption whose prose row says the shape or the initiative fails without it
                             while the manifest's kills_shape is not true
  bad-refines                a decision's refines names no decision, itself, or one already replaced
                             (a refining decision narrows a live one, which stays live: two shape
                             decisions where one refines the other do not conflict)
  dangling-id                (also) a decision's knock_on names an id the PRD does not define
  bad-raised-by              an assumption's raised_by names a readiness question that has no answer
  close-mismatch             an assumption an answered readiness question closes (its targets; item-closes
                             for several; the owner's packet answer over the provisional one; the last answer
                             wins) whose status here is not that close — on the live PRD, and on a candidate
                             for each answer it folded (a decision {source_stage: readiness, q})
  borrowed-answer            a declared read outside the read scope
  cites-superseded-prd       touches a PRD another initiative supersedes
                             (FAIL if that initiative is live, WARN if a candidate)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "write-prd"
RED = "write-prd-red"                   # the author of candidate 2
SECTIONS = ["summary", "intent", "job", "why-now", "success-measure", "actors", "capabilities",
            "requirements", "journeys", "negative-paths", "contracts", "nfr", "constraints",
            "non-goals", "assumptions", "decisions", "seams", "open-questions", "states", "messages",
            "manifest"]
CHECKS = pm.check_rows("C")
READ_SCOPE = ["brief", "docs/outline/{own}.md", "docs/prd/*.md",
              "docs/prd/{own}/*.md", "docs/prd/*/*.md", "docs/readiness/{own}/*",
              ".prayog/service-catalog*.yaml", ".prayog/programme.json"]
ITEM_KIND = {"exposures": "exposure", "data_flows": "data-flow", "adjacent": "adjacent-change"}
# an assumption's prose that says the shape or the initiative fails without it (kill-drift, walk 216 C27);
# a negation just before it ("does not kill the shape") is no kill
KILL_WORDS = re.compile(r"(?<!not )(?<!never )(?<!n't )\b(the shape fails|kills? the (?:shape|initiative)|"
                        r"the initiative (?:fails|stops)|kill assumption)\b", re.I)


def delivery_roles() -> list[str]:
    """The roles that check a carried assumption downstream: the core roles but the PM's own."""
    return [r for r in pm.contract()["roles"]["core"] if r != "product-manager"]


def delivery_role(who: str) -> str | None:
    """The delivery role `who` names ('Platform engineer', 'the tech lead of fx-api'), or None."""
    w = re.sub(r"^the-", "", re.sub(r"[\s_]+", "-", who.strip().lower()))
    return next((r for r in delivery_roles() if w == r or w.startswith(r + "-") or w.startswith(r + "(")), None)


def lint(path: Path, gate: str | None = None) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = pm.frontmatter(text)
    secs = pm.sections(pm.body(text))
    author = RED if str(fm.get("candidate") or "").strip('"') == "2" else SKILL
    errs: list[str] = pm.check_stamp(fm, author) + pm.off_path(fm, author)
    missing = [f"missing-section: {name}" for name in SECTIONS if name not in secs]
    m, why = pm.manifest(text)
    if m is None:
        return missing + errs + [f"bad-manifest: {why}"]
    if author == RED:
        errs += red_team(m, path)
        if no_rival_manifest(m):
            errs += [f"superseded-candidate: candidate 2 carries returned {returned(m)}; candidate 1 is at "
                     f"{walk_pass(path.parent)} — it was written for an earlier pass and is drafted again"
                     ] if superseded(path) else []
            return list(dict.fromkeys(errs + no_rival(m, fm, pm.initiative_of(path)[1])))
    errs = missing + errs

    def bad(msg: str) -> None:
        errs.append(f"bad-manifest: {msg}")

    def get(obj, key, typ, where=""):
        v = obj.get(key) if isinstance(obj, dict) else None
        if not isinstance(v, typ):
            bad(f"{where}{key} must be a {typ.__name__}")
            return typ()
        return v

    def check_vocab(value, name: str, what: str) -> bool:
        if value not in pm.vocab(name):
            bad(f"{what} {value!r} not in {pm.vocab(name)}")
            return False
        return True

    def check_stated(value, what: str, means: str) -> None:
        """A domain answer in the team's own words: stated, never picked from a list prayog owns."""
        if pm.blank(value) or not isinstance(value, str):
            bad(f"{what} is empty: {means}, in the team's own words")

    _, own = pm.initiative_of(path)
    if not pm.item_id_ok(own):
        errs.append(f"bad-item-id: {own!r} does not match the contract's item_id pattern")
    cand = m.get("candidate")
    is_live = cand is None
    if not (cand is None or isinstance(cand, int)):
        bad("candidate must be an int or null (live)")
    fm_cand = fm.get("candidate")
    if (fm_cand is None) != is_live or (fm_cand is not None and str(cand) != fm_cand):
        bad(f"candidate {cand!r} differs from frontmatter candidate {fm_cand!r}")
    live_out = (m.get("handoff") or {}).get("outcome")   # the live PRD: promoted, then folded (the pull request's)
    errs += pm.check_handoff(m, author, (live_out if live_out in ("promoted", "folded") else "promoted")
                             if is_live else "pass")

    ids = get(m, "ids", dict)
    top = ("assumptions", "decisions")                 # every other product id lives under ids (registry)
    lists = {key: get(m, key, list) if key in top else get(ids, key, list, "ids.") for key in pm.ID_KINDS.values()}
    caps, reqs, oqs = lists["caps"], lists["reqs"], lists["open_questions"]
    assumptions, decisions = lists["assumptions"], lists["decisions"]

    def idset(items):
        return {x["id"] if isinstance(x, dict) else x for x in items
                if (isinstance(x, dict) and isinstance(x.get("id"), str)) or isinstance(x, str)}

    declared = {key: idset(items) for key, items in lists.items()}
    defined = set().union(*declared.values())
    defined |= idset((m.get("scope") or {}).get("in") or [] if isinstance(m.get("scope"), dict) else [])  # SCP, carried
    defined |= pm.objective_lines(m.get("objective"))                                                    # OBJ, carried
    dec = {d["id"]: d for d in decisions if isinstance(d, dict) and isinstance(d.get("id"), str)}

    prose = pm.body(text).split("## manifest", 1)[0]
    prose_defined = pm.table_ids(prose)
    for kind, key in pm.ID_KINDS.items():
        p = {i for i in prose_defined if i.startswith(kind + "-")}
        if p != declared[key]:
            errs.append(f"manifest-drift: {key} prose {sorted(p)} vs manifest {sorted(declared[key])}")
    root, own_id = pm.initiative_of(path)
    known = {pm.initiative_of(p)[1] for p in pm.prd_items(root)} if root.is_dir() else set()
    external, short = pm.external_refs(prose, known, own_id)
    errs += [f"unqualified-external-id: {s!r}" for s in short]
    for mm in pm.ID.finditer(prose):
        if mm.start() not in external and mm.group(0) not in defined:
            errs.append(f"dangling-id: {mm.group(0)} (prose line ~{prose[:mm.start()].count(chr(10)) + 1})")

    def ref(v, what: str) -> None:
        if isinstance(v, str) and pm.ID.fullmatch(v) and v not in defined:
            errs.append(f"dangling-id: {v} ({what})")

    for c in caps:
        if not isinstance(c, dict):
            continue
        if not any(isinstance(r, dict) and r.get("cap") == c.get("id") for r in reqs):
            errs.append(f"uncovered-cap: {c.get('id')} has no REQ")
        if not c.get("journeys"):
            errs.append(f"uncovered-cap: {c.get('id')} has no journey")
        for j in c.get("journeys") or []:
            ref(j, f"{c.get('id')}.journeys")
    for r in reqs:
        if isinstance(r, dict):
            ref(r.get("cap"), f"{r.get('id')}.cap")
            check_stated(r.get("evidence"), f"{r.get('id')}.evidence", "how it will be shown to hold")
            for j in r.get("journeys") or []:
                ref(j, f"{r.get('id')}.journeys")

    neg = get(m, "negative_paths", dict)
    for c in declared["caps"]:
        row = neg.get(c)
        if not isinstance(row, dict):
            errs.append(f"negative-path-gap: {c} has no negative_paths entry")
            continue
        for cat in pm.vocab("negative_paths"):
            v = row.get(cat)
            if cat == "waiting" and isinstance(v, dict):
                ref(v.get("req"), f"{c}.waiting")
                if pm.blank(v.get("bound")):
                    errs.append(f"negative-path-gap: {c} waiting has no bound")
            elif isinstance(v, str) and v.lower().startswith("n/a:") and len(v) > 5:
                continue
            elif isinstance(v, str) and pm.ID.fullmatch(v):
                ref(v, f"{c}.{cat}")
            else:
                errs.append(f"negative-path-gap: {c} {cat} needs a REQ id or 'n/a: why'")

    for q in oqs:
        if not isinstance(q, dict) or pm.blank(q.get("owner")) or not isinstance(q.get("blocking"), bool) \
                or pm.blank(q.get("required_by")) or pm.blank(q.get("default")):
            bad(f"open question {q!r} needs id, owner, blocking, required_by, default")

    for d in dec.values():
        src = d.get("source_stage")
        if src not in pm.source_stages():
            bad(f"{d['id']}.source_stage {src!r} not in {pm.source_stages()}")
        elif src in ("outline", "readiness", "owner") and not (isinstance(d.get("q"), str)
                                                              and pm.QID.match(d["q"])):
            errs.append(f"decision-without-question: {d['id']} from {src} names no Q id")
        kind = pm.decision_kind(d.get("kind", ""))
        if kind is None:
            bad(f"{d['id']}.kind {d.get('kind')!r} is not a contract decision kind")
        elif kind["ask"] == "always" and not pm.owner_decided(d) \
                and not (not is_live and src == RED):
            errs.append(f"unasked-owner-decision: {d['id']} ({d['kind']}) is owned by {kind['owner']} "
                        f"but came from {src} without the owner's answer")
    for d in dec.values():
        rb = d.get("replaced_by")
        if rb is None:
            continue
        target = dec.get(rb)
        if target is None:
            errs.append(f"bad-replacement: {d['id']} replaced_by {rb!r} is not a decision")
        elif target.get("kind") != d.get("kind"):
            errs.append(f"bad-replacement: {d['id']} ({d.get('kind')}) replaced by {rb} ({target.get('kind')})")
        elif not pm.owner_decided(target) and not (not is_live and target.get("source_stage") == RED):
            errs.append(f"bad-replacement: {rb} replaces {d['id']} but is not the owner's decision")
    for d in dec.values():  # a refinement narrows a live decision; the earlier one stays live (walk 216, C47)
        rf = d.get("refines")
        if rf is None:
            continue
        if rf not in dec or rf == d["id"]:
            errs.append(f"bad-refines: {d['id']} refines {rf!r}, which is not another decision of this PRD")
        elif dec[rf].get("replaced_by"):
            errs.append(f"bad-refines: {d['id']} refines {rf}, which {dec[rf]['replaced_by']} replaced — refine the "
                        f"live decision")
    for d in dec.values():  # knock-on edits a decision made elsewhere in the PRD are listed (walk 216, C48)
        ko = d.get("knock_on")
        if ko is not None and not (isinstance(ko, list) and all(isinstance(x, str) for x in ko)):
            bad(f"{d['id']}.knock_on is a list of the ids the decision also changed")
        for x in ko if isinstance(ko, list) else []:
            ref(x, f"{d['id']}.knock_on")
    refining = {d["id"] for d in dec.values() if d.get("refines") in dec and not dec[d["refines"]].get("replaced_by")}
    live_shapes = [d["id"] for d in dec.values() if d.get("kind") == "shape" and not d.get("replaced_by")
                   and d["id"] not in refining]
    if len(live_shapes) > 1:
        errs.append(f"conflicting-decisions: {', '.join(live_shapes)} are all live shape decisions; "
                    f"mark the overridden ones replaced_by")
    carried = {d.get("q") for d in dec.values() if d.get("source_stage") == "outline"}
    for q in get(m, "outline_questions", list):
        if q not in carried:
            errs.append(f"outline-answer-lost: outline {q} has no decision")

    asm_rows = {mm.group(1): mm.group(0) for mm in re.finditer(r"^\|\s*(" + pm.id_fragment("ASM") + r")\s*\|.*$",
                                                               secs.get("assumptions", ""), re.M)}
    log = path.resolve().parent.parent.parent / "readiness" / own / "questions.md" if not is_live else \
        path.resolve().parent.parent / "readiness" / own / "questions.md"
    answered_q = {q["id"] for q in pm.question_blocks(log.read_text(encoding="utf-8"))
                  if not pm.blank(q["fields"].get("answer"))} if log.is_file() else None
    for a in assumptions:
        if not isinstance(a, dict):
            continue
        aid, ev, status = a.get("id"), a.get("evidence"), a.get("status")
        cb = a.get("confirm_by") if isinstance(a.get("confirm_by"), dict) else {}
        stage = cb.get("stage")
        check_vocab(ev, "assumption_evidence", f"{aid}.evidence")
        check_vocab(a.get("kind"), "assumption_kind", f"{aid}.kind")
        if check_vocab(status, "assumption_status", f"{aid}.status") and status != "open" \
                and pm.blank(a.get("status_note")):
            bad(f"{aid} is {status} without status_note")
        if not isinstance(a.get("kills_shape"), bool):
            bad(f"{aid}.kills_shape must be true or false")
        if a.get("raised_by") is not None and not re.fullmatch(r"readiness Q\d+", str(a.get("raised_by"))):
            bad(f"{aid}.raised_by is 'readiness Q<n>', the answer that created it")
        elif a.get("raised_by") is not None and answered_q is not None \
                and str(a["raised_by"]).split()[-1] not in answered_q:
            errs.append(f"bad-raised-by: {aid} is raised_by {a['raised_by']}, which the readiness log has no answer "
                        f"for — an assumption a readiness answer creates names that answered question")
        row = asm_rows.get(aid, "")
        if a.get("kills_shape") is not True and KILL_WORDS.search(row):
            errs.append(f"kill-drift: {aid}'s prose says {KILL_WORDS.search(row).group(0)!r} but the manifest's "
                        f"kills_shape is {a.get('kills_shape')!r} — when the shape fails without it, it is a kill "
                        f"assumption (kills_shape: true); fix the prose and the manifest together")
        if isinstance(a.get("from_outline"), str) and not pm.blank(a.get("assumption")) \
                and a["assumption"].strip() != a["from_outline"].strip():  # a changed fact is a new ASM, decided
            errs.append(f"carried-words-changed: {aid} carries the outline's {a['from_outline']!r} but says "
                        f"{a['assumption']!r} — carry it word for word; what is now known is its status and "
                        f"status_note, never new words")
        if status == "refuted" and a.get("kills_shape") is True and aid not in replaced_kills(path, m):
            errs.append(f"refuted-kill-assumption: {aid} kills the shape and the evidence refutes it — reshape "
                        f"(/write-outline), or the owner answers a scope-change or shape question that replaces "
                        f"it (replaces: {aid}) and the candidate is revised; a PRD built on it does not go forward")
        if status == "accepted-risk" and aid not in {str(co.get("ref")) for co in m.get("callouts") or []
                                                     if isinstance(co, dict)}:
            errs.append(f"uncalled-risk: {aid} is accepted-risk; name it in callouts "
                        f"{{source: assumption, ref: {aid}, what, effect, accepted_by}} so the gate shows it")
        if status == "accepted-risk" and (stage != "release" or pm.blank(a.get("shown_false_by"))):
            errs.append(f"checkable-accepted: {aid} is accepted-risk with confirm_by.stage {stage!r}"
                        f"{' and no shown_false_by' if pm.blank(a.get('shown_false_by')) else ''} — an accepted risk is a bet only real use "
                        f"settles (confirm_by.stage: release, shown_false_by: the measure and threshold that will show "
                        f"it false); a fact someone can check before release is checked: the PM brings the answer "
                        f"(confirmed / refuted, declared on the party's behalf) or it waits at /resolve-decisions")
        if status in ("confirmed", "refuted") and ev not in ("observed", "declared"):
            errs.append(f"unevidenced-close: {aid} is {status} but its evidence is {ev!r} — a confirmed or refuted "
                        f"assumption was checked, so its evidence is observed (status_note names who checked and the "
                        f"source) or declared by a role (declared_by); a decision without a check is overridden")
        if ev == "declared":
            if pm.blank(a.get("declared_by")):
                errs.append(f"declared-without-role: {aid} evidence is declared but names no declared_by — the role "
                            f"the owner declared on behalf of (the answer's declared-by)")
            else:
                pm.role_warning(str(a.get("declared_by")), f"{aid}.declared_by")
        if status == "carried" and a.get("kind") != "code":
            errs.append(f"carried-not-code: {aid} is a {a.get('kind')} carried past the prd gate — a fact a role "
                        f"can check now closes in readiness (the PM brings the answer); a bet is accepted-risk with "
                        f"its signal; only a code fact goes forward (references/assumptions.md)")
        if stage == "release" and a.get("kind") != "bet":
            errs.append(f"release-not-bet: {aid} waits for release, but it is a {a.get('kind')} — release settles "
                        f"only a bet accepted as a risk; a fact closes in readiness, a code fact in a later lane")
        if status == "accepted-risk" and a.get("kind") != "bet":
            errs.append(f"unsettled-fact-accepted: {aid} is a {a.get('kind')} accepted as a risk — only a bet is "
                        f"accepted-risk (references/assumptions.md); a fact is checked, a code fact handed on")
        if status == "carried":
            miss = ([f"confirm_by.stage {stage!r} is not a lane that checks it ({', '.join(pm.vocab('carry_lane'))})"]
                    if stage not in pm.vocab("carry_lane") else []) + \
                   (["no confirm_by.who"] if pm.blank(cb.get("who")) else []) + \
                   (["no if_false (what changes when it is false)"] if pm.blank(a.get("if_false")) else []) + \
                   ([f"no callout {{source: assumption, ref: {aid}}}"] if aid not in
                    {str(co.get("ref")) for co in m.get("callouts") or [] if isinstance(co, dict)} else [])
            if miss:
                errs.append(f"carried-without-plan: {aid} is carried past the prd gate with {'; '.join(miss)} — a "
                            f"carried assumption names the lane that checks it, who, and what changes if it is false")
            elif not delivery_role(str(cb.get("who"))):
                errs.append(f"carried-to-outside-party: {aid} is carried to {cb.get('who')!r}, not a delivery role "
                            f"({', '.join(delivery_roles())}) — an outside party's answer (legal, security, operations, "
                            f"a vendor) is the PM's to bring before the gate: declared on its behalf (evidence: "
                            f"declared, declared_by) at /resolve-decisions; carried is only a fact a delivery role "
                            f"checks in the lane it is carried to")
        if ev == "none" and (pm.blank(cb.get("who")) or stage not in pm.vocab("confirm_stage")):
            errs.append(f"assumption-without-confirm: {aid}")
            continue
        if cb:
            check_vocab(stage, "confirm_stage", f"{aid}.confirm_by.stage")
        if status == "open" and (is_live or gate == "prd"):
            who = cb.get("who") or "its owner"
            errs.append(f"assumption-open-at-gate: {aid} is open ({who} confirms) — a live PRD carries no open "
                        f"assumption: close it (confirmed / refuted with the evidence, accepted-risk / overridden with "
                        f"the owner's explanation) from the answer that raised it at readiness, before promote — or "
                        f"that lane asks it (kind: assumption)")

    if gate == "prd":  # a signed PRD carries no open product question: every lane after it reads one answer
        errs += [f"open-question-at-gate: {q.get('id')} is open — settle it before the prd gate: the PM accepts its "
                 f"default or chooses another answer (readiness asks it), and /write-prd promote closes it"
                 for q in oqs if isinstance(q, dict)]

    if is_live:  # the readiness loop's accepted rows and accepted-risk assumptions outlive their papers here
        repo = pm.docs_root(path)
        for rel in pm.artifact_files("readiness-report", str(m.get("id") or path.stem), repo):
            esc = pm.artifact_doc(repo / rel).get("escalation") or {}
            if esc.get("choice") == "accept":
                errs += pm.acceptance_problems([{**a, "question": esc.get("q")} for a in esc.get("accepted") or []
                                                if isinstance(a, dict)], path, "run-readiness",
                                               pm.answered_questions(repo, str(m.get("id") or path.stem)))
    sm = get(m, "success", dict)
    if check_vocab(sm.get("counted_by"), "counted_by", "success.counted_by") and sm["counted_by"] != "actor":
        errs.append("success-is-output: success counts what the system does; count what the actor does")
    for k in ("counted", "threshold", "window"):
        if pm.blank(sm.get(k)):
            bad(f"success.{k} is empty")
    lands = sm.get("lands_in")
    if not (lands == "pm-notes" or (isinstance(lands, str) and lands in declared["contracts"])):
        errs.append(f"bad-destination: success.lands_in {lands!r} is not a defined CTR or pm-notes")
    guard = sm.get("guardrail")
    if not isinstance(guard, dict) or any(pm.blank(guard.get(k)) for k in ("counted", "threshold", "window")):
        errs.append("missing-guardrail: success.guardrail names what must not get worse (counted, threshold, "
                    "window), carried from the outline")

    def decided(did, kind: str) -> dict | None:
        d = dec.get(did) if isinstance(did, str) else None
        if d is None:
            return None
        if d.get("kind") != kind:
            bad(f"{did} has kind {d.get('kind')!r}, not {kind!r}")
        return d

    def pending(item: dict) -> bool:  # a candidate leaves the PM's call to readiness as an open question
        return not is_live and item.get("decision") is None and item.get("open_question") in declared["open_questions"]

    problem = m.get("problem")
    if not isinstance(problem, dict) or any(pm.blank(problem.get(k))
                                            for k in ("frequency", "cost", "source", "evidence", "workaround")):
        errs.append("problem-lost: problem carries frequency, cost, source, evidence and workaround from the outline")
    elif problem.get("evidence") not in pm.vocab("assumption_evidence"):
        bad(f"problem.evidence not in {pm.vocab('assumption_evidence')}")
    budget = m.get("budget")
    if isinstance(budget, dict) and "repos" in budget:
        errs.append(pm.repos_in_pm_lane("the budget"))
    elif not isinstance(budget, dict) or "weeks" not in budget or set(budget) - {"weeks", "calendar", "by", "decision"} \
            or decided(budget.get("decision"), "budget") is None:
        errs.append("missing-budget: budget is the appetite the outline carried — weeks (the total whole weeks the "
                    "item is worth; calendar, an ISO week range, and by, a date or event, optional) — with the PM's "
                    "budget decision")
    elif p := pm.weeks_problem(budget["weeks"], "budget.weeks"):
        errs.append(p)
    else:
        errs += pm.estimate_problems({"calendar": budget.get("calendar")}, "budget")
    pscope = m.get("scope") if isinstance(m.get("scope"), dict) else None
    scp_in: set = set()
    if pscope is not None and "repos" in pscope:
        errs.append(pm.repos_in_pm_lane("the scope"))
    elif pscope is None or not isinstance(pscope.get("phase"), int) \
            or not isinstance(pscope.get("in"), list) or not pscope["in"] or not pscope.get("wont") \
            or not isinstance(pscope.get("later"), list):
        errs.append("missing-scope: scope names the phase, the in-scope items (SCP ids from the outline), what it "
                    "won't do and what waits for a later phase")
    else:
        scp_in = {i.get("id") for i in pscope["in"] if isinstance(i, dict)}
        for it in [*pscope["wont"], *pscope["later"]]:
            if not isinstance(it, dict) or pm.blank(it.get("what")) or pm.blank(it.get("why")):
                bad(f"scope won't / later item {it!r} needs what and why")
        for dsc in pscope.get("discovered") or []:
            if not isinstance(dsc, dict) or pm.blank(dsc.get("what")):
                bad(f"scope.discovered {dsc!r} needs what")
                continue
            if dsc.get("choice") not in pm.vocab("scope_choice") and not pending(dsc):
                errs.append(f"undecided-scope: discovered {dsc['what']!r} has no choice in "
                            f"{pm.vocab('scope_choice')}")
            elif not pending(dsc):
                d = decided(dsc.get("decision"), "scope-change")
                if d is None:
                    errs.append(f"undecided-scope: discovered {dsc['what']!r} names no scope-change decision "
                                f"(a candidate may name the open question readiness asks)")
                elif is_live and not pm.owner_decided(d):
                    errs.append(f"unasked-owner-decision: discovered {dsc['what']!r} ({dsc.get('decision')}) is the "
                                f"PM's scope; readiness asks it before promote")
        for cap in lists["caps"]:
            cited = cap.get("scope") if isinstance(cap, dict) else None
            if not isinstance(cited, list) or not cited or any(c not in scp_in for c in cited):
                errs.append(f"in-scope-only: {cap.get('id') if isinstance(cap, dict) else cap!r} cites no in-scope "
                            f"item (ids.caps[].scope: [SCP-nn])")
    for st in lists["states"]:
        if not isinstance(st, dict) or any(pm.blank(st.get(k)) for k in ("id", "name", "meaning", "mover")):
            bad(f"state {st!r} needs id, name, meaning and mover")
            continue
        if st.get("settled_by") != "brief" and not pending(st) and decided(st.get("decision"), "domain-state") is None:
            errs.append(f"undecided-state: {st['id']} ({st['name']}) is not quoted from the brief and names no "
                        f"domain-state decision")
    life = m.get("lifecycle")
    if pm.no_entity(m):
        if life.get("stages") or lists["states"]:
            errs.append("state-without-entity: lifecycle.entity is null (the shape keeps nothing durable) but the "
                        "PRD names states or lifecycle stages; R17 is N/A, so name the entity or drop them")
    elif isinstance(life, dict):
        stages = life.get("stages") if isinstance(life.get("stages"), dict) else {}
        for stg in pm.vocab("lifecycle_stage"):
            row = stages.get(stg) if isinstance(stages.get(stg), dict) else {}
            scope = row.get("scope")
            if not check_vocab(scope, "stage_scope", f"lifecycle.stages.{stg}.scope"):
                continue
            if scope in ("out", "n/a") and pm.blank(row.get("why")):
                errs.append(f"undecided-stage: lifecycle stage {stg} is {scope} without a why")
            if scope in ("in", "out") and not pending(row):
                d = decided(row.get("decision"), "scope")
                if d is None:
                    errs.append(f"undecided-stage: lifecycle stage {stg} is {scope} with no scope decision")
                elif is_live and not pm.owner_decided(d):
                    errs.append(f"unasked-owner-decision: lifecycle stage {stg} ({row.get('decision')}) is the PM's "
                                f"scope; readiness asks it before promote")
    else:
        bad("lifecycle names the primary entity's stages (contract lifecycle_stage), carried from the outline")
    objective = m.get("objective")
    later_whats = {str(i.get("what")) for i in (pscope or {}).get("later") or [] if isinstance(i, dict)}
    errs += pm.objective_problems(objective, pm.full_objective(fm.get("kind")), scp_in, scp_in | later_whats, None)
    if not is_live:
        repo = pm.docs_root(path)
        outline = repo / "docs" / "outline" / f"{own}.md"
        one = path.parent / "1.md"
        m1 = (pm.manifest(one.read_text(encoding="utf-8"))[0] or {}) if cand == 2 and one.is_file() else None
        if m1 is not None and objective != m1.get("objective"):
            errs.append("objective-changed: candidate 2's objective is not candidate 1's — a rival meets the same "
                        "objective with another shape (references/objective.md); the objective is the PM's, changed "
                        "only through the outline")
        if outline.is_file():
            om, _ = pm.manifest(outline.read_text(encoding="utf-8"))
            if objective != (om or {}).get("objective"):
                errs.append("objective-changed: the objective is not the outline's word for word — the PRD carries "
                            "the PM's objective; it changes only through the outline")
            osc = (om or {}).get("scope") if isinstance((om or {}).get("scope"), dict) else {}
            lost = sorted({i.get("id") for i in osc.get("in") or [] if isinstance(i, dict)} - scp_in, key=pm.id_key)
            later = {str(i.get("what")) for i in (pscope or {}).get("later") or [] if isinstance(i, dict)}
            lost += [str(i.get("what")) for i in osc.get("later") or []
                     if isinstance(i, dict) and str(i.get("what")) not in later]
            if pscope is not None and lost:
                errs.append(f"scope-lost: the outline's scope {', '.join(lost)} is not carried (scope.in by SCP id, "
                            f"scope.later by what, word for word)")
            listed = set(m.get("outline_questions") or []) if isinstance(m.get("outline_questions"), list) else set()
            for q in (om or {}).get("questions") or []:   # the outline as it stands: amended after a reshape too
                if isinstance(q, dict) and q.get("id") and q["id"] not in carried | listed:
                    errs.append(f"outline-amended: outline {q['id']} came after this candidate and has no decision "
                                f"— the revise carries it (a decision with that q, source_stage outline)")
            outline_scp = {i.get("id") for i in osc.get("in") or [] if isinstance(i, dict)}
            for it in (pscope or {}).get("in") or []:
                if isinstance(it, dict) and it.get("id") not in outline_scp \
                        and decided(it.get("decision"), "scope-change") is None:
                    errs.append(f"scope-grew: {it.get('id')} ({it.get('what')!r}) is not in the outline's scope and "
                                f"names no scope-change decision; discovered surface is put to the PM (cut, later, "
                                f"bring-in), never absorbed")
            stances = {str(i.get("what")) for k in ("out", "later") for i in osc.get(k) or [] if isinstance(i, dict)}
            for k in ("wont", "later"):  # a stance the author adds ("no X in this item") is the PM's, never invented
                for it in (pscope or {}).get(k) or []:
                    if isinstance(it, dict) and str(it.get("what")) not in stances \
                            and decided(it.get("decision"), "scope-change") is None and not pending(it):
                        errs.append(f"scope-stance-undecided: scope.{k} {it.get('what')!r} is not the outline's and "
                                    f"names no scope-change decision — a stance the candidate takes on what this item "
                                    f"will not do is the PM's (a candidate may leave it to readiness as its open_question), never the author's")
            carried_asm = {str(x) for a in assumptions if isinstance(a, dict)       # one ASM may carry several
                           for x in (a["from_outline"] if isinstance(a.get("from_outline"), list)
                                     else [a.get("from_outline")])}            # facts that state one thing
            for oa in (om or {}).get("assumptions") or []:
                fact = oa.get("fact") if isinstance(oa, dict) else None
                if fact and fact not in carried_asm:
                    errs.append(f"outline-assumption-lost: the outline's assumption {fact!r} is not an ASM "
                                f"(from_outline)")
    errs += answers_carried(path, m)
    errs += close_mismatch(path, m, is_live)
    if not is_live:
        errs += revise_unfolded(path, m)

    areas = get(m, "nfr", dict).get("areas")
    areas = areas if isinstance(areas, dict) else {}
    for a in pm.vocab("nfr_areas"):
        check_vocab(areas.get(a), "nfr_area_value", f"nfr.areas.{a}")

    oq_kind = {o.get("id"): o.get("kind") for o in oqs if isinstance(o, dict)}

    def waits(item: dict, label: str, kind: str | None) -> bool:
        """The item names the open question readiness asks instead of a decision; its OPQ carries the kind."""
        if not pending(item):
            return False
        got = oq_kind.get(item["open_question"])
        if (got != kind) if kind else pm.decision_kind(str(got or "")) is None:
            errs.append(f"bad-pending: {label} waits on {item['open_question']}, whose kind is {got!r}; the open "
                        f"question names the decision kind readiness asks ({kind or 'a contract decision kind'})")
        return True

    oq_blocks = {o.get("id"): o.get("blocking") for o in oqs if isinstance(o, dict)}
    if "user_facing" in m and not isinstance(m["user_facing"], bool):
        bad("user_facing is true or false")
    elif m.get("user_facing") is False and lists["messages"]:
        errs.append("message-without-user: user_facing is false (no human-facing actor) but the PRD names messages; "
                    "a system actor gets inputs and outputs, not messages — set user_facing, or drop them")
    req_rows = {mm.group(1): line for line in (secs.get("requirements") or "").splitlines()
                for mm in [re.match(r"\|\s*(" + pm.id_fragment("REQ") + r")\s*\|", line)] if mm}
    for msg in lists["messages"]:
        if not isinstance(msg, dict) or pm.blank(msg.get("id")):
            bad(f"message {msg!r} needs an id")
            continue
        ref(msg.get("req"), f"{msg['id']}.req")
        where = [r for r, line in req_rows.items() if re.search(rf"\b{re.escape(msg['id'])}\b", line)]
        if where and str(msg.get("req")) not in where:  # shown by requirements, but tied to another one
            errs.append(f"message-link: {msg['id']} names {msg.get('req')}, but the requirements that show it are "
                        f"{', '.join(where)} — tie the message to one of them (a link left stale when requirements "
                        f"were split or renumbered)")
        if not pm.blank(msg.get("text")):
            continue
        if waits(msg, msg["id"], "user-visible"):
            if oq_blocks.get(msg["open_question"]) is not True:
                errs.append(f"unsettled-message: {msg['id']} waits on {msg['open_question']}, which does not block; "
                            f"what a person is told is the PM's, so its open question blocks (blocking: true)")
        else:
            bad(f"message {msg['id']} needs text (what happened and what to do next: the words, or the wording "
                f"rule), or, on a candidate, the blocking user-visible open question readiness asks")

    def owned_item(item: dict, key: str, label: str, missing_code: str) -> None:
        if waits(item, label, ITEM_KIND[key]):
            return
        did = item.get("decision")
        if did not in declared["decisions"]:
            errs.append(f"{missing_code}: {label} has no decision")
            return
        d = dec.get(did) or {}
        if d.get("kind") != ITEM_KIND[key]:
            bad(f"{label} decision {did} has kind {d.get('kind')!r}, not {ITEM_KIND[key]!r}")

    for f in get(m, "data_flows", list):
        if not isinstance(f, dict):
            bad(f"data_flows entry {f!r} must be an object")
            continue
        what = f.get("data")
        if pm.blank(what) or pm.blank(f.get("who_can_see")) or pm.blank(f.get("retention")):
            bad(f"data_flows {what!r} needs data, who_can_see, retention")
        check_stated(f.get("to"), f"data_flows {what!r} to", "where the data goes")
        check_stated(f.get("basis"), f"data_flows {what!r} basis", "the basis for holding it, or not-personal")
        owned_item(f, "data_flows", f"data flow {what!r} to {f.get('to')}", "data-flow-undecided")
    for u in get(m, "untrusted_input", list):
        if not isinstance(u, dict):
            bad(f"untrusted_input entry {u!r} must be an object")
            continue
        if pm.blank(u.get("input")) or pm.blank(u.get("used_where")):
            bad(f"untrusted_input {u.get('input')!r} needs input and used_where")
        check_stated(u.get("handling"), f"untrusted_input {u.get('input')!r} handling", "how it is made safe")
        if not waits(u, f"untrusted_input {u.get('input')!r}", None) and u.get("decision") not in declared["decisions"]:
            errs.append(f"input-undecided: {u.get('input')!r} has no decision")
    for a in get(m, "adjacent", list):
        eff = a.get("effect") if isinstance(a, dict) else None
        if check_vocab(eff, "adjacent_effect", "adjacent effect") and eff != "stands":
            owned_item(a, "adjacent", f"adjacent {a.get('prd')} ({eff})", "adjacent-undecided")
    for e in get(m, "exposures", list):
        if not isinstance(e, dict):
            errs.append(f"exposure-undecided: {e!r} has no decision")
            continue
        check_vocab(e.get("audience"), "exposure_audience", f"exposures {e.get('what')!r} audience")
        check_stated(e.get("basis"), f"exposures {e.get('what')!r} basis", "the basis for showing it, or not-personal")
        owned_item(e, "exposures", f"exposure {e.get('what')!r}", "exposure-undecided")

    ch = get(m, "challenge", dict)
    missing = [c for c in CHECKS if ch.get(c) not in pm.vocab("challenge_verdict")]
    if missing:
        errs.append(f"missing-challenge: {', '.join(missing)}")
    if pm.scalar(m.get("supersedes")) != pm.scalar(fm.get("supersedes")):
        errs.append(f"missing-supersedes: manifest {m.get('supersedes')!r} vs frontmatter {fm.get('supersedes')!r}")
    sup = pm.scalar(m.get("supersedes"))
    if sup is not None and not (isinstance(sup, str) and pm.item_id_ok(sup)):
        errs.append(f"bad-supersedes: {sup!r} is not an item id; name the superseded PRD "
                  f"by its item id (the file stem in docs/prd/, e.g. INIT-SHOP-011), never a path")
    kind = str(fm.get("kind") or "")
    before = pm.superseded_ids(own, kind, pm.id_policy(pm.docs_root(path))) if kind in pm.contract()["kinds"] else []
    if before and sup != before[-1]:
        errs.append(f"unsuperseded-revision: {own} is a revision; its PRD supersedes the item before it "
                    f"(supersedes: {before[-1]}, in frontmatter and manifest), not {sup!r}")
    lines = [l for l in secs.get("summary", "").splitlines() if l.strip()]
    if len(lines) > 10:
        errs.append(f"summary-too-long: {len(lines)} lines (max 10)")

    promote = m.get("promote")
    if is_live:
        errs += check_promote(path, own, promote, live_out)
        rv = m.get("review")
        if rv is not None and not (isinstance(rv, dict) and isinstance(rv.get("cycle"), int)
                                   and rv.get("status") in pm.vocab("packet_status")
                                   and isinstance(rv.get("comments", []), list)
                                   and isinstance(rv.get("entries"), list) and all(
                                       isinstance(x, dict) and pm.REVIEW_FROM.match(str(x.get("from", "")))
                                       and not pm.blank(x.get("q")) and not pm.blank(x.get("answer"))
                                       for x in rv["entries"])):
            errs.append("bad-review: review is {cycle, status, entries: [{q, from: review <check> <ref>, answer, "
                        "declared_by}], comments: [...]} — the owner's review as the packet recorded it")
    elif promote is not None:
        bad("a candidate has no promote block")
    if m.get("returned") is not None and not returned(m):
        bad("returned is an int >= 1: how many times the promoted PRD came back as candidate 1")
    if cand == 1 and returned(m) and (path.parent.parent / f"{own}.md").is_file():
        errs.append(f"returned-live-left: candidate 1 is the returned PRD, but docs/prd/{own}.md still exists — the "
                    f"return moves the live PRD back to docs/prd/{own}/1.md")
    if isinstance(cand, int) and cand > 1 and superseded(path):
        errs.append(f"superseded-candidate: candidate {cand} carries returned {returned(m)}; candidate 1 is at "
                    f"{walk_pass(path.parent)} — it was written for an earlier pass and is drafted again")

    errs += pm.read_scope(get(m, "read", list), READ_SCOPE, own, author)
    return list(dict.fromkeys(errs))


SHAPE_ITEMS = ("data_flows", "exposures", "adjacent", "untrusted_input")


def defined_ids(m: dict) -> set[str]:
    """Every product id a PRD manifest defines (ids.*, assumptions, decisions)."""
    return {str(x.get("id") if isinstance(x, dict) else x) for k in pm.ID_KINDS.values()
            for x in ((m.get("ids") or {}).get(k) or []) + (m.get(k) if isinstance(m.get(k), list) else [])}


def shape_of(m: dict) -> tuple:
    """What a candidate's shape is, never its wording: the items it changes (data flows, exposures, adjacent
    lines, untrusted input — each without its decision link) and its live shape decisions."""
    items = tuple(sorted(json.dumps({k: v for k, v in i.items() if k != "decision"}, sort_keys=True)
                         for key in SHAPE_ITEMS for i in m.get(key) or [] if isinstance(i, dict)))
    shapes = tuple(sorted(str(d.get("id")) for d in m.get("decisions") or [] if isinstance(d, dict)
                          and d.get("kind") == "shape" and d.get("replaced_by") is None))
    return items, shapes


def red_team(m: dict, path: Path) -> list[str]:
    """Candidate 2 records the red team: its verdict (red_team_verdict), the attacks on candidate 1's
    load-bearing claims — each naming the claim by candidate 1's id — and why the verdict follows from them. A
    rival differs from candidate 1 in shape; a no-rival record shows the attacks that failed."""
    rt = m.get("red_team")
    if not isinstance(rt, dict):
        return ["bad-manifest: candidate 2 needs red_team {verdict, attacks: [{claim, attack}], why} — the red "
                "team's record"]
    errs = []
    if rt.get("verdict") not in pm.vocab("red_team_verdict"):
        errs.append(f"bad-manifest: red_team.verdict {rt.get('verdict')!r} not in {pm.vocab('red_team_verdict')}")
    attacks = rt.get("attacks")
    one = path.parent / "1.md"
    m1 = (pm.manifest(one.read_text(encoding="utf-8"))[0] or {}) if one.is_file() else None
    if not isinstance(attacks, list) or not attacks:
        errs.append("red-team-unattacked: candidate 2 names no attack on candidate 1's load-bearing claims — the "
                    "red team attacks before it drafts a rival or declines one")
        attacks = []
    elif not all(isinstance(a, dict) and not pm.blank(a.get("claim")) and not pm.blank(a.get("attack"))
                 for a in attacks):
        errs.append("bad-manifest: red_team.attacks[] is {claim: the load-bearing claim, attack: the attack on its "
                    "steelman}")
        attacks = [a for a in attacks if isinstance(a, dict)]
    if m1 is not None:   # each attack names the claim it attacks by candidate 1's id (walk 216, C57)
        known = defined_ids(m1)
        for i, a in enumerate(attacks):
            if not set(re.findall(r"\b" + pm.ANY_ID + r"\b", str(a.get("claim") or ""))) & known:
                errs.append(f"unanchored-attack: red_team.attacks[{i}] claim {str(a.get('claim'))[:60]!r} names no id "
                            f"candidate 1 defines — the claim attacked is candidate 1's, by its id (PDC-01, REQ-03)")
    if pm.blank(rt.get("why")):
        errs.append("bad-manifest: red_team.why is empty — why the verdict follows from the attacks")
    if rt.get("verdict") == "no-rival":   # the record shows the attacks that failed (walk 216, C58)
        need = int(((pm.contract()["nodes"].get(RED) or {}).get("red-team") or {}).get("no-rival-min-attacks") or 1)
        held = [a for a in attacks if not pm.blank(a.get("holds"))]
        if len(attacks) < need or len(held) < len(attacks):
            errs.append(f"thin-no-rival: a no-rival record shows at least {need} attacks "
                        f"(steps.{RED}.red-team.no-rival-min-attacks), each with why the claim held (holds); it "
                        f"has {len(attacks)}, {len(attacks) - len(held)} without holds")
    elif rt.get("verdict") == "rival" and m1 is not None and shape_of(m) == shape_of(m1):
        errs.append("same-shape: candidate 2 changes no item of candidate 1's shape (data flows, exposures, "
                    "adjacent lines, untrusted input) and holds no shape decision of its own — a rival differs in "
                    "shape, not only in wording (walk 216, C56)")
    return errs


def no_rival_manifest(m: dict) -> bool:
    return isinstance(m.get("red_team"), dict) and m["red_team"].get("verdict") == "no-rival"


def no_rival(m: dict, fm: dict, own: str) -> list[str]:
    """The no-rival form: candidate 2 is the red team's record alone, handed to /evaluate-prd."""
    errs = []
    if m.get("candidate") != 2 or str(fm.get("candidate") or "").strip('"') != "2":
        errs.append(f"bad-manifest: candidate {m.get('candidate')!r} — the red team's record is candidate 2")
    extra = sorted(set(m) - {"candidate", "red_team", "handoff", "read", "sources", "returned"})
    if extra:
        errs.append(f"bad-manifest: a no-rival candidate 2 is the record alone (candidate, red_team, handoff, "
                    f"read, sources); it has {', '.join(extra)}")
    read = m.get("read")
    if not isinstance(read, list):
        errs.append("bad-manifest: read must be a list")
    errs += pm.check_handoff(m, RED, "no-rival")
    return errs + (pm.read_scope(read, READ_SCOPE, own, RED) if isinstance(read, list) else [])


def no_rival_file(path: Path) -> bool:
    """A candidate file that is the no-rival record: closed, never judged."""
    return no_rival_manifest(pm.manifest(path.read_text(encoding="utf-8"))[0] or {})


def returned(m: dict) -> int:
    """How many times the walk returned the promoted PRD as candidate 1 (0 when never)."""
    r = m.get("returned")
    return r if isinstance(r, int) and r > 0 else 0


def walk_pass(cand_dir: Path) -> int:
    """The walk's pass: candidate 1's returned count (0 with no candidate 1)."""
    one = cand_dir / "1.md"
    return returned(pm.manifest(one.read_text(encoding="utf-8"))[0] or {}) if one.is_file() else 0


def superseded(path: Path) -> bool:
    """A paper of an earlier pass (candidate n > 1, or the evaluation) that does not carry candidate 1's
    returned: the walk writes it again."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {} if path.is_file() else {}
    if path.name == "evaluation.md":                    # docs/readiness/{id}/evaluation.md
        cand_dir = path.resolve().parent.parent.parent / "prd" / path.parent.name
    elif path.stem.isdigit() and int(path.stem) > 1:   # docs/prd/{id}/{n}.md
        cand_dir = path.resolve().parent
    else:
        return False
    return returned(m) != walk_pass(cand_dir)


RETURNED = "returned: the promoted PRD was judged major — candidate 1 again"


def stale(path: Path) -> str:
    """For the walk (prayog check reached_nodes, the frontier's why): why a paper of an earlier pass counts for
    nothing — '' when it is this pass's."""
    return f"{RETURNED}; {path.name} is of the pass before, written again in this one" if superseded(path) else ""


def major(report: Path) -> bool:
    """Readiness's judgement of the promoted PRD sends it back (stage promoted, outcome findings)."""
    rm = pm.manifest(report.read_text(encoding="utf-8"))[0] or {} if report.is_file() else {}
    return rm.get("stage") == "promoted" and (rm.get("handoff") or {}).get("outcome") == "findings"


def check_promote(path: Path, own: str, promote, outcome: str | None) -> list[str]:
    """The live PRD's promote block is this pass's evaluation's promote_decision (the PM's answer); the judge's
    folds are applied; a major judgement returns the PRD, never folds it."""
    if not isinstance(promote, dict):
        return ["bad-manifest: live PRD needs a promote block"]
    errs = []
    if pm.blank(promote.get("why")):
        errs.append("promote-mismatch: promote.why is empty; it is the PM's answer to the promote question")
    rdir = path.resolve().parent.parent / "readiness" / own
    if not rdir.is_dir():             # the walk's papers drop at the prd gate; check while they exist
        return errs
    evaluation = rdir / "evaluation.md"
    pd = (pm.manifest(evaluation.read_text(encoding="utf-8"))[0] or {}).get("promote_decision") \
        if evaluation.is_file() and not superseded(evaluation) else None
    if not isinstance(pd, dict):
        errs.append(f"promote-unasked: no evaluation of this pass records the PM's promote_decision "
                    f"(docs/readiness/{own}/evaluation.md) — the candidates are compared and the PM answers before "
                    f"a promote")
    else:
        for key in ("q", "chosen_n"):
            if promote.get(key) != pd.get(key):
                errs.append(f"promote-mismatch: promote.{key} {promote.get(key)!r}; the evaluation's "
                            f"promote_decision says {pd.get(key)!r}")
    report = rdir / "report.md"
    if outcome == "folded" and major(report):
        errs.append("fold-after-major: readiness judged the promoted PRD major (findings): it returns as candidate 1 "
                    f"(docs/prd/{own}/1.md, returned), it is not folded")
    if outcome == "folded":
        errs += owner_unfolded(path, rdir / "decisions.md")
        log = rdir / "questions.md"   # every answer, the ones the PM gave in the promoted PRD's session too
        blocks = pm.question_blocks(log.read_text(encoding="utf-8")) if log.is_file() else []
        m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
        errs += [f"answer-unfolded: readiness {q} ({kind}) is answered and the folded PRD has no decision for it "
                 f"(source_stage readiness, q {q}) — the fold folds every answer" for q, kind in
                 unfolded_answers(m, promote.get("chosen_n"), blocks)]
    if not report.is_file():
        return errs
    rm, _ = pm.manifest(report.read_text(encoding="utf-8"))
    return errs + folds_applied(path, rm or {})


def owner_unfolded(path: Path, packet: Path) -> list[str]:
    """The fold folds every answer the owner changed in the packet (another option, their own words), and every
    answered review entry whose option has an edit: a decision {source_stage: owner, q: <the packet's id>} in the
    live PRD. A changed root never reaches the fold (major); an edit `none…` changes nothing."""
    if not packet.is_file():
        return []
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    have = {str(d.get("q")) for d in m.get("decisions") or [] if isinstance(d, dict) and d.get("source_stage") == "owner"}
    roots = set(pm.contract()["decision_packet"]["roots"])
    errs = []
    for b in pm.question_blocks(packet.read_text(encoding="utf-8")):
        f = b["fields"]
        if b["id"] in have or f.get("kind") in roots:
            continue
        if pm.REVIEW_FROM.match(str(f.get("from", ""))):
            if pm.blank(f.get("answer")):
                continue
            letter = pm.chosen_option(f.get("answer"))
            edit = str(((b.get("option_parts") or {}).get(letter) or {}).get("edit") or "").strip() if letter else ""
            if letter and (not edit or edit.lower().startswith(("none", "back into the cycle"))):
                continue
            errs.append(f"review-unfolded: the owner's review {b['id']} ({f.get('from')}) chose "
                        f"{'option ' + letter if letter else 'their own words'} — edit {edit or f.get('answer')!r}; "
                        f"the fold applies it and records a decision {{source_stage: owner, q: {b['id']}}}")
        elif pm.packet_changed(b):
            errs.append(f"owner-unfolded: the owner changed {b['id']} in the decision packet; the fold records it as "
                        f"a decision {{source_stage: owner, q: {b['id']}}} that applies the answer")
    return errs


def answered_closes(blocks: list[dict], packet: list[dict]) -> dict[str, tuple[str, str]]:
    """ASM id -> (close, Q id) of the readiness answers: each answered assumption question closes the assumptions it
    targets (item-closes for several), an owner's packet answer to it replaces the provisional one, and a later
    answer to the same assumption (a reopen) replaces an earlier one."""
    owner = {str(b["fields"].get("from") or "").split()[-1]: b for b in packet
             if b["fields"].get("answered-by") == "owner" and not pm.blank(b["fields"].get("answer"))
             and str(b["fields"].get("from") or "").startswith("question-log ")}
    out: dict[str, tuple[str, str]] = {}
    for q in blocks:
        if q["fields"].get("kind") != "assumption" or pm.blank(q["fields"].get("answer")):
            continue
        b = owner.get(q["id"], q)
        asm = [t for t in pm.targets(q["fields"]) if t.startswith("ASM-")]
        closes = pm.item_closes(b) or ({asm[0]: pm.chosen_close(b)} if len(asm) == 1 else {})
        out.update({a: (c, q["id"]) for a, c in closes.items() if c})
    return out


def close_mismatch(path: Path, m: dict, is_live: bool) -> list[str]:
    """`close-mismatch`: the PRD's status of an assumption a readiness answer closed is that close. The live PRD
    holds every answer for the candidate it was promoted from; a candidate holds the answers it folded."""
    docs = next((p for p in path.resolve().parents if p.name == "docs"), None)
    _, own = pm.initiative_of(path)
    rdir = docs / "readiness" / own if docs else None
    if rdir is None or not (rdir / "questions.md").is_file():
        return []
    n = m.get("candidate") if isinstance(m.get("candidate"), int) else \
        (m.get("promote") or {}).get("chosen_n") if isinstance(m.get("promote"), dict) else None
    blocks = [q for q in pm.question_blocks((rdir / "questions.md").read_text(encoding="utf-8"))
              if not isinstance(n, int) or n in pm.applies_to(q, n)]
    if not is_live:
        folded = {d.get("q") for d in m.get("decisions") or [] if isinstance(d, dict)
                  and d.get("source_stage") == "readiness"}
        blocks = [q for q in blocks if q["id"] in folded]
    packet = rdir / Path(pm.contract()["artifacts"]["decision-packet"]["path"]).name
    pblocks = pm.question_blocks(packet.read_text(encoding="utf-8")) if packet.is_file() else []
    status = {a.get("id"): a.get("status") for a in m.get("assumptions") or [] if isinstance(a, dict)}
    return [f"close-mismatch: {aid} is {status[aid]!r} here, but readiness {q} closed it {close} — the PRD's status "
            f"is the answer's close (references/assumptions.md)"
            for aid, (close, q) in sorted(answered_closes(blocks, pblocks).items(), key=lambda x: pm.id_key(x[0]))
            if aid in status and status[aid] != close]


def replaced_kills(path: Path, m: dict) -> set[str]:
    """The refuted kill assumptions an answered root question (scope-change or shape) replaces for this candidate
    — the readiness log's `replaces: ASM-nn`: the owner decided the new shape, so the candidate is revised, not
    reshaped (run-readiness, the same rule readiness applies)."""
    docs = next((p for p in path.resolve().parents if p.name == "docs"), None)
    _, own = pm.initiative_of(path)
    log = docs / "readiness" / own / "questions.md" if docs else None
    if not log or not log.is_file():
        return set()
    roots = set(pm.contract()["decision_packet"]["roots"]) - {"budget"}
    cand = m.get("candidate")
    out = set()
    for q in pm.question_blocks(log.read_text(encoding="utf-8")):
        f = q["fields"]
        if f.get("kind") in roots and f.get("answer") and str(f.get("replaces") or "").strip() \
                and (not isinstance(cand, int) or cand in pm.applies_to(q, cand)):
            out.add(str(f["replaces"]).strip())
    return out


def revise_unfolded(path: Path, m: dict) -> list[str]:
    """A revise folds every answer readiness sent it back with (walk 216, L7): when the readiness report asks this
    candidate to be revised, each answered question that applies to it (not a promote or escalation:
    those are executed) is a decision here (source_stage readiness, q), or carried_from it."""
    n = m.get("candidate") if isinstance(m.get("candidate"), int) else None
    iid = path.parent.name
    rdir = pm.docs_root(path) / "docs" / "readiness" / iid
    report, log = rdir / "report.md", rdir / "questions.md"
    if n is None or not report.is_file() or not log.is_file():
        return []
    rm = pm.manifest(report.read_text(encoding="utf-8"))[0] or {}
    rec = rm.get("recommend") if isinstance(rm.get("recommend"), dict) else {}
    # sent back to revise, or reshaped upstream first (the outline amended, then this candidate revised)
    reshaped = rec.get("action") == "reshape" and (rm.get("stage") == f"candidate-{n}" or any(
        isinstance(r, dict) and r.get("candidate") == n for r in rec.get("reasons") or []))
    if not reshaped and (rec.get("action") != "revise" or rec.get("n") != n):
        return []
    return [f"answer-unfolded: readiness {q} ({kind}) is answered for candidate {n} and the revise has no decision "
            f"for it (source_stage: readiness, q: {q}) — a revise folds every answer it was sent back with"
            for q, kind in unfolded_answers(m, n, pm.question_blocks(log.read_text(encoding="utf-8")))]


def unfolded_answers(m: dict, n: int, blocks: list[dict]) -> list[tuple[str, str]]:
    """(Q id, kind) of each answered readiness question that applies to candidate n (not a promote or escalation:
    those are executed) with no decision for it in the candidate (source_stage readiness, q; or carried_from)."""
    have = {d.get("q") for d in m.get("decisions") or [] if isinstance(d, dict) and d.get("source_stage") == "readiness"}
    have |= {str(d.get("carried_from")).split()[-1] for d in m.get("decisions") or []
             if isinstance(d, dict) and re.fullmatch(r"readiness Q\d+", str(d.get("carried_from") or ""))}
    out = []
    for q in blocks:
        f = q["fields"]
        kind = str(f.get("kind") or "")
        if pm.blank(f.get("answer")) or kind == "promote" \
                or (pm.decision_kind(kind) or {}).get("escalation") or n not in pm.applies_to(q, n):
            continue
        if q["id"] not in have:
            out.append((q["id"], kind))
    return out


def answers_carried(path: Path, m: dict) -> list[str]:
    """A rival does the same job: what an earlier candidate settled holds for it unless its shape changes it.
    Each closed assumption stays closed, each readiness decision is carried — or `reopens` names it by its id
    (ASM-nn, or the decision's id: question labels repeat across logs) with what this shape changes, and the
    shape changes it (the decision replaced, the assumption open); then readiness asks only that."""
    cand = m.get("candidate")
    if not isinstance(cand, int) or cand < 2:
        return []
    if m.get("reopens") is not None and not isinstance(m.get("reopens"), list):
        return ["bad-manifest: reopens must be a list"]
    errs, reopened = [], {}
    for r in m.get("reopens") or []:
        if not (isinstance(r, dict) and isinstance(r.get("ref"), str) and not pm.blank(r.get("why"))):
            errs.append("bad-manifest: reopens[] is {ref: ASM-nn or a decision id, why: what this shape changes}")
            continue
        reopened[r["ref"]] = r
    asm = {a.get("id"): a for a in m.get("assumptions") or [] if isinstance(a, dict)}
    dec = {d.get("id"): d for d in m.get("decisions") or [] if isinstance(d, dict)}
    have_q = {d.get("q") for d in dec.values() if d.get("source_stage") == "readiness"}
    settled: dict[str, str] = {}                 # id -> what an earlier candidate settled
    decided_items: dict[str, set[str]] = {}       # decision id -> the items it decided there (exposures, flows…)

    def items(doc: dict, ids: set) -> set[str]:
        import json
        return {json.dumps({k: v for k, v in i.items() if k != "decision"}, sort_keys=True)
                for key in (*ITEM_KIND, "untrusted_input") for i in doc.get(key) or []
                if isinstance(i, dict) and i.get("decision") in ids}
    for k in range(1, cand):
        earlier = path.with_name(f"{k}.md")
        em = pm.manifest(earlier.read_text(encoding="utf-8"))[0] if earlier.is_file() else None
        for did in reopened:
            decided_items.setdefault(did, set()).update(items(em or {}, {did}))
        for a in (em or {}).get("assumptions") or []:
            if not isinstance(a, dict) or a.get("status") in (None, "open"):
                continue
            settled.setdefault(a.get("id"), f"{a.get('status')} on candidate {k}")
            mine = asm.get(a.get("id"))
            if a.get("id") not in reopened and mine is not None and mine.get("status") == "open":
                errs.append(f"uncarried-answer: {a.get('id')} is {a.get('status')} on candidate {k} but open "
                            f"here — carry its status, evidence and note (the job is the same), or name it in "
                            f"reopens with what this shape changes")
        for d in (em or {}).get("decisions") or []:
            if not isinstance(d, dict) or d.get("replaced_by"):
                continue
            settled.setdefault(d.get("id"), f"{d.get('source_stage')} {d.get('q') or ''} on candidate {k}".strip())
            q = d.get("q") if d.get("source_stage") == "readiness" else None
            if q and q not in have_q and d.get("id") not in reopened:
                errs.append(f"uncarried-answer: {d.get('id')} (readiness {q}) was answered for candidate {k} but "
                            f"this candidate has no decision for it — carry it (source_stage readiness, q {q}), or "
                            f"name {d.get('id')} in reopens with what this shape changes")
    for ref in reopened:
        if ref not in settled:
            errs.append(f"bad-reopen: {ref} names nothing an earlier candidate settled — reopen a closed assumption "
                        f"(ASM-nn) or a decision by its id")
        elif ref in asm and asm[ref].get("status") != "open":
            errs.append(f"bad-reopen: {ref} is reopened but {asm[ref].get('status')} here — a reopened assumption "
                        f"is open, to be asked again")
        elif ref in dec and not dec[ref].get("replaced_by"):
            errs.append(f"bad-reopen: {ref} is reopened but this candidate keeps it — the shape replaces a "
                        f"reopened decision (replaced_by its new one), or it is carried, not reopened")
        elif decided_items.get(ref) and items(m, {ref, (dec.get(ref) or {}).get("replaced_by")}) <= decided_items[ref]:
            errs.append(f"bad-reopen: {ref} decided items this shape keeps unchanged or drops — dropping an item "
                        f"does not reopen the decision on the rest; carry {ref} for what remains, and reopen only "
                        f"for an item added or changed")
    return sorted(set(errs))


def folds_applied(path: Path, rm: dict) -> list[str]:
    """Promote applied each of the judge's folds: its decision, its targets, its open questions closed."""
    m, _ = pm.manifest(path.read_text(encoding="utf-8"))
    m = m or {}
    have = {x.get("id") if isinstance(x, dict) else x for k in pm.ID_KINDS.values()
            for x in ((m.get("ids") or {}).get(k) or []) + (m.get(k) if isinstance(m.get(k), list) else [])}
    decided = {d.get("q") for d in m.get("decisions") or [] if isinstance(d, dict)
               and d.get("source_stage") == "readiness"}
    still_open = {a.get("id") for a in m.get("assumptions") or [] if isinstance(a, dict) and a.get("status") == "open"} \
        | {o.get("id") for o in (m.get("ids") or {}).get("open_questions") or [] if isinstance(o, dict)}
    errs = []
    for f in rm.get("folds") or []:
        if not isinstance(f, dict):
            continue
        q = f.get("q")
        miss = ([f"no decision (source_stage readiness, q {q})"] if q not in decided else []) + \
               [f"{t} is not defined" for t in f.get("targets") or [] if t not in have
                and t not in (f.get("closes") or [])] + \
               [f"{o} is still open" for o in f.get("closes") or [] if o in still_open]
        if miss:
            errs.append(f"fold-unapplied: readiness folded {q} ({f.get('change')}), but the live PRD has "
                        f"{'; '.join(miss)} — apply the fold as recorded")
    return errs


def cross_prd(path: Path) -> tuple[list[str], list[str]]:
    root, own = pm.initiative_of(path)
    m, _ = pm.manifest(path.read_text(encoding="utf-8"))
    if m is None or not root.is_dir():
        return [], []
    touched = {a.get("prd") for a in m.get("adjacent") or [] if isinstance(a, dict)} - {m.get("supersedes")}
    errs, warns = [], []
    for other in pm.prd_items(root):
        _, oid = pm.initiative_of(other)
        if oid == own:
            continue
        om, _ = pm.manifest(other.read_text(encoding="utf-8"))
        sup = om.get("supersedes") if om else None
        if sup and sup in touched:
            live = other.parent == root
            msg = (f"cites-superseded-prd: touches {sup}, which {oid} supersedes "
                   f"({'live' if live else 'candidate ' + other.stem}); record what happens if {oid} lands first")
            (errs if live else warns).append(msg)
    return list(dict.fromkeys(errs)), list(dict.fromkeys(warns))


def after_pass(path: Path) -> list[str]:
    fm = pm.frontmatter(path.read_text(encoding="utf-8"))
    return pm.ending(path, RED if str(fm.get("candidate") or "").strip('"') == "2" else SKILL,
                     pm.initiative_of(path)[1])


def main(argv: list[str]) -> int:
    args = argv[1:]
    if not args:
        print(__doc__)
        return 2
    gate = None
    if args[:1] == ["--gate"]:
        gate, args = args[1], args[2:]
    bad = 0
    for arg in args:
        errs = lint(Path(arg), gate)
        x_errs, warns = cross_prd(Path(arg))
        errs += x_errs
        warns = pm.warnings() + warns
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        for w in warns:
            print(f"WARN  {arg}\n      {w}")
        bad += bool(errs)
    if not bad and gate is None and len(args) == 1:   # the next step is prayog check's (the frontier)
        print()
        print("\n".join(ln for ln in after_pass(Path(args[0])) if not ln.startswith("Next:")))
    return 1 if bad else 0
