"""Validate a solution: which contracts the item changes, between which repos, in what rough order.

Usage: prayog lint solution docs/solution/{id}.md

The solution sits above every repo's design: contract envelopes, the flow across
repos, a rough order, environment needs, spikes. Internal design (tables, classes,
payload fields) belongs to repo specs; a size limit keeps it out.

Manifest (```json under ## manifest):
  {item, contracts: [{id, type, provider, consumers: [...], version, breaking}],
   order: [repo, ...], environment: [...], spikes: [{id, question, kill, blocking, status}],
   handoff: {stage: write-solution, outcome: pass | needs-input, next}}

Findings:
  borrowed-answer     a declared read outside the read scope (another item's papers, the harness, transcripts)
  no-code-access      no code-access source named (references/code-access.md; contract code_access.sources)
  bad-manifest        missing / invalid manifest, contract envelope or vocabulary
  bad-stamp-lane      the stamp does not name write-solution and its lane
  missing-impact      no impact map beside it (docs/impact/{id}.md)
  not-impacted        a provider or consumer, or a repo in the order, is not in the impact
  unordered-repo      a repo in the impact is missing from the order
  two-providers       one contract id appears twice (one provider per contract version)
  untraced-contract   a contract id the signed PRD does not define, with no question to the PRD
  unknown-api         a contract's api is not among its provider's providesApis in the catalog (a new interface: v1)
  stale-version       a contract's version is not the next after the latest version of its api another item holds
                      (the ledger's claims and the provider's contracts)
  unasked-owner-decision   a contract's rollout, or a breaking contract's new version, names no answered question
                      of its owner kind (rollout, breaking-change; ask: always) in docs/solution/{id}-questions.md
  bad-contract        a contract's compatibility or rollout is missing, or breaking disagrees with it
                      (compatibility: extension | new-version; rollout: how it reaches consumers and users, in
                      the team's words)
  bad-decision        a decision lacks drivers, two options, a chosen option among them, or consequences
  missing-section     a schema section is absent (skills/write-solution/references/solution-schema.md)
  missing-claim       a contract is not claimed by this item in docs/contracts/ledger.yaml
  oversized-solution  the body is over the size limit (internal design belongs to repo specs)
  missing-rival       the solution hands over (pass) with no rival design beside it (docs/solution/{id}-rival.md)
  same-as-solution    the rival names no difference (differs), or its contracts, decisions and order are the
                      solution's
  leaked-brief        (the rival) no author {mode: new-chat | sub-agent}, or a brief carrying more than the fixed one
  borrowed-answer     (the rival) it read the solution: a rival is written from the PRD and the impact map only
  bad-handoff         handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "write-solution"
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


def ledger_rows(design: Path, part: str = "claims") -> list[dict]:
    """docs/contracts/ledger.yaml, one row per line (JSON or flow YAML), read without PyYAML. `claims`: {item,
    contract, api, version, breaking, published?: {repo, commit}} — claimed by the item's solution, published when
    its contract gate is signed; `released`: the same rows, moved there at the item's closure."""
    p = design / "docs" / "contracts" / "ledger.yaml"
    if not p.is_file():
        return []
    from prayog import yamlread as miniyaml  # never [] for an unreadable ledger: that reads as "nothing claimed" (missing-claim)
    data = miniyaml.load_file(p) or {}
    return [c for c in data.get(part) or [] if isinstance(c, dict)]


def ledger_claims(design: Path) -> list[dict]:
    return ledger_rows(design, "claims")


def item_owner(design: Path, item: str) -> str:
    """Who answers for an item's claims: its solution's stamp — the person an agent worked for, else the actor."""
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


def latest_version(design: Path, item: str, api: str, provider: str) -> int:
    """The latest version of an interface another item holds: its ledger claims, and the provider's contracts
    beside the design repo (contracts/<item>-<CTR>/v<n>/contract.md naming the api). 0 when it has none."""
    kind = pm.item_kind(design, item)[0]
    mine = {item, *(pm.superseded_ids(item, kind, pm.id_policy(design)) if kind else [])}
    seen = [int(c.get("version") or 0) for c in [*ledger_claims(design), *ledger_rows(design, "released")]
            if str(c.get("api")) == api and str(c.get("item")) not in mine and str(c.get("version")).isdigit()]
    for p in (design.parent / provider.split("/")[-1] / "contracts").glob("*/v*/contract.md"):
        cm = pm.manifest(p.read_text(encoding="utf-8"))[0] or {}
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


def design(m: dict) -> tuple:
    """What makes a design: its contracts (interface, provider, type, compatibility, rollout), its decisions'
    choices and its order."""
    return (sorted((str(c.get("api")), str(c.get("provider")), str(c.get("type")), str(c.get("compatibility")),
                    str(c.get("rollout"))) for c in m.get("contracts") or [] if isinstance(c, dict)),
            sorted(str(d.get("chosen")) for d in m.get("decisions") or [] if isinstance(d, dict)),
            [str(r).split("/")[-1] for r in m.get("order") or []])


def rival_problems(m: dict, home: Path, item: str) -> list[str]:
    """The rival design (#246 D13): written in a fresh context (`author`, the fixed brief) from the PRD and the
    impact map only, and another design than the solution."""
    errs = pm.judge_context(m, SKILL, f"{item} --rival", key="author")
    if f"docs/solution/{item}.md" in [str(r) for r in m.get("read") or []]:
        errs.append(f"borrowed-answer: the rival read docs/solution/{item}.md — a rival is written from the PRD "
                    f"and the impact map only")
    sol = home / "docs" / "solution" / f"{item}.md"
    sm = pm.manifest(sol.read_text(encoding="utf-8"))[0] or {} if sol.is_file() else {}
    if pm.blank(m.get("differs")) or (sm and design(sm) == design(m)):
        errs.append("same-as-solution: a rival is another design — fewer repos or contracts, an event for a call, "
                    "another split — and says how it differs (differs)")
    return errs


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or path.stem)
    home = path.resolve().parents[2]
    meta = pm.programme_meta(home)
    rival = path.stem == f"{item}-rival"
    impacted = impact_in(home, item)
    if impacted is None:
        errs.append(f"missing-impact: no docs/impact/{item}.md — run /map-impact first")
        impacted = set()
    prd = meta / "docs" / "prd" / f"{item}.md" if meta is not None else None
    prd_ctrs = ({str(c.get("id")) for c in pm.prd_contracts(pm.manifest(prd.read_text(encoding="utf-8"))[0] or {})}
                if prd is not None and prd.is_file() else None)
    seen: set[str] = set()
    services = catalog_services(meta)
    qlog = home / "docs" / "solution" / f"{item}-questions.md"
    asked = {q["id"]: q["fields"] for q in pm.question_blocks(qlog.read_text(encoding="utf-8"))} if qlog.is_file() else {}
    claims = {(str(c.get("contract")), str(c.get("version")), str(c.get("item"))) for c in ledger_claims(home)}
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
        if not rival and (c["id"], str(c["version"]), item) not in claims:
            errs.append(f"missing-claim: {c['id']} v{c['version']} is not claimed by {item} in "
                        f"docs/contracts/ledger.yaml — add the claim in this pull request")
        provider = str(c["provider"]).split("/")[-1]
        provides = [str(a) for a in ((services or {}).get(provider) or {}).get("providesApis") or []]
        if services is not None and c["api"] not in provides and c["version"] != 1:
            errs.append(f"unknown-api: {c['id']} changes {c['api']!r}, which the catalog does not list among "
                        f"{provider}'s providesApis {provides} — name the interface as the catalog does (a new "
                        f"interface starts at version 1)")
        want = latest_version(home, item, str(c["api"]), provider) + 1
        if c["version"] != want:
            errs.append(f"stale-version: {c['id']} claims {c['api']} v{c['version']}; the latest another item holds "
                        f"is v{want - 1}, so this version is v{want}")
        for kind in () if rival else ("rollout", *(("breaking-change",) if c["breaking"] else ())):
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
    for r in sorted(impacted - set(order)):
        errs.append(f"unordered-repo: {r} is in the impact but not in the order")
    body = pm.sections(text)
    size = sum(len(v.splitlines()) for k, v in body.items() if k != "manifest")
    if size > MAX_LINES:
        errs.append(f"oversized-solution: {size} lines outside the manifest (limit {MAX_LINES}) — keep tables, "
                    f"classes and payload fields in the repo specs")
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, item, SKILL)
    if rival:
        return errs + rival_problems(m, home, item)
    outcome = (m.get("handoff") or {}).get("outcome")
    if outcome == "pass" and not (home / "docs" / "solution" / f"{item}-rival.md").is_file():
        errs.append(f"missing-rival: hand over only with the rival design beside the solution — launch "
                    f"/write-solution {item} --rival in a fresh context (references/judge-context.md)")
    errs += pm.check_handoff(m, SKILL, outcome)
    return errs
