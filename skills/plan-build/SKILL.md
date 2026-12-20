---
name: plan-build
description: >-
  Reconcile every impacted repo's own waves into one cross-repo build order:
  what starts at once against signed contracts, what waits for a library to
  be built, what may switch something on only once what it depends on is live, the critical
  path, and which repos are still specifying. Incremental: it plans what is
  specified and is re-written as more specs land. Writes docs/plan/{id}.md in
  the meta repo. One skill for a person and an agent.
disable-model-invocation: true
---

# Plan build

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Each repo planned its own waves in its spec. Only across all of them can
anyone see that one repo needs a library another builds later, or switches
something on before what it depends on is live. **Reconcile** the waves into one
order — never re-plan a repo's tasks.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Upstream (contract `steps.plan-build.consumes`) | Mandatory | Read from |
|---|---|---|
| the solution (`docs/solution/{id}.md`): each contract's type and rollout | yes | the meta repo |
| each covered repo's work manifest (`docs/spec/{id}/manifest.yaml`): its waves, `provides`, `needs` | yes — at least one signed | the repos beside the meta repo |
| the impact map: which repos are impacted | context | the meta repo |

Record each in `sources` (one row per repo's work manifest) and what was not as
it should be in `callouts` (`prayog-skills/references/sources.md`). A repo whose
spec is not signed yet is **waiting**, not a callout.

## Sequence

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **Covered and waiting.** Every impacted repo is covered (its spec is signed)
   or waiting.
3. **Published contracts.** Every contract whose provider is covered is
   published: its contract gate is signed. Record it in the meta repo's
   `docs/contracts/ledger.yaml`, on this item's claim, as `published: {repo,
   commit}` — the provider repo and the commit its gate's receipt signed
   (`prayog receipt contract {id} --repo <provider>`); the signer never
   commits it. An unsigned contract gate keeps its provider waiting
   (`unpublished-contract`).
4. **Read every covered wave**: what it builds (`provides`), what it needs
   (`needs`), and whether it switches anything on for users, however the team
   does that.
5. **Order by what truly waits.**
   - A **library** need is built on the provider's code: the providing wave
     comes first.
   - An **api or event** need is built against the signed contract: it orders
     nothing for building. How the wave's tests stand in for a provider not
     yet live is the repo's own verification strategy.
   - A wave that **switches something on** for users (`enables`) comes after
     every wave it depends on is **live**: the providers it needs, and any wave
     the solution's rollout says must go first — a reader that must accept
     before a writer sends (`after`).
6. **The critical path.** Name the chain of waves the item's finish waits on.
   Move what can start earlier earlier; never make a repo wait on a dependency
   it does not have.
7. **Questions.** Waves that wait on each other (a cycle), a need no wave
   provides, or an order that only a repo's re-waving can fix are questions
   (kind `plan-order`, `prayog-skills/references/question-message.md`), asked in the Ask step and
   recorded in `docs/plan/{id}-questions.md`.
8. **Ask** (`prayog-skills/references/question-message.md` § Asking): one question per turn, Q1 first.
9. **On each answer**, record it: pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/plan/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding.
   If the person pauses, record each open question with `prayog ask record docs/plan/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
10. **Write** `docs/plan/{id}.md` to `references/plan-schema.md`, then run
   `prayog check plan-build {id}` (the id may be left out). Fix what it reports;
   never argue with it.

When another spec is signed later, the plan is written again to cover it.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a question is unanswered | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check (`prayog lint plan`, `prayog check`) | Refuses |
|---|---|
| sources | a missing solution or no signed work manifest; a status git does not show; a non-signed source with no callout |
| coverage | a covered repo with no spec; a wave not in the order |
| needs | a need no covered or waiting wave provides |
| library order | a wave before the wave that builds a library it needs; a cycle |
| switch-on | a wave that switches something on before a wave it depends on is live: a provider it needs, or a wave its `after` names (`early-enable`) |
| sections | a schema section missing |
| published (gate) | a covered provider's contract with no `published` record on this item's ledger claim (`unpublished-contract`) |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | plan-build |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
| role | the lane's role from the contract (`lanes.plan.personas`) |
| lane | plan (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/plan/` and the `published` records of this item's claims in `docs/contracts/ledger.yaml`. Never change a repo's waves here.
2. Every wave of a covered repo is in the order; every impacted repo is covered or waiting.
3. Nothing is switched on for users before every wave it depends on is live.
4. A cycle or an unmet need is asked, never settled here.
