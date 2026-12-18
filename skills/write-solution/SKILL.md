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

## Inputs

| Upstream (contract `steps.write-solution.consumes`) | Mandatory | Read from |
|---|---|---|
| the PRD (`docs/prd/{id}.md`): its requirements and its `## contracts` rows | yes | the meta repo's integration branch |
| the impact map (`docs/impact/{id}.md`): the in repos and answered maybes | yes | the meta repo (its lane branch while unsigned) |
| the contract ledger (`docs/contracts/ledger.yaml`) | no | the meta repo |
| the decision packet (`docs/solution/{id}-decisions.md`), when the owner has resolved one: fold each changed answer (`prayog-skills/references/decision-packet.md` § The author) | when present | the meta repo |
| the service catalog (`providesApis`, `consumesApis`) | context | the meta repo |

Record each in `sources` and anything not as it should be in `callouts`
(`prayog-skills/references/sources.md`).

## Sequence

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **Adopt the PRD's contracts.** Each CTR row in the PRD becomes one contract
   here, with the **same id** — the id is the trace from what the PRD meant to
   what the repos build. A contract the design needs that the PRD does not name
   (a shared type, a library change) is a question to the PRD (kind `scope`):
   record it with `q` until the PRD carries it. Never mint a CTR here.
3. **Name the interface.** For each contract, the `api` it changes is the
   provider's `providesApis` name in the catalog; consumers are the impacted
   repos that use it. The version line belongs to the interface: take the next
   version after the latest of that `api` (the ledger and the provider's
   `contracts/`).
4. **Compatible by default.** Prefer an **extension**: add optional fields,
   operations or messages; never remove or tighten what a consumer relies on.
   Anything else is a **new version** and `breaking` — say why it cannot be an
   extension, in a decision.
5. **Rollout per contract.** `stub` when consumers can build on the published
   stub; `flag` when the change ships dark and is switched on once every
   provider it needs is live; `release` when consumers must wait for the
   provider's release (a library).
6. **Decisions.** For each choice the inputs do not settle (event or call, one
   contract or two, where identity comes from), write a decision: the question,
   its drivers (the requirements and facts that matter), two or more options
   with pros and cons, the choice and its consequences. A choice you cannot
   make from the inputs is a question (kind `solution-design`,
   `prayog-skills/references/question-message.md`), asked in § Ask Q1 only and recorded in
   `docs/solution/{id}-questions.md`.
7. **Order.** Every impacted repo once; a provider before its consumers where
   the rollout is `release`; say what can start on a stub.
8. **Environment and spikes.** What no repo owns yet (a queue, a secret), and
   anything to learn first, each spike with its kill criterion.
9. **Claim** each contract version in `docs/contracts/ledger.yaml`:
   `{item, contract, api, version, breaking}` under `claims:`. Another item
   holding the same `api` version is a conflict (`ledger-conflict`): take the
   next version, or raise it as a question.
10. **Ask Q1 only** (`question-message.md` § Asking). In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{id} — {title} · round {r}, {i} of {k}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`).
11. **On each answer:** recap it in one sentence; pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/solution/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding; then ask the next question **with the full body again**,
   exactly like Q1 — body in your reply, **End your turn**. Q2 and every later question carry the same
   full body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
   If the person pauses, record each open question with `prayog ask record docs/solution/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
12. **Write** `docs/solution/{id}.md` to `references/solution-schema.md`, then run
   `prayog check write-solution {id}` (the id may be left out). Fix what it
   reports; never argue with it.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a question is unanswered | `needs-input` |
| otherwise | `pass` |

End with one line saying what this run produced, then what `prayog check
write-solution` printed, verbatim (`prayog-skills/references/next-step.md` §
End).

## Checks

| Check (`prayog lint solution`, `prayog check`) | Refuses |
|---|---|
| sources | a missing PRD or impact map; a status git does not show; a non-signed source with no callout |
| trace | a CTR the PRD does not define, with no question (`untraced-contract`) |
| contracts | a malformed envelope; no `api`; compatibility or rollout missing, or `breaking` disagreeing with compatibility |
| decisions | a decision without drivers, two options, a chosen option or consequences |
| repos | a provider or consumer not in the impact; an impacted repo not in the order |
| ledger | a contract version not claimed by this item |
| size | internal design in the solution (`oversized-solution`) |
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

1. Write only `docs/solution/` and this item's claims in `docs/contracts/ledger.yaml`.
2. Every contract traces to a PRD CTR, or carries the question that will make it one.
3. Every provider and consumer is in the impact map; every impacted repo is in the order.
4. A breaking change is a new version, with the decision that says why.
5. No internal design.
