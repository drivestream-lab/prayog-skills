---
name: write-solution
description: >-
  Solution lane, second step: one short answer to "which repos, which
  contracts between them, in what rough order" for an item, above every repo's
  own design. Names each contract envelope (provider, consumers, version,
  breaking), the flow across repos, environment needs and spikes; claims each
  contract version in the ledger. Writes docs/solution/{id}.md in the meta
  repo. Use after /map-impact, before /review-solution. One skill for a person
  and an agent.
disable-model-invocation: true
---

# Write solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Give the teams **one signed answer** before anyone specs: which repos change
(from the impact map), **which contracts** pass between them, and **in what
rough order**. Each repo then designs its own part (`/ground-prd`,
`/write-spec`), and contracts are written by their providers
(`/write-contract`).

Stay above the repos: no tables, classes or payload fields here — they belong
in the provider's contract and the repos' specs (`oversized-solution`).

## Start

Follow `prayog-skills/references/next-step.md` § Start, then
`claim.py write-solution`.

## Sequence

1. Read the signed PRD, the impact map (`docs/impact/{id}.md`, only its in
   repos and answered maybes) and the catalog.
2. **Contracts.** For every interface the requirements change between two
   impacted repos, write an envelope: `id` (CTR-n; reuse the id of an existing
   contract), `type` (`api | event | schema | library`), `provider`,
   `consumers`, `version` (the next version of an existing contract, else 1) and
   `breaking`. One provider per contract version (`two-providers`).
3. **Claim each contract version** in `docs/contracts/ledger.yaml`, in this
   pull request: `{contract, version, item, breaking}` under `claims:`. If
   another open item already claims that version, the solution gate refuses
   (`ledger-conflict`): take the next version, or agree an order with that
   item's owner.
4. **Flow and order.** A few lines on how the change travels across repos, and
   `order`: every impacted repo, providers before consumers.
5. **Environment and spikes.** What the change needs that no repo owns yet (a
   queue, a secret), and any spike with its kill criterion; a `blocking` spike
   holds the solution gate until it closes.
6. Write `docs/solution/{id}.md` and run `check.py write-solution {id}`. Fix what
   it refuses.

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "contracts": [
    {"id": "CTR-01", "api": "shop-items-api", "type": "api", "provider": "shop-api", "consumers": ["shop-web"], "version": 2, "breaking": false},
    {"id": "CTR-05", "api": "shop-item-events", "type": "event", "provider": "shop-notify", "consumers": ["shop-web"], "version": 1, "breaking": false}
  ],
  "order": ["shop-api", "shop-notify", "shop-web"],
  "environment": [],
  "spikes": [],
  "handoff": {"stage": "write-solution", "outcome": "pass", "next": "review-solution"}
}
```

## End of run

Follow `prayog-skills/references/next-step.md` § End: one line saying what this
run produced, then the NEXT box `check.py write-solution` printed, **verbatim**.

## Stamp

Write these fields in the frontmatter. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-solution |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
| role | tech-lead |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/solution/` and this item's claims in `docs/contracts/ledger.yaml`.
2. Every provider and consumer is in the impact map; every impacted repo is in the order.
3. Every contract version is claimed by this item.
4. No internal design.
5. Same skill for a person and an agent.

## How to run

**Person / Agent.** Open the meta repo, follow § Sequence; same paths, same stamp.
