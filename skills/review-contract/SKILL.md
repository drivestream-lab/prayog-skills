---
name: review-contract
description: >-
  Judge one contract version in a fresh context, given only the files: check it
  against each consumer's real use (its call sites, handlers or spec), have
  check fields, errors, examples and spec agree and the examples are complete, that compatibility follows the rules, and that nothing internal is
  promised; derive the outcome. Writes docs/contracts/{id}/{contract}-review.md
  in the provider repo. One skill for a person and an agent.
disable-model-invocation: true
---

# Review contract

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Find out whether consumers can build against this contract version without
asking the provider anything — by **reading the consumers' code** against
it, not by reading the contract alone.

Run **in another context than the author's**, as
`prayog-skills/references/judge-context.md` defines (its invocation
`/review-contract {id} --contract <CTR-nn>`), and record `judge` in the manifest (`leaked-brief`).

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or handed to a
named later lane, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.review-contract.consumes`) | Mandatory | Read from |
|---|---|---|
| `contract` (`contracts/{id}-{contract}/v{version}/`): the contract version | yes | this lane's branch |
| `solution` (`docs/solution/{id}.md`): this CTR's envelope | yes | the solution-design repo's integration branch |
| each consumer's code or spec (`prayog-skills/references/code-access.md`) | context | the consumer repos |
| the programme's interface style rules, when it has them | context | the meta repo |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

Declare every file read in `read` (`prayog-skills/references/code-access.md` §
Read scope; `borrowed-answer`).

## Rows

| Row | Pass when |
|---|---|
| I1 consumers | each consumer's **real use** — the call site, the handler, the field it reads — is served by an operation or message here with the fields it reads, and its error handling covers the errors here |
| I2 agreement | fields, errors, examples and spec say the same thing |
| I3 complete examples | one example per operation or message and per error, each a request → response (or a message) a consumer can replay, each in the spec with the same status and body |
| I4 compatibility | against the previous version of the same interface, only optional things were added — or it is a new version the solution names; a value added to a set that is not extensible breaks |
| I5 boundary | nothing internal to the provider (tables, classes, internal names) is part of the promise; the programme's API style ruleset passes, when it has one |

Quote the files for each verdict. For every consumer write `{repo, verdict:
fits | misfits | unread, evidence, note}`; `unread` is the consumer team's fit
question (kind `contract-fit`, `asked-to` the consumer repo) in this
contract's log, open until its team answers (`unasked-consumer`).

## Outcome (derived, never chosen)

| Facts | `recommend.action` |
|---|---|
| a row FAILs, or the owner changed an answer in the decision packet that the contract has not folded | `findings` |
| at the loop's cap, the owner chose upstream: the cause is in the signed solution's envelope | `solution` |
| at the loop's cap, the owner chose stop | `failed` |
| otherwise | `pass` |

**Decision packet.** At `pass`, every owner decision of this contract answered
for the owner (`acting`, `policy`) waits in
`docs/contracts/{id}/{contract}-decisions.md` for its owner (`decision_kinds`,
in the provider's team; `prayog-skills/references/decision-packet.md` § The
judge); the gate signs only once it is resolved.

A row its owner knowingly accepts is `ACCEPTED`, not a pass: its owner answers one
question in the lane's question log, then copy the row into the signed paper's
`callouts` (`prayog-skills/references/escalation.md` § Accepting one failing row).
An accepted row does not count as failing.

The loop is `prayog-skills/references/escalation.md` (contract
`steps.review-contract.loop`: its round and question caps, its escalation
kind; the questions counted are this contract's questions log's). Its
questions (an accepted row, the escalation) are asked as
`prayog-skills/references/question-message.md` § Asking and § Targets define and recorded
with `python3 prayog-skills/bin/prayog ask record docs/contracts/{id}/{contract}-questions.md`;
each names its kind — a contract-lane decision kind, whose owner
(`decision_kinds`) answers it — and its raiser, one of the lane's personas
(`lanes.contract.personas`; `unowned-question`).

Write `docs/contracts/{id}/{contract}-review.md` to
`references/contract-review-schema.md`, run `prayog check review-contract {id}
--contract <CTR-nn> --version <n>` (the ids may be left out on the contract's
branch), and end the run as `prayog-skills/references/next-step.md` § End defines. On `pass`
the manifest's `handoff.forge` carries the pull request's title, body and
paths; the review is its first comment.

## Checks

| Check (`prayog lint contract-review`, `prayog check`) | Refuses |
|---|---|
| sources | a missing contract or solution; a status git does not show; a non-signed source with no callout |
| context | no `judge` record, or a sub-agent brief carrying more than the fixed one (`leaked-brief`) |
| rows | a row I1–I5 without a verdict and a quote |
| consumers | a consumer without a verdict, or a fit / misfit without evidence (`unchecked-consumer`); an unread one without its fit question (`unasked-consumer`) |
| evidence | a consumer's citation, a row's quote or code citation that does not read back (`unverified-evidence`, `unquoted-verdict`) |
| outcome | `recommend.action` other than what the rows require |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-contract |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of this (the provider) repo |
| role | the lane's role from the contract (`lanes.contract.personas`) |
| lane | contract (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/contracts/{id}/{contract}-review.md`.
2. Every consumer is checked against its real use.
3. The outcome follows the table; never choose it.
4. Fresh context only.
