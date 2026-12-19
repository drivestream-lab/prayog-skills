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
| `## order` | how the change travels: what builds on what, who must accept before who sends, what can start at once |
| `## cross-cutting` | (optional) concepts every repo applies the same way: identity, errors, versioning, switching on |
| `## spikes` | (optional) what must be learnt first, each with a kill criterion |
| `## callouts` | what was not as it should be and its effect (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "impact", "repo": "<meta-repo>", "path": "docs/impact/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "ledger", "repo": "<meta-repo>", "path": "docs/contracts/ledger.yaml", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "read": ["docs/prd/INIT-XXX-001.md", "../<repo>/<path>"],
  "code_access": ["workspace"],
  "contracts": [
    {"id": "CTR-02", "api": "<provider-repo>-api", "type": "api", "provider": "<provider-repo>", "consumers": ["<consumer-repo>"],
     "version": 2, "breaking": false, "compatibility": "extension", "rollout": "<how it reaches consumers and users, in the team's words>", "asked": {"rollout": "Q3"}},
    {"id": "CTR-03", "api": "<provider-repo>-events", "type": "event", "provider": "<provider-repo>",
     "consumers": ["<consumer-repo-b>"], "version": 1, "breaking": false, "compatibility": "extension", "rollout": "<…>", "asked": {"rollout": "Q4"}}
  ],
  "decisions": [
    {"id": "SLD-01", "question": "How does the change reach <consumer-repo-b>?",
     "drivers": ["REQ-04: <the bound the PRD sets>", "<consumer-repo-b> already subscribes to <provider-repo> events"],
     "options": [{"name": "event", "pros": "no new call; <consumer-repo-b> reacts", "cons": "eventual"},
                 {"name": "call", "pros": "immediate", "cons": "<provider-repo> depends on <consumer-repo-b>"}],
     "chosen": "event", "consequences": "CTR-03 gains <entity>.<changed>; <consumer-repo-b> handles it"}
  ],
  "order": ["<lib-repo>", "<provider-repo>", "<consumer-repo-b>", "<consumer-repo>"],
  "environment": [],
  "spikes": [],
  "handoff": {"stage": "write-solution", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `author`, `differs` | the rival only (`docs/solution/{id}-rival.md`): the fresh-context record (`prayog-skills/references/judge-context.md`) and how this design differs from the solution; a rival claims nothing and asks no owner question |
| `read` | every file read: this repo's paths, a clone beside it as `../<repo>/…` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`) |
| `code_access` | the sources that read the code (`prayog-skills/references/code-access.md` § Record the source; at least one) |
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the PRD and the impact map are mandatory, the ledger optional |
| `contracts[].id` | a CTR the signed PRD defines; a contract the PRD does not name carries `q` (a `scope` question to the PRD) until the PRD adds it |
| `contracts[].api` | the interface it changes: the provider's `providesApis` name in the catalog. The version line belongs to the interface: `version` is the next after the latest of that `api` |
| `contracts[].compatibility` | `extension` (add only optional fields, operations or messages; nothing a consumer relies on changes) or `new-version` (anything else); `breaking` is true exactly for `new-version` |
| `contracts[].asked` | the owner's questions behind the one-way doors, by decision kind: `rollout` always, `breaking-change` when `breaking` (`unasked-owner-decision`) |
| `contracts[].rollout` | how the change reaches consumers and users, in the team's own words: what consumers build against before it is live, what is switched on when and for whom, which side goes first; its owner's answer (`asked.rollout`) |
| `decisions[]` | MADR: `id` (SLD-nn), `question`, `drivers`, `options` (two or more, with pros and cons), `chosen`, `consequences`; a choice the inputs do not settle carries `q` (kind `solution-design`) |
| `order` | every impacted repo once, in the order that keeps every consumer working: what builds on another repo's code after it; whoever must accept a change before whoever starts sending it |
| `environment`, `spikes` | what no repo owns yet; a `blocking` spike holds the solution until it closes |
| `folded` | (optional) the decision packet's ids (`Q2`) whose owner's changed answer this solution has folded (`prayog-skills/references/decision-packet.md` § The author) |
| `handoff` | `outcome` `pass`, or `needs-input` while a question is open; where it leads is the contract's, never written here |

Every contract version is also claimed in `docs/contracts/ledger.yaml`:
`{item, contract, api, version, breaking}` under `claims:`. The plan lane adds
`published: {repo, commit}` once the contract's gate is signed; the item's
closure moves the row to `released:`.
