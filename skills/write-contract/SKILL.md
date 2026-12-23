---
name: write-contract
description: >-
  In a provider repo, write one contract version the signed solution names, so
  consumers can build against it without asking: every operation or message, a
  typed field with an example for everything they use, the errors, runnable
  examples, and the machine-readable spec that carries them. Compatibility is
  computed from the previous version of the same interface, never chosen.
  Writes contracts/{id}-{contract}/v{version}/. One skill for a person and an
  agent.
disable-model-invocation: true
---

# Write contract

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn one contract of the signed solution (its CTR id, interface, consumers,
version, compatibility) into **the promise consumers build against**: what
they call or receive, every field typed with an example, the errors, runnable
examples, and the spec that carries them. Write what consumers need — not how this repo builds it, nor
how anyone verifies against it.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.write-contract.consumes`) | Mandatory | Read from |
|---|---|---|
| `solution` (`docs/solution/{id}.md`): this CTR's envelope; without it there is no contract to trace | yes | the solution-design repo's integration branch |
| `prd` (`docs/prd/{id}.md`): its row for this CTR | no | the meta repo's integration branch |
| the previous version of the same `api` | context | `contracts/*/v{version-1}/` in this repo, whichever item wrote it |
| how each consumer uses the interface today | context | the consumer repos' call sites and handlers (`prayog-skills/references/code-access.md`) |
| the decision packet (`docs/contracts/{id}/{contract}-decisions.md`), when the owner has resolved one: fold each changed answer (`prayog-skills/references/decision-packet.md` § The author) | when present | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

Declare every file read in
`read` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`).

## Sequence

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **Contract what consumers use.** From the solution and each consumer's
   code, list the operations or messages they call or receive and the fields
   they read. Behaviour no consumer uses is free to change — leave it out of
   the promise.
3. **Type every field, with an example.** `type`, `required`, an `example`,
   and a `constraint` where a value is limited (format, pattern, range). A set
   of values names them, and says whether it is **extensible** — consumers
   must accept a value they do not know. A closed set grows only with a new
   version.
4. **Compatible by default:** add only optional fields, operations or
   messages (or required ones consumers only read); never remove, rename,
   change the type of, or make required what exists; a message keeps its
   address and consumers ignore fields they do not know. Anything else is a new version — and the solution
   must already say so.
5. **Errors a consumer can act on.** Each error: when it happens, its code and
   body, and what the consumer does about it.
6. **Examples that run.** One per operation or message and per error; each is a
   request → response (or a message) a consumer can replay.
7. **The spec carries the promise.** An api or event contract carries its
   machine-readable spec (`spec`), in the format the team uses, with every
   example of step 6 in it unchanged: it is the promise consumers build
   against (`missing-spec`). How a consumer verifies against it —
   a mock served from the spec, the provider's build, any tool — is that
   team's verification strategy; the contract names none.
8. **Compatibility is computed.** The check compares with the previous version
   of the same `api`'s fields — the same answer on every machine — and refuses
   a `breaking` that disagrees. Mark an api field `in: response` when
   consumers only read it: a required field added there does not break them.
   The team's own compatibility tool is evidence beside it, in
   `## compatibility`. If it disagrees with the solution, that is a
   question, not an edit.
9. **Questions.** A choice the solution does not settle (an error shape, where
   identity comes from, a field's meaning) is a question (kind
   `contract-scope`, `prayog-skills/references/question-message.md`), asked in the Ask step and
   recorded in `docs/contracts/{id}/{contract}-questions.md`. The lane has more
   than one persona, so each names its kind — a contract-lane decision kind, whose owner
   (`decision_kinds`) answers it — and its raiser, one of the lane's personas
   (`lanes.contract.personas`; `unowned-question`).
10. **Each consumer team signs off.** For every consumer, its team's owner
   answers one fit question (kind `contract-fit`, meta `asked-to: <consumer
   repo>`; options **fits** and **misfits**, with what is missing): does this
   version serve the team's real use? You bring the answer back from that
   team, in person (`answered-by: owner`); a consumer whose code you could not
   read is exactly this open question. The contract gate refuses until every
   consumer has answered fits (`unsigned-consumer`).
11. **Ask** (`prayog-skills/references/question-message.md` § Asking, § Targets): one question per turn, Q1 first.
12. **On each answer**, record it: pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/contracts/{id}/{contract}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding.
   If the person pauses, record each open question with `prayog ask record docs/contracts/{id}/{contract}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
13. **Write** `contracts/{id}-{contract}/v{version}/contract.md` to
   `references/contract-schema.md`, then run `prayog check write-contract {id}
   --contract <CTR-nn> --version <n>` (the ids may be left out on the
   contract's branch). Fix what it reports; never argue with it.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a question is unanswered | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check (`prayog lint contract`, `prayog check`) | Refuses |
|---|---|
| sources | a missing solution; a status git does not show; a non-signed source with no callout |
| place | a contract not at `contracts/{id}-{contract}/v{version}/` |
| fields | a field without a type and an example (`untyped-field`) |
| spec | an api or event contract with no spec, or a spec not in the repo (`missing-spec`) |
| compatibility | `breaking` disagreeing with what the previous version shows (`mislabelled-breaking`) |
| sections | a schema section missing |
| consumers (gate) | a consumer team without its fit question answered fits, in person (`unsigned-consumer`) |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-contract |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of this (the provider) repo |
| role | the lane's role from the contract (`lanes.contract.personas`) |
| lane | contract (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `contracts/{id}-{contract}/v{version}/` and this contract's questions log.
2. Every field a consumer uses is typed, with an example; every example is in the spec, unchanged.
3. Compatibility is computed, never chosen; a difference from the solution is a question.
4. Nothing internal to this repo (tables, classes) is part of the promise.
