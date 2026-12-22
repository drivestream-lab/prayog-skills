"""Validate a solution candidate or the promoted solution: which contracts the item changes, between which repos, in
what rough order.

Usage: prayog lint solution docs/solution/{id}.md | docs/solution/{id}/{n}.md

The solution sits above every repo's design: contract envelopes, the flow across
repos, a rough order, environment needs, spikes. Internal design (tables, classes,
payload fields) belongs to repo specs; a size limit keeps it out.

Candidate 1 (docs/solution/{id}/1.md) is /write-solution's; candidate 2 is /write-solution-red's
(solution-candidate n-max 2): its manifest carries the red team's record, `red_team` {verdict, attacks
[{claim, attack, holds?}], why}. A `no-rival` verdict is the record alone: candidate 2 is then its stamp and
manifest (item, candidate, red_team, handoff, read, returned), no sections, closed — the judge never judges it.
/write-solution promote copies the candidate the tech lead chose (the evaluation's promote_decision) to the
promoted solution (docs/solution/{id}.md, `promote` {q, chosen_n, why}); /write-solution fold folds the
owner's answers into it. A major judgement of the promoted solution (review-solution at stage promoted,
outcome findings) returns it as candidate 1 with `returned`; a candidate 2 or an evaluation that does not
carry candidate 1's `returned` is the earlier pass's (superseded).

Manifest (```json under ## manifest):
  {item, candidate? (n; none on the promoted solution), contracts: [{id, api, type, provider, consumers: [...],
   version, breaking, compatibility, rollout, asked?, q?}], decisions: [...], order: [repo, ...],
   data?: [{entity, owner: repo}], environment: [...], spikes: [...], folded?: [Q<n>], returned?, red_team?,
   promote? (promoted), review? (promoted), estimate? {weeks?, calendar?}, read, code_access, sources, callouts,
   handoff: {stage, outcome: pass | needs-input (candidate) | promoted | folded (promoted) | no-rival}}

Findings:
  malformed-weeks     an estimate {weeks, calendar} (each part optional) present and malformed:
                    not whole weeks, or not an ISO week range (a missing one reads "not estimated", never refused)
  borrowed-answer     a declared read outside the read scope (another item's papers, the harness, transcripts)
  no-code-access      no code-access source named (references/code-access.md; contract code_access.sources)
  bad-manifest        missing / invalid manifest, contract envelope or vocabulary
  bad-stamp-lane      the stamp does not name the paper's author (write-solution; candidate 2:
                      write-solution-red) and its lane
  missing-impact      no impact map beside it (docs/impact/{id}.md)
  not-impacted        a provider or consumer, a repo in the order, or a data owner is not in the impact
  unordered-repo      (candidate 1, the promoted solution) a repo in the impact is missing from the order; a
                      rival (candidate 2) may touch fewer repos than the map, which is the superset
  two-providers       one contract id appears twice (one provider per contract version)
  untraced-contract   a contract id the signed PRD does not define, with no question to the PRD
  unknown-api         a contract's api is not among its provider's providesApis in the catalog (a new interface: v1)
  stale-version       a contract's version is not the next after the latest version of its api another item holds
                      (the other solutions that still stand, and the contracts on the provider's integration branch)
  unasked-owner-decision   (candidate 1, the promoted solution) a contract's rollout, or a breaking contract's
                      new version, names no answered question of its owner kind (rollout, breaking-change; ask:
                      always) in docs/solution/{id}-questions.md
  bad-contract        a contract's compatibility or rollout is missing, or breaking disagrees with it
  bad-decision        a decision lacks drivers, two options, a chosen option among them, or consequences
  missing-section     a schema section is absent (skills/write-solution/references/solution-schema.md)
  oversized-solution  the body is over the size limit (internal design belongs to repo specs)
  red-team-unattacked candidate 2 names no attack on candidate 1's load-bearing decisions
  unanchored-attack   an attack whose claim names no SLD- or CTR- id candidate 1 defines
  thin-no-rival       a no-rival record with fewer attacks than steps.write-solution-red.red-team
                      .no-rival-min-attacks, or an attack without holds (why the decision held)
  same-shape          a rival whose shape (the repos it touches, its contracts' interfaces, providers, types and
                      consumers, and who owns which data) is candidate 1's: it differs only in wording
  promote-mismatch    the promote block has no why, or names another question or candidate than the
                      evaluation's promote_decision
  promote-unasked     (promoted, while the candidates exist) no evaluation of this pass with the tech lead's
                      promote_decision behind the promote
  fold-after-major    (promoted) folded while the judgement of the promoted solution is major (findings): it
                      returns as candidate 1, it is not folded
  owner-unfolded      (promoted) folded without `folded` naming an answer the owner changed in the decision packet
  review-unfolded     (promoted) folded without `folded` naming an answered review entry whose chosen option has an
                      edit (an edit `none…` changes nothing)
  bad-review          (promoted) a review record that is not {cycle, status, entries [{q, from, answer}], comments}
  returned-live-left  a returned candidate 1 while docs/solution/{id}.md still exists: the return moves it
  superseded-candidate  a candidate 2 that does not carry candidate 1's returned: drafted again
  bad-handoff         handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "write-solution"
RED = "write-solution-red"                  # the author of candidate 2
TYPES = tuple(pm.vocab("contract_type"))
CTR = pm.id_regex("CTR")
COMPAT = ("extension", "new-version")
SECTIONS = ("summary", "context", "contracts", "decisions", "order", "callouts", "manifest")
MAX_LINES = 120


def impact_in(design: Path, item: str) -> set[str] | None:
    p = design / "docs" / "impact" / f"{item}.md"
    if not p.is_file():
        return None
    m = pm.manifest(p.read_text(encoding="utf-8"))[0] or {}
    return {str(r.get("repo")).split("/")[-1] for r in m.get("repos") or []
            if isinstance(r, dict) and r.get("verdict") in ("in", "maybe")}


def item_owner(design: Path, item: str) -> str:
    """Who answers for an item's contracts: its promoted solution's stamp — the person an agent worked for, else
    the actor."""
    p = design / "docs" / "solution" / f"{item}.md"
    fm = pm.frontmatter(p.read_text(encoding="utf-8")) if p.is_file() else {}
    return str(fm.get("on-behalf-of") or fm.get("actor") or "").strip() or "its owner (no solution stamp found)"


def catalog_services(meta: Path | None) -> dict[str, dict] | None:
    """The service catalog's services (.prayog/service-catalog-*.yaml), or None when the meta repo has none."""
    files = sorted((meta / ".prayog").glob("service-catalog-*.yaml")) if meta is not None else []
    if not files:
        return None
    from prayog import yamlread as miniyaml  # never {} for an unreadable catalog: that would skip the checks (fail open)
    return (miniyaml.load_file(files[0]) or {}).get("services") or {}


def standing_solutions(design: Path, item: str, kind: str | None) -> dict[str, dict]:
    """{item: its solution's manifest} for every other solution in docs/solution/ that still stands: not this
    item's, and not one this item or another solution there supersedes (a revision restarts its item)."""
    ids, kinds = pm.id_policy(design), pm.contract()["kind_graphs"]
    found: dict[str, tuple[str, dict]] = {}
    for p in sorted((design / "docs" / "solution").glob("*.md")):
        text = p.read_text(encoding="utf-8")
        m = pm.manifest(text)[0] or {}
        if str(m.get("item")) == p.stem:
            found[p.stem] = (str(pm.frontmatter(text).get("kind") or ""), m)
    gone = {item}
    for x, k in [*((x, k) for x, (k, _) in found.items()), (item, kind or "")]:
        if k in kinds:
            gone.update(pm.superseded_ids(x, k, ids))
    return {x: m for x, (_, m) in found.items() if x not in gone}


def latest_version(design: Path, item: str, api: str, provider: str) -> int:
    """The latest version of an interface another item holds: the solutions that still stand beside this one
    (standing_solutions), and the contracts merged on the provider's integration branch
    (contracts/<item>-<CTR>/v<n>/contract.md naming the api). 0 when it has none."""
    kind = pm.item_kind(design, item)[0]
    mine = {item, *(pm.superseded_ids(item, kind, pm.id_policy(design)) if kind else [])}
    seen = [c["version"] for m in standing_solutions(design, item, kind).values() for c in m.get("contracts") or []
            if isinstance(c, dict) and str(c.get("api")) == api and isinstance(c.get("version"), int)]
    for text in pm.integration_files(design.parent / provider.split("/")[-1], "contracts/*/v*/contract.md").values():
        cm = pm.manifest(text)[0] or {}
        if str(cm.get("api")) == api and str(cm.get("item")) not in mine and isinstance(cm.get("version"), int):
            seen.append(cm["version"])
    return max(seen, default=0)


def owner_asked(c: dict, kind: str, asked: dict[str, dict]) -> str | None:
    """None when the contract names (asked.<kind>) an answered question of that owner kind; else why not."""
    q = str((c.get("asked") or {}).get(kind) or "") if isinstance(c.get("asked"), dict) else ""
    f = asked.get(q)
    if not f:
        return f"names no question (asked.{kind}: Q<n>) in docs/solution/{{id}}-questions.md"
    if str(f.get("kind")) != kind:
        return f"names {q}, a question of kind {f.get('kind')!r}, not {kind}"
    if pm.blank(f.get("answer")):
        return f"names {q}, which is not answered yet"
    return None


def shape_of(m: dict) -> tuple:
    """What a design's shape is, never its wording: the repos it touches (its order), its contracts (interface,
    provider, type, consumers) and who owns which data. Rollout, compatibility and decision wording do not count."""
    repos = tuple(sorted(str(r).split("/")[-1] for r in m.get("order") or []))
    ctrs = tuple(sorted((str(c.get("api")), str(c.get("provider")).split("/")[-1], str(c.get("type")),
                         tuple(sorted(str(x).split("/")[-1] for x in c.get("consumers") or [])))
                        for c in m.get("contracts") or [] if isinstance(c, dict)))
    data = tuple(sorted((str(d.get("entity")), str(d.get("owner")).split("/")[-1])
                        for d in m.get("data") or [] if isinstance(d, dict)))
    return repos, ctrs, data


def defined_ids(m: dict) -> set[str]:
    """The ids a solution defines: its decisions (SLD) and its contracts (CTR)."""
    return {str(x.get("id")) for k in ("decisions", "contracts") for x in m.get(k) or [] if isinstance(x, dict)}


def red_team(m: dict, path: Path) -> list[str]:
    """Candidate 2 records the red team: its verdict (red_team_verdict), the attacks on candidate 1's load-bearing
    decisions — each naming the decision by candidate 1's id — and why the verdict follows. A rival differs from
    candidate 1 in shape; a no-rival record shows the attacks that failed."""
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
        errs.append("red-team-unattacked: candidate 2 names no attack on candidate 1's load-bearing decisions — the "
                    "red team attacks before it drafts a rival or declines one")
        attacks = []
    elif not all(isinstance(a, dict) and not pm.blank(a.get("claim")) and not pm.blank(a.get("attack"))
                 for a in attacks):
        errs.append("bad-manifest: red_team.attacks[] is {claim: the load-bearing decision, attack: the attack on "
                    "its steelman}")
        attacks = [a for a in attacks if isinstance(a, dict)]
    if m1 is not None:
        known = defined_ids(m1)
        for i, a in enumerate(attacks):
            if not set(re.findall(r"\b(?:" + pm.id_fragment("SLD") + "|" + pm.id_fragment("CTR") + r")\b", str(a.get("claim") or ""))) & known:
                errs.append(f"unanchored-attack: red_team.attacks[{i}] claim {str(a.get('claim'))[:60]!r} names no "
                            f"decision or contract candidate 1 defines — the claim attacked is candidate 1's, by its "
                            f"id (SLD-01, CTR-02)")
    if pm.blank(rt.get("why")):
        errs.append("bad-manifest: red_team.why is empty — why the verdict follows from the attacks")
    if rt.get("verdict") == "no-rival":
        need = int(((pm.contract()["nodes"].get(RED) or {}).get("red-team") or {}).get("no-rival-min-attacks") or 1)
        held = [a for a in attacks if not pm.blank(a.get("holds"))]
        if len(attacks) < need or len(held) < len(attacks):
            errs.append(f"thin-no-rival: a no-rival record shows at least {need} attacks "
                        f"(steps.{RED}.red-team.no-rival-min-attacks), each with why the decision held (holds); it "
                        f"has {len(attacks)}, {len(attacks) - len(held)} without holds")
    elif rt.get("verdict") == "rival" and m1 is not None and shape_of(m) == shape_of(m1):
        errs.append("same-shape: candidate 2 touches the same repos, with the same contracts (interface, provider, "
                    "type, consumers) and the same data owners as candidate 1 — a rival differs in shape (other "
                    "repos, other interfaces or contracts, another data owner), not only in wording")
    return errs


def no_rival_manifest(m: dict) -> bool:
    return isinstance(m.get("red_team"), dict) and m["red_team"].get("verdict") == "no-rival"


def no_rival_file(path: Path) -> bool:
    """A candidate file that is the no-rival record: closed, never judged."""
    return path.is_file() and no_rival_manifest(pm.manifest(path.read_text(encoding="utf-8"))[0] or {})


def no_rival(m: dict, item: str) -> list[str]:
    """The no-rival form: candidate 2 is the red team's record alone, handed to /evaluate-solution."""
    errs = []
    if m.get("candidate") != 2:
        errs.append(f"bad-manifest: candidate {m.get('candidate')!r} — the red team's record is candidate 2")
    extra = sorted(set(m) - {"item", "candidate", "red_team", "handoff", "read", "sources", "returned"})
    if extra:
        errs.append(f"bad-manifest: a no-rival candidate 2 is the record alone (item, candidate, red_team, handoff, "
                    f"read, sources); it has {', '.join(extra)}")
    errs += pm.check_handoff(m, RED, "no-rival")
    return errs + pm.design_reads(m, item, RED)


def returned(m: dict) -> int:
    """How many times the walk returned the promoted solution as candidate 1 (0 when never)."""
    r = m.get("returned")
    return r if isinstance(r, int) and r > 0 else 0


def walk_pass(cand_dir: Path) -> int:
    """The walk's pass: candidate 1's returned count (0 with no candidate 1)."""
    one = cand_dir / "1.md"
    return returned(pm.manifest(one.read_text(encoding="utf-8"))[0] or {}) if one.is_file() else 0


def superseded(path: Path) -> bool:
    """A paper of an earlier pass (candidate n > 1, or the evaluation, in docs/solution/{id}/) that does not carry
    candidate 1's returned: the walk writes it again."""
    if not path.is_file() or not (path.name == "evaluation.md" or (path.stem.isdigit() and int(path.stem) > 1)):
        return False
    return returned(pm.manifest(path.read_text(encoding="utf-8"))[0] or {}) != walk_pass(path.resolve().parent)


RETURNED = "returned: the promoted solution was judged major — candidate 1 again"


def stale(path: Path) -> str:
    """For the walk (prayog check reached_nodes, the frontier's why): why a paper of an earlier pass counts for
    nothing — '' when it is this pass's."""
    return f"{RETURNED}; {path.name} is of the pass before, written again in this one" if superseded(path) else ""


def major(review: Path) -> bool:
    """The judgement of the promoted solution sends it back (stage promoted, outcome findings)."""
    rm = pm.manifest(review.read_text(encoding="utf-8"))[0] or {} if review.is_file() else {}
    return rm.get("stage") == "promoted" and (rm.get("handoff") or {}).get("outcome") == "findings"


def folds(m: dict) -> set[str]:
    """The question ids a paper has folded: `folded`, and every question its contracts and decisions name."""
    out = {str(q) for q in m.get("folded") or []}
    for x in [*(m.get("contracts") or []), *(m.get("decisions") or [])]:
        if isinstance(x, dict):
            out.add(str(x.get("q") or ""))
            out |= {str(v) for v in (x.get("asked") or {}).values()} if isinstance(x.get("asked"), dict) else set()
    return out - {""}


def unfolded_answers(m: dict, n: int, blocks: list[dict]) -> list[tuple[str, str]]:
    """(Q id, kind) of each answered question that applies to candidate n (not the promote question or an
    escalation: those are executed) that the candidate has not folded (`folded`, or a contract's or decision's
    question)."""
    have = folds(m)
    return [(q["id"], str(q["fields"].get("kind") or "")) for q in blocks
            if not pm.blank(q["fields"].get("answer")) and q["fields"].get("kind") != "solution-choice"
            and not (pm.decision_kind(str(q["fields"].get("kind") or "")) or {}).get("escalation")
            and n in pm.applies_to(q, n) and q["id"] not in have]


def owner_unfolded(m: dict, packet: Path) -> list[str]:
    """The fold folds every answer the owner changed in the packet (another option, their own words), and every
    answered review entry whose option has an edit: its id in `folded`. A changed root never reaches the fold
    (major); an edit `none…` changes nothing."""
    if not packet.is_file():
        return []
    have, roots, errs = folds(m), set(pm.contract()["decision_packet"]["roots"]), []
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
                        f"the fold applies it and names {b['id']} in folded")
        elif pm.packet_changed(b):
            errs.append(f"owner-unfolded: the owner changed {b['id']} in the decision packet; the fold applies the "
                        f"answer and names {b['id']} in folded")
    return errs


def check_promote(path: Path, item: str, m: dict, outcome: str | None) -> list[str]:
    """The promoted solution's promote block is this pass's evaluation's promote_decision (the tech lead's
    answer); a major judgement returns the solution, never folds it; the fold folds the owner's answers."""
    promote = m.get("promote")
    if not isinstance(promote, dict):
        return ["bad-manifest: the promoted solution needs a promote block {q, chosen_n, why}"]
    errs = []
    if pm.blank(promote.get("why")):
        errs.append("promote-mismatch: promote.why is empty; it is the tech lead's answer to the promote question")
    sdir = path.resolve().parent
    cand_dir = sdir / item
    if cand_dir.is_dir():             # the candidates drop at the solution gate; check while they exist
        evaluation = cand_dir / "evaluation.md"
        pd = (pm.manifest(evaluation.read_text(encoding="utf-8"))[0] or {}).get("promote_decision") \
            if evaluation.is_file() and not superseded(evaluation) else None
        if not isinstance(pd, dict):
            errs.append(f"promote-unasked: no evaluation of this pass records the tech lead's promote_decision "
                        f"(docs/solution/{item}/evaluation.md) — the candidates are compared and the tech lead "
                        f"answers before a promote")
        else:
            errs += [f"promote-mismatch: promote.{k} {promote.get(k)!r}; the evaluation's promote_decision says "
                     f"{pd.get(k)!r}" for k in ("q", "chosen_n") if promote.get(k) != pd.get(k)]
    if outcome == "folded":
        if major(sdir / f"{item}-review.md"):
            errs.append(f"fold-after-major: the judgement of the promoted solution is major (findings): it returns "
                        f"as candidate 1 (docs/solution/{item}/1.md, returned), it is not folded")
        errs += owner_unfolded(m, sdir / f"{item}-decisions.md")
    rv = m.get("review")
    if rv is not None and not (isinstance(rv, dict) and isinstance(rv.get("cycle"), int)
                               and rv.get("status") in pm.vocab("packet_status")
                               and isinstance(rv.get("comments", []), list)
                               and isinstance(rv.get("entries"), list) and all(
                                   isinstance(x, dict) and pm.REVIEW_FROM.match(str(x.get("from", "")))
                                   and not pm.blank(x.get("q")) and not pm.blank(x.get("answer"))
                                   for x in rv["entries"])):
        errs.append("bad-review: review is {cycle, status, entries: [{q, from: review <check> <ref>, answer}], "
                    "comments: [...]} — the owner's review as the packet recorded it")
    return errs


def where(path: Path) -> tuple[str, int | None]:
    """(the item, the candidate n — None for the promoted solution) from the paper's path."""
    if path.stem.isdigit():
        return path.resolve().parent.name, int(path.stem)
    return path.stem, None


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    item, cand = where(path)
    author = RED if cand == 2 else SKILL
    errs = pm.check_stamp(pm.frontmatter(text), author)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or item)
    home = pm.docs_root(path)
    cand_dir = home / "docs" / "solution" / item
    if m.get("candidate") != cand:
        errs.append(f"bad-manifest: candidate {m.get('candidate')!r}; the paper at {path.name} is "
                    f"{'the promoted solution (no candidate)' if cand is None else f'candidate {cand}'}")
    if m.get("returned") is not None and not returned(m):
        errs.append("bad-manifest: returned is an int >= 1: how many times the promoted solution came back as "
                    "candidate 1")
    if cand == 1 and returned(m) and (home / "docs" / "solution" / f"{item}.md").is_file():
        errs.append(f"returned-live-left: candidate 1 is the returned solution, but docs/solution/{item}.md still "
                    f"exists — the return moves it back to docs/solution/{item}/1.md")
    if cand is not None and cand > 1 and superseded(path):
        errs.append(f"superseded-candidate: candidate {cand} carries returned {returned(m)}; candidate 1 is at "
                    f"{walk_pass(cand_dir)} — it was written for an earlier pass and is drafted again")
    if cand == 2:
        errs += red_team(m, path)
        if no_rival_manifest(m):
            return list(dict.fromkeys(errs + no_rival(m, item)))
    errs += pm.estimate_problems(m.get("estimate"), "estimate")
    meta = pm.programme_meta(home)
    impacted = impact_in(home, item)
    if impacted is None:
        errs.append(f"missing-impact: no docs/impact/{item}.md — run /map-impact first")
        impacted = set()
    prd = meta / "docs" / "prd" / f"{item}.md" if meta is not None else None
    prd_ctrs = ({str(c.get("id")) for c in pm.prd_contracts(pm.manifest(prd.read_text(encoding="utf-8"))[0] or {})}
                if prd is not None and prd.is_file() else None)
    errs += pm.register_problems(m.get("assumptions"), "solution", "the solution")
    errs += pm.unclosed("solution", pm.handed_to("solution", pm.item_registers(item, meta=meta) + [
        x for x in pm.item_registers(item, design=home) if x[0] == "the impact map"]), m.get("assumptions"))
    errs += pm.spike_problems(m)
    seen: set[str] = set()
    services = catalog_services(meta)
    qlog = home / "docs" / "solution" / f"{item}-questions.md"
    asked = {q["id"]: q["fields"] for q in pm.question_blocks(qlog.read_text(encoding="utf-8"))} if qlog.is_file() else {}
    for c in m.get("contracts") or []:
        if not isinstance(c, dict) or not CTR.match(str(c.get("id"))) or c.get("type") not in TYPES \
                or not c.get("provider") or not isinstance(c.get("consumers"), list) \
                or not isinstance(c.get("version"), int) or not isinstance(c.get("breaking"), bool) \
                or not c.get("api"):
            errs.append(f"bad-manifest: a contract envelope is {{id: CTR-n, api: <the interface it changes, a "
                        f"catalog providesApis name>, type: {'|'.join(TYPES)}, provider, consumers: [...], "
                        f"version: int, breaking: bool}}: {c}")
            continue
        if prd_ctrs is not None and c["id"] not in prd_ctrs and not c.get("q"):
            errs.append(f"untraced-contract: {c['id']} is not a contract the signed PRD defines — adopt the PRD's "
                        f"CTR ids; a contract the PRD does not name is a question to the PRD (q: Q<n>)")
        if c["id"] in seen:
            errs.append(f"two-providers: {c['id']} is declared twice — one provider per contract version")
        seen.add(c["id"])
        for r in [c["provider"], *c["consumers"]]:
            if impacted and str(r).split("/")[-1] not in impacted:
                errs.append(f"not-impacted: {c['id']} names {r}, which the impact map does not have in")
        provider = str(c["provider"]).split("/")[-1]
        provides = [str(a) for a in ((services or {}).get(provider) or {}).get("providesApis") or []]
        if services is not None and c["api"] not in provides and c["version"] != 1:
            errs.append(f"unknown-api: {c['id']} changes {c['api']!r}, which the catalog does not list among "
                        f"{provider}'s providesApis {provides} — name the interface as the catalog does (a new "
                        f"interface starts at version 1)")
        want = latest_version(home, item, str(c["api"]), provider) + 1
        if c["version"] != want:
            errs.append(f"stale-version: {c['id']} names {c['api']} v{c['version']}; the latest another item holds "
                        f"is v{want - 1}, so this version is v{want}")
        for kind in () if cand == 2 else ("rollout", *(("breaking-change",) if c["breaking"] else ())):
            why = owner_asked(c, kind, asked)
            if why:
                errs.append(f"unasked-owner-decision: {c['id']}'s {kind} is its owner's decision (decision_kinds, "
                            f"ask: always); it {why}")
        if c.get("compatibility") not in COMPAT or not str(c.get("rollout") or "").strip():
            errs.append(f"bad-contract: {c['id']} names compatibility ({' | '.join(COMPAT)}) and its rollout: how "
                        f"the change reaches consumers and users, in the team's words")
        elif (c["compatibility"] == "new-version") != bool(c["breaking"]):
            errs.append(f"bad-contract: {c['id']} is breaking={str(c['breaking']).lower()} but compatibility is "
                        f"{c['compatibility']} — a breaking change is a new version, an extension never breaks")
    for d in m.get("decisions") or []:
        opts = [o.get("name") if isinstance(o, dict) else o for o in (d.get("options") or [])] if isinstance(d, dict) else []
        if not isinstance(d, dict) or not pm.id_regex("SLD").match(str(d.get("id"))) or not d.get("drivers") \
                or len(opts) < 2 or d.get("chosen") not in opts or not d.get("consequences"):
            errs.append(f"bad-decision: a decision is {{id: SLD-nn, question, drivers: [...], options: [two or more], "
                        f"chosen: one of them, consequences}}: {d}")
    secs = pm.sections(text)
    for s in SECTIONS:
        if s not in secs:
            errs.append(f"missing-section: ## {s}")
    order = [str(r).split("/")[-1] for r in m.get("order") or []]
    for r in order:
        if impacted and r not in impacted:
            errs.append(f"not-impacted: the order names {r}, which the impact map does not have in")
    for d in m.get("data") or []:
        if not isinstance(d, dict) or pm.blank(d.get("entity")) or pm.blank(d.get("owner")):
            errs.append(f"bad-manifest: a data entry is {{entity, owner: the repo that owns it}}: {d}")
        elif impacted and str(d["owner"]).split("/")[-1] not in impacted:
            errs.append(f"not-impacted: {d['entity']} is owned by {d['owner']}, which the impact map does not have in")
    for r in [] if cand == 2 else sorted(impacted - set(order)):   # the map is the superset: a rival may touch fewer
        errs.append(f"unordered-repo: {r} is in the impact but not in the order")
    body = pm.sections(text)
    size = sum(len(v.splitlines()) for k, v in body.items() if k != "manifest")
    if size > MAX_LINES:
        errs.append(f"oversized-solution: {size} lines outside the manifest (limit {MAX_LINES}) — keep tables, "
                    f"classes and payload fields in the repo specs")
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, item, author)
    outcome = (m.get("handoff") or {}).get("outcome")
    if cand is None:
        errs += check_promote(path, item, m, outcome)
        errs += pm.check_handoff(m, SKILL, outcome if outcome in ("promoted", "folded") else "promoted")
    else:
        if m.get("promote") is not None or m.get("review") is not None:
            errs.append("bad-manifest: a candidate has no promote or review block (the promoted solution's)")
        errs += pm.check_handoff(m, author, outcome if outcome in ("pass", "needs-input") else "pass")
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    item, cand = where(path)
    return pm.ending(path, RED if cand == 2 else SKILL, item)
