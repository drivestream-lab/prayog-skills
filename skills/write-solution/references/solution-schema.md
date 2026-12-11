# Solution schema (`docs/solution/{id}.md`)

The solution says how a signed PRD's contracts span the impacted repos: for
each contract the PRD defines (by its CTR id), the interface it changes, who
provides and who consumes it, its version, whether it breaks, and how it rolls
out — plus the order and the decisions behind them. It stays at the level of
repos and contracts (C4 context and containers): tables, classes and payload
fields belong in the contracts and the repos' specs.

## Sections

| Section | Holds |
|---|---|
| `## summary` | one paragraph: the change across repos in plain words |
| `## context` | the impacted repos and the contracts between them (a short list or a C4 context diagram in text) |
| `## contracts` | one block per CTR: the interface (`api`), type, provider, consumers, version, compatibility, rollout, and the PRD row it traces to |
| `## decisions` | one block per solution decision (MADR): the question, drivers, options with pros and cons, the choice, consequences |
| `## order` | how the change travels: providers before consumers, what can start on a stub |
| `## cross-cutting` | (optional) concepts every repo applies the same way: identity, errors, versioning, flags |
| `## spikes` | (optional) what must be learnt first, each with a kill criterion |
| `## callouts` | what was not as it should be and its effect (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "prd", "repo": "shop-meta", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "impact", "repo": "shop-meta", "path": "docs/impact/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "ledger", "repo": "shop-meta", "path": "docs/contracts/ledger.yaml", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "contracts": [
    {"id": "CTR-02", "api": "shop-orders-api", "type": "api", "provider": "shop-orders", "consumers": ["shop-web"],
     "version": 2, "breaking": false, "compatibility": "extension", "rollout": "flag"},
    {"id": "CTR-03", "api": "shop-order-events", "type": "event", "provider": "shop-orders",
     "consumers": ["shop-notify"], "version": 1, "breaking": false, "compatibility": "extension", "rollout": "stub"}
  ],
  "decisions": [
    {"id": "SLD-01", "question": "How does the cancel reach the shopper's email?",
     "drivers": ["REQ-04: email within 5 minutes", "notify already subscribes to order events"],
     "options": [{"name": "event", "pros": "no new call; notify reacts", "cons": "eventual"},
                 {"name": "call", "pros": "immediate", "cons": "orders depends on notify"}],
     "chosen": "event", "consequences": "CTR-03 gains order.cancelled; notify handles it"}
  ],
  "order": ["shop-common", "shop-orders", "shop-notify", "shop-web"],
  "environment": [],
  "spikes": [],
  "handoff": {"stage": "write-solution", "outcome": "pass", "next": "<steps.write-solution.outcomes.pass>"}
}
```

| Key | Rule |
|---|---|
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the PRD and the impact map are mandatory, the ledger optional |
| `contracts[].id` | a CTR the signed PRD defines; a contract the PRD does not name carries `q` (a `scope` question to the PRD) until the PRD adds it |
| `contracts[].api` | the interface it changes: the provider's `providesApis` name in the catalog. The version line belongs to the interface: `version` is the next after the latest of that `api` |
| `contracts[].compatibility` | `extension` (add only optional fields, operations or messages; nothing a consumer relies on changes) or `new-version` (anything else); `breaking` is true exactly for `new-version` |
| `contracts[].rollout` | `stub` (consumers build on the published stub), `flag` (shipped dark, switched on when every provider it needs is live), `release` (consumers wait for the provider's release — libraries) |
| `decisions[]` | MADR: `id` (SLD-nn), `question`, `drivers`, `options` (two or more, with pros and cons), `chosen`, `consequences`; a choice the inputs do not settle carries `q` (kind `solution-design`) |
| `order` | every impacted repo once; a provider before its consumers where rollout is `release` |
| `environment`, `spikes` | what no repo owns yet; a `blocking` spike holds the solution until it closes |
| `handoff` | `outcome` `pass`, or `needs-input` while a question is open; `next` as `steps.write-solution.outcomes` names it |

Every contract version is also claimed in `docs/contracts/ledger.yaml`:
`{item, contract, api, version, breaking}` under `claims:`.
