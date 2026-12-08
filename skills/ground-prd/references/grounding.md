# Grounding checks and manifest

`/ground-prd` runs G1–G7 for the live PRD against this repo. Build every
example from **this** PRD and this repo; this file states rules only.

## Checks

| Check | Rule |
|---|---|
| **G1 Ownership** | For each CAP and REQ: is this repo where it is built or changed? Use the PRD's contracts (provider, consumer), the repo's role in `config/service-catalog*.yaml` on meta when present, and the code. `out` needs a why naming what this repo owns instead. |
| **G2 As-built** | For each in id: the code that exists now — a path under `source_roots` (or tests) and a symbol in it (function, class, route, component, table, test name). When nothing exists yet, `searched`: the paths you looked in. An in id is never left without one of the two. |
| **G3 Contracts** | For each CTR: this repo's role, `provider`, `consumer` or `none`, with the evidence (the handler or client that exists) or the paths searched. A provider or consumer role means the repo is in for the REQs that contract serves. |
| **G4 Fit** | Does the PRD's wording fit what the code does today (names, states, limits, existing behaviour it would change)? A mismatch the PRD did not foresee is an open item. |
| **G5 Assessment** | `gaps` (what must be built), `impact` (existing behaviour, data and callers that change), `harness` (the repo's test command, read from its build manifest and `tests/`, and whether it collects `tests/acceptance/` — where `/build-task` will put this initiative's tests; if it does not, that is an engineering item), `risks` (what could make the spec wrong). Every statement names its PRD id. |
| **G6 Routing** | Each open item takes one `route`. **product**: what a user sees, is refused, keeps after a failure, or scope — the PM answers. **domain**: the business source of truth for a value or rule — the PM answers, bringing it from its owner. **engineering**: interfaces, data shape, module boundaries, retries, test policy — stays for `/write-spec`. **auto-fix**: a mechanical correction (a stale name, a broken reference) — say what was fixed or must be. When unsure between product and engineering, ask: does any option change what a user experiences? If yes, product. |
| **G7 Verdict** | Derived from the facts (see the SKILL's verdict table); never chosen. |

## Manifest

```json
{
  "prd": "<id>",
  "prd_source": {"repo": "<owner>/<meta>", "via": "pr", "pr": 4, "sha": "<40-hex merge commit>"},
  "read": ["docs/grounding/<id>/prd.md", "<source_root>/<module>"],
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
    {"id": "CTR-01", "role": "provider",
     "evidence": [{"path": "<source_root>/<file>", "symbol": "<handler>"}]}
  ],
  "items": [
    {"id": "GRI-01", "route": "product", "refs": ["REQ-02"], "text": "<the open item>",
     "q": "Q1", "changes_prd": false},
    {"id": "GRI-02", "route": "engineering", "refs": ["CTR-01"], "text": "<the open item>",
     "for_spec": "<the decision /write-spec must make>"},
    {"id": "GRI-03", "route": "auto-fix", "refs": ["REQ-01"], "text": "<the open item>",
     "fix": "<what was or must be corrected>"}
  ],
  "programme_repos": ["<this repo>", "<another repo of the programme>"],
  "harness": {"command": "<the repo's test command>", "runs_acceptance": false, "item": "GRI-04"},
  "verdict": "in",
  "handoff": {"stage": "ground-prd", "outcome": "pass", "next": "write-spec"}
}
```

| Key | Rule |
|---|---|
| `prd` | the initiative id |
| `intake_source` | instead of `prd_source`, for a kind with no prd gate on its path: `{repo: <owner/name of the repo holding the intake issue>, issue: <number>}`; the snapshot `docs/grounding/{id}/intake.md` is of that issue (`ungrounded-intake`), its body carries the board marker (`unmarked-intake`), its triage record is a triage-item stamp of the kind (`untriaged-intake`), and each REQ it mints quotes the body (`unquoted-req`) |
| `prd_source` | where the snapshot `docs/grounding/{id}/prd.md` came from: `repo` (owner/name of meta), `via` (contract `prd_via`: `clone` or `pr`), the 40-hex commit `sha`, and `pr` when via `pr` (`ungrounded-prd`). Where a meta clone is beside the repo, the snapshot must equal it (`stale-prd`) |
| `caps[]`, `reqs[]`, `contracts[]` | one entry per PRD id (`uncovered-id`); `verdict` is a contract `cap_verdict`; `role` a `contract_role` |
| `evidence[]` | `{path, symbol}`: the path exists in this clone (`missing-path`) and the symbol occurs in that file (`phantom-symbol`) |
| `searched[]` | for an in id with no evidence: existing paths you looked in (`unsearched`) |
| `why` | required for `out` |
| `items[]` | every open question still in the live PRD has a `product` (or `domain`) item naming its `OPQ-*` and a question recommending the PRD's default (`unconfirmed-open-question`). `route` is a contract `route`. `product` / `domain` name their `q` in `questions.md` (`unasked-product`) and `changes_prd`; `engineering` names `for_spec`; `auto-fix` names `fix`. Every question in `questions.md` belongs to a product or domain item (`misrouted`) |
| `programme_repos` | the programme's repos from meta's service catalog, this repo included (`bad-programme`); a contract party not in it is an outside system |
| `harness` | `command` (the repo's test command) and `runs_acceptance` (does it collect `tests/acceptance/`?); when `false`, `item` names the engineering item carrying the fix (`harness-gap`) |
| `verdict` | contract `ground_verdict`, as derived (`wrong-verdict`) |
| `handoff` | `outcome` from the contract `handoff.ground_outcome`; `next` from the workflow (`bad-handoff`) |
