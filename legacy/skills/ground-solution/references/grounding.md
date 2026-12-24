# Grounding checks and manifest

`/ground-solution` runs G1–G7 for this repo's share of the signed solution against this repo. Build every
example from **this** item's papers and this repo; this file states rules only.

## Checks

| Check | Rule |
|---|---|
| **G1 Ownership** | For each CAP and REQ: is this repo where it is built or changed? The signed impact map says why the repo is in and the solution which contracts it provides or consumes; use them, the repo's role in `.prayog/service-catalog*.yaml` on meta when present, and the code. `out` needs a why naming what this repo owns instead. |
| **G2 As-built** | For each in id: the code that exists now — a path in this repo and a symbol in it (function, class, route, component, table, test name). When nothing exists yet, `searched`: the paths you looked in. An in id is never left without one of the two. |
| **G3 Contracts** | For each contract of the signed solution: this repo's role, `provider`, `consumer` or `none`, as the solution gives it; for a provider or consumer, the signed `version`, the `sha256` of the contract file read on its provider's integration branch, and the evidence (the handler or client that exists) or the paths searched. A provider or consumer role means the repo is in for the REQs that contract serves. |
| **G4 Fit** | Is the code as the solution, the impact map and each contract assumed (names, states, limits, existing behaviour they would change)? Each assumption about this repo is confirmed from the code with its source, refuted (an open item: the signed solution is wrong for this repo), or an `open` entry of the `assumptions` register when only the spec lane can settle it. |
| **G5 Assessment** | `gaps` (what must be built), `impact` (existing behaviour, data and callers that change), `harness` (the repo's test command, read from its build manifest and `tests/`, where it keeps its tests, and whether it can run this initiative's acceptance tests there; if it cannot, that is an engineering item), `risks` (what could make the spec wrong). Every statement names its PRD or contract id. |
| **G6 Routing** | Each open item takes one `route`. **product**: what a user sees, is refused, keeps after a failure, or scope — the PM answers. **domain**: the business source of truth for a value or rule — the PM answers, bringing it from its owner. **engineering**: interfaces, data shape, module boundaries, retries, test policy — stays for `/write-spec`. **auto-fix**: a mechanical correction (a stale name, a broken reference) — say what was fixed or must be. When unsure between product and engineering, ask: does any option change what a user experiences? If yes, product. |
| **G7 Verdict** | Derived from the facts (see the SKILL's verdict table); never chosen. |

## Manifest

```json
{
  "item": "<id>",
  "solution_source": {"repo": "<owner>/<design>", "via": "pr", "pr": 4, "sha": "<40-hex merge commit>"},
  "read": ["docs/grounding/<id>/solution.md", "<source_root>/<module>"],
  "caps": [
    {"id": "CAP-01", "verdict": "in", "why": "<what this repo builds for it>"}
  ],
  "reqs": [
    {"id": "REQ-01", "cap": "CAP-01", "verdict": "in",
     "evidence": [{"path": "<source_root>/<file>", "symbol": "<name in that file>"}]},
    {"id": "REQ-02", "cap": "CAP-01", "verdict": "in",
     "evidence": [], "searched": ["<source_root>/<dir>"]},
    {"id": "REQ-03", "cap": "CAP-02", "verdict": "out", "why": "<which repo owns it>"}
  ],
  "contracts": [
    {"id": "CTR-01", "role": "provider", "version": 1, "sha256": "<64-hex of the contract file>",
     "evidence": [{"path": "<source_root>/<file>", "symbol": "<handler>"}]},
    {"id": "CTR-02", "role": "none"}
  ],
  "assumptions": [
    {"id": "ASM-04", "assumption": "<what the solution assumed about this repo>", "kind": "code",
     "evidence": "none", "confirm_by": {"who": "tech-lead", "stage": "spec"}, "status": "open",
     "status_note": "", "if_false": "<what changes in the spec>"}
  ],
  "items": [
    {"id": "GRI-01", "route": "product", "refs": ["REQ-02"], "text": "<the open item>",
     "q": "Q1", "changes_solution": false},
    {"id": "GRI-02", "route": "engineering", "refs": ["CTR-01"], "text": "<the open item>",
     "for_spec": "<the decision /write-spec must make>"},
    {"id": "GRI-03", "route": "auto-fix", "refs": ["REQ-01"], "text": "<the open item>",
     "fix": "<what was or must be corrected>"}
  ],
  "programme_repos": ["<this repo>", "<another repo of the programme>"],
  "harness": {"command": "<the repo's test command>", "runs_acceptance": false, "item": "GRI-04"},
  "verdict": "in",
  "handoff": {"stage": "ground-solution", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `item` | the initiative id |
| `solution_source` | where the snapshot `docs/grounding/{id}/solution.md` came from: `repo` (owner/name of the solution-design repo), `via` (contract `solution_via`: `clone` or `pr`), the 40-hex commit `sha`, and `pr` when via `pr` (`ungrounded-solution`). The snapshot must equal the solution on the solution-design repo's integration branch (`stale-solution`) |
| `caps[]`, `reqs[]` | one entry per CAP and REQ of the signed PRD on meta (`uncovered-id`); `verdict` is a contract `cap_verdict` |
| `contracts[]` | one entry per contract of the signed solution (`uncovered-id`); `role` the `contract_role` the solution gives this repo; a provider or consumer names the signed `version` and the `sha256` of the contract file on its provider's integration branch (`ungrounded-contract`), which must still match (`stale-contract`) |
| `assumptions[]` | the register (`prayog-skills/references/assumptions.md`, `bad-register`): what the code confirms, closed with its source; what only the spec lane can settle, `open` — the work-manifest's register holds each open one (`assumption-unregistered`) |
| `evidence[]` | `{path, symbol}`: the path exists in this clone (`missing-path`) and the symbol occurs in that file (`phantom-symbol`) |
| `searched[]` | for an in id with no evidence: existing paths you looked in (`unsearched`) |
| `why` | required for `out` |
| `items[]` | `route` is a contract `route`. `product` / `domain` name their `q` in `questions.md` (`unasked-product`) and `changes_solution`; `engineering` names `for_spec`; `auto-fix` names `fix`. Every question in `questions.md` belongs to a product or domain item (`misrouted`) |
| `programme_repos` | the programme's repos from meta's `.prayog/programme.json`, this repo included (`bad-programme`); a contract party not in it is an outside system |
| `harness` | `command` (the repo's test command) and `runs_acceptance` (can it run the item's acceptance tests, where the team keeps its tests?); when `false`, `item` names the engineering item carrying the fix (`harness-gap`) |
| `verdict` | contract `ground_verdict`, as derived (`wrong-verdict`) |
| `handoff` | `{stage, outcome}`: `outcome` from the contract `handoff.ground_outcome`; never `next` (`bad-handoff`) |
