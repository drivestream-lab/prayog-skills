---
name: review-wave
description: >-
  Judge a wave's closeout in a fresh context, given only the files: is every
  requirement it claims met implemented by merged tasks and proven by a test —
  including its numbers — did the wave's acceptance cases run and pass, do the
  contracts it provides hold against the real implementation, and is nothing
  left open; derive the outcome. Writes
  docs/spec/{id}/closeout/reviews/W{wave}.md. One skill for a person and an agent.
disable-model-invocation: true
---

# Review wave

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

A closeout says what a wave delivered. Find every claim that is true on paper
but not proven: a requirement "met" whose only test does not check what it
promises (a time limit never measured, a limit never exercised), a contract
that holds against the stub but not against the real code. Check the records
— the closeout, the task records, the test cases, the change reviews.

Run **in a new chat or a sub-agent given only the files**: the author's
reasoning must not reach the judge.

## Inputs

| Upstream (contract `steps.review-wave.consumes`) | Mandatory |
|---|---|
| the closeout (`docs/spec/{id}/closeout/W{wave}.md`) | yes |
| the test cases (`docs/spec/{id}/test-cases.md`) | yes |
| the work manifest (`docs/spec/{id}/manifest.yaml`) | no |
| the wave's task records and change reviews, the contracts this repo provides | context |

Record each in `sources` and what was not as it should be in `callouts`
(`prayog-skills/references/sources.md`).

## Rows

| Row | Pass when |
|---|---|
| W1 traced | every requirement the closeout claims is implemented by the wave's merged tasks |
| W2 evidenced | every claim has a test that proves it — **including its numbers**: a requirement with a time, a limit or a count is proven by a test that measures it, not by one that only calls the code |
| W3 cases ran | the wave's acceptance cases ran and pass, as the task records show |
| W4 contracts hold | each contract this wave provides holds against the real implementation: its examples run against the code, not only the stub |
| W5 nothing open | every blocking change-review finding is resolved and every stop answered |

For each requirement the closeout claims, write `{req, verdict: evidenced |
unevidenced, evidence}`; quote the files for each row.

## Outcome (derived, never chosen)

| Facts | `recommend.action` |
|---|---|
| a row FAILs, or a claim is unevidenced | `findings` |
| otherwise | `pass` |

A row its owner knowingly accepts is `ACCEPTED`, not a pass: its owner answers one
question in the lane's question log, then copy the row into the signed paper's
`callouts` (`prayog-skills/references/escalation.md` § Accepting one failing row).
An accepted row does not count as failing.

At the loop's cap (contract `steps.review-wave.loop`) the way out is a
question (kind `wave-escalation`, `prayog-skills/references/escalation.md`).

Write `docs/spec/{id}/closeout/reviews/W{wave}.md` to
`references/wave-review-schema.md`, run `prayog check review-wave {id} --wave <n>`
(the ids may be left out on the closeout's branch), and end with one line
saying what this run produced, then what it printed, verbatim
(`prayog-skills/references/next-step.md` § End). Post the review on the
closeout pull request as a comment.

## Checks

| Check (`prayog lint wave-review`, `prayog check`) | Refuses |
|---|---|
| sources | a missing closeout or test cases; a status git does not show; a non-signed source with no callout |
| rows | a row W1–W5 without a verdict and a quote |
| claims | a claimed requirement not judged, or "evidenced" with no evidence (`unjudged-claim`) |
| outcome | `recommend.action` other than what the rows and claims require |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-wave |
| skill-version | 3.0.0-rc.9.1 |
| kind | the item's kind |
| repo | `owner/name` of this repo |
| role | the lane's role from the contract (`lanes.integrate.personas`) |
| lane | integrate (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/spec/{id}/closeout/reviews/W{wave}.md`.
2. Every claimed requirement is judged against the test that proves it.
3. The outcome follows the table; never choose it.
4. Fresh context only.
