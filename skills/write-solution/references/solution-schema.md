# Solution schema (`docs/solution/{id}/{n}.md`, `docs/solution/{id}.md`)

One schema for both candidates (`docs/solution/{id}/1.md` by `/write-solution`, `docs/solution/{id}/2.md` by
`/write-solution-red`) and the promoted solution (`docs/solution/{id}.md`).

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
| `## decisions` | one block per solution decision: the question, drivers, options with pros and cons, the choice, consequences |
| `## order` | how the change travels: what builds on what, who must accept before who sends, what can start at once |
| `## cross-cutting` | (optional) concepts every repo applies the same way: identity, errors, versioning, switching on |
| `## spikes` | (optional) what must be learnt first, each with a kill criterion |
| `## callouts` | what was not as it should be and its effect (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "candidate": 1,
  "sources": [
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "impact", "repo": "<design-repo>", "path": "docs/impact/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"}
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
  "data": [{"entity": "<entity>", "owner": "<provider-repo>"}],
  "environment": [],
  "spikes": [],
  "handoff": {"stage": "write-solution", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `candidate` | `n` of `docs/solution/{id}/{n}.md`; none on the promoted solution |
| `red_team` | (candidate 2, written by `/write-solution-red`) the red team's record: `{verdict, attacks: [{claim, attack, holds?}], why}`. `verdict`: `rival` / `no-rival` (`red_team_verdict`). Each attack's `claim` names the candidate 1 decision or contract it attacks by its id (`SLD-nn`, `CTR-nn`; `unanchored-attack`); `attack` is the attack on that decision's strongest form. A rival's shape differs from candidate 1's — other repos, other interfaces or contracts, another data owner — never only its wording or rollout (`same-shape`). A `no-rival` record is the manifest alone (`item`, `candidate`, `red_team`, `handoff`, `read`, `sources`) and shows the attacks that failed: at least `steps.write-solution-red.red-team.no-rival-min-attacks`, each with `holds`, why the decision held (`thin-no-rival`). `why`: the cost of candidate 1 the rival removes, or why no design is stronger (`red-team-unattacked`) |
| `returned` | how many times a major judgement returned the promoted solution as candidate 1 (omit before the first return); candidate 2 and the evaluation written after a return carry candidate 1's, and one that does not is an earlier pass's (`superseded-candidate`, `superseded-evaluation`). A returned candidate 1 leaves no promoted solution (`returned-live-left`) |
| `promote` | (promoted) `{q, chosen_n, why}`: the evaluation's `promote_decision`, unchanged (`promote-mismatch`, `promote-unasked`) |
| `review` | (promoted, written by `/resolve-solution`) the owner's review of the promoted solution: `{cycle, status, entries: [{q, from: review <check> <ref>, answer}], comments}`; the solution gate refuses without a resolved one that asked every gap the sweep (`prayog lint solution-gaps`) finds (`review-unresolved`, `bad-review`) |
| `data` | (optional) who owns which data: `{entity, owner}`, the owner a repo the impact map has in (`not-impacted`); part of the design's shape |
| `read` | every file read: this repo's paths, a clone beside it as `../<repo>/…` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`) |
| `code_access` | the sources that read the code (`prayog-skills/references/code-access.md` § Record the source; at least one) |
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the PRD and the impact map are mandatory |
| `contracts[].id` | a CTR the signed PRD defines; a contract the PRD does not name carries `q` (a `scope` question to the PRD) until the PRD adds it |
| `contracts[].api` | the interface it changes: the provider's `providesApis` name in the catalog. The version line belongs to the interface: `version` is the next after the latest of that `api` another item holds: the other solutions that still stand in `docs/solution/` and the contracts on the provider's integration branch (`stale-version`); another standing solution naming the same `api` version is refused at the gate (`contract-conflict`) |
| `contracts[].compatibility` | `extension` (add only optional fields, operations or messages; nothing a consumer relies on changes) or `new-version` (anything else); `breaking` is true exactly for `new-version` |
| `contracts[].asked` | the owner's questions behind the one-way doors, by decision kind: `rollout` always, `breaking-change` when `breaking` (`unasked-owner-decision`) |
| `contracts[].rollout` | how the change reaches consumers and users, in the team's own words: what consumers build against before it is live, what is switched on when and for whom, which side goes first; its owner's answer (`asked.rollout`) |
| `decisions[]` | `id` (SLD-nn), `question`, `drivers`, `options` (two or more, with pros and cons), `chosen`, `consequences`; a choice the inputs do not settle carries `q` (kind `solution-design`) |
| `order` | every repo the design touches once, in the order that keeps every consumer working: what builds on another repo's code after it; whoever must accept a change before whoever starts sending it. Candidate 1 and the promoted solution order every repo the impact map has in (`unordered-repo`); a rival may touch fewer (the map is the superset) |
| `environment`, `spikes` | what no repo owns yet; each spike names the register entries it closes (`closes: [ASM-nn]`, `unlinked-spike`); the gate refuses a spike not closed while an entry it closes is still open (`open-spike`) |
| `folded` | (optional) the question ids (`Q2`) folded in: an answer from the question log that applies to the candidate (`applies-to`; `stale-candidate`), and on the promoted solution the decision packet's ids whose owner's changed answer or review edit it folded (`prayog-skills/references/decision-packet.md` § The author; `owner-unfolded`, `review-unfolded`) |
| `assumptions` | (optional; empty when the lane raised none and was handed none) the register: every assumption this paper rests on and every one handed to this lane, in the shape and with the closes `prayog-skills/references/assumptions.md` defines (`bad-register`, `assumption-unclosed`) |
| `estimate` | (optional) the whole item's size for this design, best effort, `prayog-skills/references/manifest-core.md` § Shared fields (`malformed-weeks`) |
| `handoff` | a candidate: `outcome` `pass`, or `needs-input` while a question is open (candidate 2's no-rival record: `no-rival`); the promoted solution: `promoted`, then `folded` with the forge baton; where it leads is the contract's, never written here |
