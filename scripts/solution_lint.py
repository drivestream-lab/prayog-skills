"""Validate a solution: which contracts the item changes, between which repos, in what rough order (rc.9, #193).

Usage: solution_lint.py docs/solution/{id}.md

The solution sits above every repo's design: contract envelopes, the flow across
repos, a rough order, environment needs, spikes. Internal design (tables, classes,
payload fields) belongs to repo specs; a size limit keeps it out.

Manifest (```json under ## manifest):
  {item, contracts: [{id, type, provider, consumers: [...], version, breaking}],
   order: [repo, ...], environment: [...], spikes: [{id, question, kill, blocking, status}],
   handoff: {stage: write-solution, outcome: pass | findings, next}}

Findings:
  bad-manifest        missing / invalid manifest, contract envelope or vocabulary
  bad-stamp-lane      the stamp does not name write-solution and its lane
  missing-impact      no impact map beside it (docs/impact/{id}.md)
  not-impacted        a provider or consumer, or a repo in the order, is not in the impact
  unordered-repo      a repo in the impact is missing from the order
  two-providers       one contract id appears twice (one provider per contract version)
  untraced-contract   a contract id the signed PRD does not define, with no question to the PRD
  bad-contract        a contract's compatibility or rollout is missing, or breaking disagrees with it
                      (compatibility: extension | new-version; rollout: stub | flag | release)
  bad-decision        a decision lacks drivers, two options, a chosen option among them, or consequences
  missing-section     a schema section is absent (skills/write-solution/references/solution-schema.md)
  missing-claim       a contract is not claimed by this item in docs/contracts/ledger.yaml
  oversized-solution  the body is over the size limit (internal design belongs to repo specs)
  bad-handoff         handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "write-solution"
TYPES = ("api", "event", "schema", "library")
CTR = pm.id_regex("CTR")
COMPAT = ("extension", "new-version")
ROLLOUT = ("stub", "flag", "release")
SECTIONS = ("summary", "context", "contracts", "decisions", "order", "callouts", "manifest")
MAX_LINES = 120


def impact_in(meta: Path, item: str) -> set[str] | None:
    p = meta / "docs" / "impact" / f"{item}.md"
    if not p.is_file():
        return None
    m = pm.manifest(p.read_text(encoding="utf-8"))[0] or {}
    return {str(r.get("repo")).split("/")[-1] for r in m.get("repos") or []
            if isinstance(r, dict) and r.get("verdict") in ("in", "maybe")}


def ledger_claims(meta: Path) -> list[dict]:
    """docs/contracts/ledger.yaml: `claims:` rows {item, contract, api, version, breaking}, one per line (JSON or
    flow YAML), read without PyYAML."""
    p = meta / "docs" / "contracts" / "ledger.yaml"
    if not p.is_file():
        return []
    import miniyaml  # never [] for an unreadable ledger: that reads as "nothing claimed" (missing-claim)
    data = miniyaml.load_file(p) or {}
    return [c for c in data.get("claims") or [] if isinstance(c, dict)]


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or path.stem)
    meta = path.resolve().parents[2]
    impacted = impact_in(meta, item)
    if impacted is None:
        errs.append(f"missing-impact: no docs/impact/{item}.md — run /map-impact first")
        impacted = set()
    prd = meta / "docs" / "prd" / f"{item}.md"
    prd_ctrs = ({str(x.get("id")) for x in (pm.manifest(prd.read_text(encoding="utf-8"))[0] or {}).get("contracts")
                 or [] if isinstance(x, dict)} if prd.is_file() else None)
    seen: set[str] = set()
    claims = {(str(c.get("contract")), str(c.get("version")), str(c.get("item"))) for c in ledger_claims(meta)}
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
        if (c["id"], str(c["version"]), item) not in claims:
            errs.append(f"missing-claim: {c['id']} v{c['version']} is not claimed by {item} in "
                        f"docs/contracts/ledger.yaml — add the claim in this pull request")
        if c.get("compatibility") not in COMPAT or c.get("rollout") not in ROLLOUT:
            errs.append(f"bad-contract: {c['id']} names compatibility ({' | '.join(COMPAT)}) and rollout "
                        f"({' | '.join(ROLLOUT)})")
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
    errs += pm.check_handoff(m, SKILL, (m.get("handoff") or {}).get("outcome"))
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    errs = lint(Path(argv[1]))
    print("FAIL" if errs else "PASS", argv[1])
    for e in errs:
        print("  " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
