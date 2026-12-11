---
name: write-contract
description: >-
  In a provider repo, write one contract version the signed solution names, so
  consumers can build against it without asking: every operation or message, a
  typed field with an example for everything they use, the errors, runnable
  examples, and a stub every example has been run against. Compatibility is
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
examples, and a stub. Write what consumers need — not how this repo builds it.

## Inputs

| Upstream (contract `steps.write-contract.consumes`) | Mandatory | Read from |
|---|---|---|
| the solution (`docs/solution/{id}.md`): this CTR's envelope | yes — without it there is no contract to trace | the meta clone beside this repo |
| the PRD's row for this CTR | no | the meta clone |
| the previous version of the same `api` | context | `contracts/*/v{version-1}/` in this repo, whichever item wrote it |
| how each consumer uses the interface today | context | the consumer repos beside this one (their call sites and handlers) |

Record each in `sources` and what was not as it should be in `callouts`
(`prayog-skills/references/sources.md`): a consumer whose code could not be
read, or no previous version to compare with.

## Method

1. **Contract what consumers use.** From the solution and each consumer's
   code, list the operations or messages they call or receive and the fields
   they read. Behaviour no consumer uses is free to change — leave it out of
   the promise.
2. **Type every field, with an example.** `type`, `required`, an `example`,
   and a `constraint` where a value is limited (format, pattern, range). A set
   of values names them, and says whether it is **extensible** — consumers
   must accept a value they do not know. A closed set grows only with a new
   version.
3. **Compatible by default** (rules of the Zalando API guidelines): add only
   optional fields, operations or messages; never remove, rename, change the type of, or
   make required what exists; events keep the channel and consumers ignore
   fields they do not know. Anything else is a new version — and the solution
   must already say so.
4. **Errors a consumer can act on.** Each error: when it happens, its code and
   body, and what the consumer does (show it, retry, refresh).
5. **Examples that run.** One per operation or message and per error; each is a
   request → response (or a message) a consumer can replay.
6. **The stub is executable.** Publish it in this repo — generated from the
   spec when there is one (OpenAPI, AsyncAPI, JSON Schema), else a small server
   or fixture serving the examples. **Run every example against it** and record
   the result (`stub_run`). Consumers never write their own fake of this repo.
7. **Compatibility is computed.** The check compares with the previous version
   of the same `api` (oasdiff when installed, else the fields) and refuses a
   `breaking` that disagrees. If it disagrees with the solution, that is a
   question, not an edit.
8. **Questions.** A choice the solution does not settle (an error shape, where
   identity comes from, a field's meaning) is a question (kind
   `contract-scope`, `prayog-skills/references/question-message.md`), one per
   turn, recorded in `docs/contracts/{id}/{contract}-questions.md`.
9. Write `contracts/{id}-{contract}/v{version}/contract.md` to
   `references/contract-schema.md`, then run `check.py write-contract {id}
   --contract <CTR-nn> --version <n>` (the ids may be left out on the
   contract's branch). Fix what it reports; never argue with it.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a question is unanswered | `findings` |
| otherwise | `pass` |

End with one line saying what this run produced, then what `check.py
write-contract` printed, verbatim (`prayog-skills/references/next-step.md` §
End).

## Checks

| Check (`contract_lint.py`, `check.py`) | Refuses |
|---|---|
| sources | a missing solution; a status git does not show; a non-signed source with no callout |
| place | a contract not at `contracts/{id}-{contract}/v{version}/` |
| fields | a field without a type and an example (`untyped-field`) |
| stub | no stub in the repo; an example not run against it, or one that failed (`unrun-stub`) |
| compatibility | `breaking` disagreeing with what the previous version shows (`mislabelled-breaking`) |
| sections | a schema section missing |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-contract |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of this (the provider) repo |
| role | the lane's role from the contract (`lanes.contract.personas`) |
| lane | contract (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `stamp.py` (the session's identity, never typed) |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only |
| model | from `stamp.py --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `contracts/{id}-{contract}/v{version}/` and this contract's questions log.
2. Every field a consumer uses is typed, with an example; every example runs against the stub.
3. Compatibility is computed, never chosen; a difference from the solution is a question.
4. Nothing internal to this repo (tables, classes) is part of the promise.
