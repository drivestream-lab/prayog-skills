# PoC graph v2 — frozen formats

Every track builds on these. State lives only in files, so a human and an agent
see the same thing. Paths are relative to the repo named.

## Artifact (markdown with YAML frontmatter)

```yaml
---
item: INIT-POC-001
kind: initiative
skill: write-solution
lane: solution
repo: poc-meta
act: author
actor: agent-1          # identity from contract identities
actor-type: agent       # human | agent
model: poc-agent        # n/a for a human
instance: CTR-01        # only for parallel instances
# step data below (per artifact)
---
free text body
```

Step data:

| Artifact | Fields |
|---|---|
| impact | `repos: [{repo, verdict: in|maybe|out, why, q?, evidence: [ {source, at, path, line, quote} ]}]` — a `maybe` names its question `q`; an `out` has no evidence, only `why` |
| ux | `screens: [{name, evidence: {source: figma, file, node, version, states: [..]}}]` |
| solution | `contracts: [{id, type, provider, consumers: [..], version, breaking}]`, `order: [repo, ..]` |
| contract | `contract: CTR-01`, `version`, `fields: [..]` |
| spec | `provides: [CTR@v]`, `needs: [CTR@v]`, `screens: [figma refs]?` |
| plan | `covers: [repo, ..]`, `order: [repo, ..]`, `waiting: [repo, ..]` |

## Receipt — `docs/receipts/{id}/{gate}[-{instance}].json` in the gate's repo

```json
{"gate": "contract", "item": "INIT-POC-001", "instance": "CTR-01",
 "needed": ["api-design", "web-design"],
 "signatures": [{"team": "api-design", "actor": "poc-architect", "actor_type": "human", "at": "2026-12-10T12:00:00Z"}],
 "digests": {"poc-api/contracts/CTR-01/v2/contract.md": "sha256:…", "poc-meta/docs/solution/INIT-POC-001.md": "sha256:…"},
 "versions": {"figma:FILEKEY": "118"},
 "at": "2026-12-10T12:00:00Z"}
```

Complete when every `needed` team has a signature. **Stale** when any digest
(own artifacts + upstream gates' artifacts, paths relative to the sandbox root)
or pinned Figma version no longer matches.

## Skip record — `poc-meta/docs/skips/{id}/{lane}.json`

```json
{"item": "INIT-POC-001", "lane": "ux", "block": "design", "condition": "lanes.ux.enabled",
 "value": false, "reason": "the UX lane is not enabled for this programme", "at": "…"}
```

## Questions — `poc-meta/docs/questions/{id}.yaml`

```yaml
- q: Q1
  step: map-impact
  owner_team: design-decider
  question: Is poc-analytics in? It subscribes to item.* events.
  options: {A: in, B: out}
  recommendation: B
  why: it only counts events; REQ-03 does not change what it counts
  answer: null          # A | B once answered
  answered_by: null     # identity (must be human, in owner_team)
```

## Claim — the lane branch ref

`git branch <lane-branch>` in the step's repo (no checkout) and
`git config branch.<lane-branch>.claimedby <actor>`. Branch names:
`initiative/INIT-POC-001-solution`, `initiative/INIT-POC-001-contract-CTR-01`,
`initiative/INIT-POC-001-spec`. Deleted when the lane's gate completes.

## Evidence

| Source | Fields | Verifier (no agent, no MCP) |
|---|---|---|
| workspace | `source: workspace, at: <repo>@<sha>, path, line, quote` | `git cat-file -p <sha>:<path>`; line `line` contains `quote`; `<sha>` is an ancestor of develop |
| figma | `source: figma, file, node, version, states` | Figma REST `GET /v1/files/{file}/nodes?ids={node}&version={version}`; node exists; a child frame per state. Without a token: `unverified` |

## `next --json`

```json
{"schema_version": 1, "item": "INIT-POC-001", "kind": "initiative", "done": false,
 "entries": [
   {"state": "runnable", "lane": "solution", "block": "design", "type": "step",
    "step": "map-impact", "instance": null, "repo": "poc-meta",
    "who": {"act": "author", "types": ["human", "agent"]},
    "command": "poc do map-impact INIT-POC-001", "branch": "initiative/INIT-POC-001-solution"},
   {"state": "skipped", "lane": "ux", "reason": "lanes.ux.enabled is false", "record": "poc-meta/docs/skips/INIT-POC-001/ux.json"},
   {"state": "waiting", "block": "contracts", "reason": "after the design fork"}
 ]}
```

States: `runnable`, `taken` (`by`), `blocked` (`questions`), `waiting` (`reason`),
`partial` (gate: `missing` teams), `stale` (`changed`), `skipped`, `done`.

## CLI (frozen names)

```
poc next   ID [--json]
poc do     SKILL ID [INSTANCE] [--as ACTOR] [--from DRAFT]
poc sign   GATE ID [INSTANCE] [--as ACTOR]
poc answer QID OPTION [--as ACTOR]
poc claim  SKILL ID [INSTANCE] [--as ACTOR]
poc release SKILL ID [INSTANCE]
poc enable-ux | disable-ux
poc-agent  ID [--once | --until-stuck | --live] [--llm]
```

Actor: `--as`, else `POC_ACTOR`, else `nikd10x`. Commands run from inside a
sandbox repo folder; a step for another repo is refused, naming it.
