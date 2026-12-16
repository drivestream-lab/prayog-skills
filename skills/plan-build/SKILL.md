---
name: plan-build
description: >-
  Reconcile every impacted repo's own waves into one cross-repo build order:
  what starts at once on published stubs, what waits for a library release,
  what may switch a feature on only once its providers are live, the critical
  path, and which repos are still specifying. Incremental: it plans what is
  specified and is re-written as more specs land. Writes docs/plan/{id}.md in
  the meta repo. One skill for a person and an agent.
disable-model-invocation: true
---

# Plan build

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Each repo planned its own waves in its spec. Only across all of them can
anyone see that one repo needs a library another releases later, or switches
on a feature before its provider is live. **Reconcile** the waves into one
order — never re-plan a repo's tasks.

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
3. **Read every covered wave**: what it builds (`provides`), what it needs
   (`needs`), and whether it switches anything on for users (a flag, a toggle).
4. **Order by what truly waits.**
   - A **library** need waits for the providing wave's release: the provider
     comes first.
   - An **api or event** need is built against the published stub: it orders
     nothing for building.
   - A wave that **switches something on** for users needs every provider it
     depends on to be **live**: it comes after them (`enables`). Building on a
     stub is fine; switching on before the provider is live is not.
5. **The critical path.** Name the chain of waves the item's finish waits on.
   Move what can start earlier earlier; never make a repo wait on a dependency
   it does not have.
6. **Questions.** Waves that wait on each other (a cycle), a need no wave
   provides, or an order that only a repo's re-waving can fix are questions
   (kind `plan-order`, `prayog-skills/references/question-message.md`), asked in § Ask Q1 only and
   recorded in `docs/plan/{id}-questions.md`.
7. **Ask Q1 only** (`question-message.md` § Asking). In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{id} — {title} · round {r}, {i} of {k}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`).
8. **On each answer:** recap it in one sentence; pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/plan/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding; then ask the next question **with the full body again**,
   exactly like Q1 — body in your reply, **End your turn**. Q2 and every later question carry the same
   full body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
   If the person pauses, record each open question with `prayog ask record docs/plan/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
9. **Write** `docs/plan/{id}.md` to `references/plan-schema.md`, then run
   `prayog check plan-build {id}` (the id may be left out). Fix what it reports;
   never argue with it.

When another spec is signed later, the plan is written again to cover it.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a question is unanswered | `needs-input` |
| otherwise | `pass` |

End with one line saying what this run produced, then what `prayog check
plan-build` printed, verbatim (`prayog-skills/references/next-step.md` § End).

## Checks

| Check (`prayog lint plan`, `prayog check`) | Refuses |
|---|---|
| sources | a missing solution or no signed work manifest; a status git does not show; a non-signed source with no callout |
| coverage | a covered repo with no spec; a wave not in the order |
| needs | a need no covered or waiting wave provides |
| library order | a wave before the release of a library it needs; a cycle |
| switch-on | a wave that switches something on before a provider it needs is live (`early-enable`) |
| sections | a schema section missing |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | plan-build |
| skill-version | 3.0.0-rc.9.1 |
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

1. Write only `docs/plan/`. Never change a repo's waves here.
2. Every wave of a covered repo is in the order; every impacted repo is covered or waiting.
3. Nothing is switched on for users before every provider it needs is live.
4. A cycle or an unmet need is asked, never settled here.
