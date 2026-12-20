---
name: write-solution
description: >-
  Say how a signed PRD's contracts span the impacted repos: for each contract
  the PRD defines (by its CTR id), the interface it changes, provider and
  consumers, version, compatibility and rollout; the order across repos; and
  the decisions behind them, each with its options. Claims each contract
  version in the ledger. Writes docs/solution/{id}.md in the meta repo. One
  skill for a person and an agent.
disable-model-invocation: true
---

# Write solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn the PRD's contracts into **one cross-repo design**: which interface each
CTR changes, between which repos, at what version, how compatibly, how it rolls
out, and in what order. Stay at the level of repos and contracts — no tables,
classes or payload fields (they belong in the contracts and the repos' specs).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Upstream (contract `steps.write-solution.consumes`) | Mandatory | Read from |
|---|---|---|
| the PRD (`docs/prd/{id}.md`): its requirements and its `## contracts` rows | yes | the meta repo's integration branch |
| the impact map (`docs/impact/{id}.md`): the in repos and answered maybes | yes | the meta repo (its lane branch while unsigned) |
| the contract ledger (`docs/contracts/ledger.yaml`) | no | the meta repo |
| the decision packet (`docs/solution/{id}-decisions.md`), when the owner has resolved one: fold each changed answer (`prayog-skills/references/decision-packet.md` § The author) | when present | the meta repo |
| the service catalog (`providesApis`, `consumesApis`) | context | the meta repo |
| the code of the impacted repos, where a decision rests on it | context | `prayog-skills/references/code-access.md` |

Record each in `sources` and anything not as it should be in `callouts`
(`prayog-skills/references/sources.md`).
Declare every file read in `read` (`prayog-skills/references/code-access.md` §
Read scope; `borrowed-answer`).

## Sequence

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **Adopt the PRD's contracts.** Each CTR row in the PRD becomes one contract
   here, with the **same id** — the id is the trace from what the PRD meant to
   what the repos build. A contract the design needs that the PRD does not name
   (a shared type, a library change) is a question to the PRD (kind `scope`):
   record it with `q` until the PRD carries it. Never mint a CTR here.
3. **Name the interface.** For each contract, the `api` it changes is the
   provider's `providesApis` name in the catalog (a new interface starts at
   version 1; `unknown-api`); consumers are the impacted repos that use it. The
   version line belongs to the interface: take the next version after the
   latest of that `api` another item holds (the ledger and the provider's
   `contracts/`; `stale-version`).
4. **Compatible by default.** Prefer an **extension**: add optional fields,
   operations or messages; never remove or tighten what a consumer relies on.
   Anything else is a **new version** and `breaking` — say why it cannot be an
   extension, in a decision. A breaking change is a one-way door: its owner
   decides it (kind `breaking-change`, `ask: always`), and the contract names
   the question (`asked.breaking-change`).
5. **Rollout per contract.** How the change reaches its consumers and users,
   in the team's own words: what consumers build against before it is live,
   what is switched on when and for whom, and which side goes first (a reader
   that must accept before a writer sends). The rollout is its owner's
   decision (kind `rollout`, `ask: always`): recommend one, ask, and name the
   question (`asked.rollout`; `unasked-owner-decision`).
6. **Decisions.** For each choice the inputs do not settle (event or call, one
   contract or two, where identity comes from), write a decision: the question,
   its drivers (the requirements and facts that matter), two or more options
   with pros and cons, the choice and its consequences. A choice you cannot
   make from the inputs is a question (kind `solution-design`,
   `prayog-skills/references/question-message.md`), asked in the Ask step and recorded in
   `docs/solution/{id}-questions.md`.
7. **Order.** Every impacted repo once, in the order that keeps every consumer
   working: what builds on another repo's code comes after it, and whoever
   must accept a change comes before whoever starts sending it. Say what can
   start at once, against the signed contract.
8. **Environment and spikes.** What no repo owns yet (a queue, a secret), and
   anything to learn first, each spike with its kill criterion.
9. **Claim** each contract version in `docs/contracts/ledger.yaml`:
   `{item, contract, api, version, breaking}` under `claims:`. Another item
   holding the same `api` version is a conflict (`ledger-conflict`): take the
   next version, or raise it as a question.
10. **The rival.** Before handing over, another design must stand beside
   this one: launch `/write-solution {id} --rival` in another context, as
   `prayog-skills/references/judge-context.md` defines (§ Rival below). Hand
   over only once `docs/solution/{id}-rival.md` exists (`missing-rival`).
11. **Ask** (`prayog-skills/references/question-message.md` § Asking): one question per turn, Q1 first.
12. **On each answer**, record it: pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/solution/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding.
   If the person pauses, record each open question with `prayog ask record docs/solution/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
13. **Write** `docs/solution/{id}.md` to `references/solution-schema.md`, then run
   `prayog check write-solution {id}` (the id may be left out). Fix what it
   reports; never argue with it.

## Rival (`--rival`)

Write **another design** that meets the same PRD — fewer repos or contracts,
an event for a call, another split — from the PRD and the impact map only:
never read the solution (`borrowed-answer`). It follows
`references/solution-schema.md` at `docs/solution/{id}-rival.md`, adds
`author` (the fresh-context record) and `differs` (how it differs), and claims
nothing in the ledger and asks no owner question: only the chosen design does
(`same-as-solution`, `leaked-brief`). Check it with
`python3 prayog-skills/bin/prayog lint solution docs/solution/{id}-rival.md`.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a question is unanswered | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check (`prayog lint solution`, `prayog check`) | Refuses |
|---|---|
| sources | a missing PRD or impact map; a status git does not show; a non-signed source with no callout |
| trace | a CTR the PRD does not define, with no question (`untraced-contract`) |
| contracts | a malformed envelope; no `api`; compatibility or rollout missing, or `breaking` disagreeing with compatibility |
| interface | an `api` the catalog does not list for its provider (`unknown-api`); a version that is not the next after the latest (`stale-version`) |
| owner decisions | a rollout, or a breaking change, without its owner's answered question (`unasked-owner-decision`) |
| decisions | a decision without drivers, two options, a chosen option or consequences |
| repos | a provider or consumer not in the impact; an impacted repo not in the order |
| ledger | a contract version not claimed by this item |
| size | internal design in the solution (`oversized-solution`) |
| rival | handing over with no rival beside it (`missing-rival`); a rival that is the same design, was written in the author's context, or read the solution (`same-as-solution`, `leaked-brief`, `borrowed-answer`) |
| sections | a schema section missing |

## Stamp

Write these fields in the frontmatter of both files. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-solution |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
| role | the lane's role from the contract (`lanes.solution.personas`) |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/solution/` and this item's claims in `docs/contracts/ledger.yaml` (the rival: only `docs/solution/{id}-rival.md`).
2. Every contract traces to a PRD CTR, or carries the question that will make it one.
3. Every provider and consumer is in the impact map; every impacted repo is in the order.
4. A breaking change is a new version, with the decision that says why.
5. No internal design.
