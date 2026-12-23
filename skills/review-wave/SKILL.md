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
whose examples were never run against the real code. Check the records
— the closeout, the task records, the test cases, the change reviews.

Run **in another context than the author's**, as
`prayog-skills/references/judge-context.md` defines (its invocation
`/review-wave {id} --wave <n>`), and record `judge` in the manifest (`leaked-brief`).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.review-wave.consumes`) | Mandatory | Read from |
|---|---|---|
| `closeout` (`docs/spec/{id}/closeout/W{wave}.md`) | yes | this lane's branch |
| `test-cases` (`docs/spec/{id}/test-cases.md`) | yes | this repo's integration branch |
| `work-manifest` (`docs/spec/{id}/manifest.yaml`) | no | this repo's integration branch |
| the wave's task records and change reviews, the contracts this repo provides | context | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

## Rows

| Row | Pass when |
|---|---|
| W1 traced | every requirement the closeout claims is implemented by the wave's merged tasks |
| W2 evidenced | every claim has a test that proves it — **including its numbers**: a requirement with a time, a limit or a count is proven by a test that measures it, not by one that only calls the code |
| W3 cases ran | the wave's acceptance cases ran and pass, as the task records show |
| W4 contracts hold | each contract this wave provides holds against the real implementation: its examples run against the code, not only against a stand-in |
| W5 nothing open | every blocking change-review finding is resolved and every stop answered |

For each requirement the closeout claims, write `{req, verdict: evidenced |
unevidenced, evidence}`; quote the files for each row.

## Outcome (derived, never chosen)

| Facts | `recommend.action` |
|---|---|
| a row FAILs, or a claim is unevidenced | `findings` |
| otherwise | `pass` |
| at the loop's cap, the owner chose upstream: the cause is in a signed paper (the spec or the plan), which this lane does not reopen — stop with the reason (`prayog-skills/references/stop.md`) | `failed` |
| at the loop's cap, the owner chose stop | `failed` |

A row its owner knowingly accepts is `ACCEPTED`, not a pass: its owner answers one
question in the wave's question log, then copy the row into the signed paper's
`callouts` (`prayog-skills/references/escalation.md` § Accepting one failing row).
An accepted row does not count as failing.

The loop is `prayog-skills/references/escalation.md` (contract
`steps.review-wave.loop`: its round cap, its escalation kind). Its questions
are asked as `prayog-skills/references/question-message.md` § Asking and § Targets define
and recorded in the wave's question log,
`docs/spec/{id}/closeout/questions/W{wave}.md`
(`python3 prayog-skills/bin/prayog ask record <log>`).

Write `docs/spec/{id}/closeout/reviews/W{wave}.md` to
`references/wave-review-schema.md`, run `prayog check review-wave {id} --wave <n>`
(the ids may be left out on the closeout's branch), and end the run as `prayog-skills/references/next-step.md` § End defines. Post the review on the
closeout pull request as a comment.

## Checks

| Check (`prayog lint wave-review`, `prayog check`) | Refuses |
|---|---|
| sources | a missing closeout or test cases; a status git does not show; a non-signed source with no callout |
| context | no `judge` record, or a sub-agent brief carrying more than the fixed one (`leaked-brief`) |
| rows | a row W1–W5 without a verdict and a quote |
| claims | a claimed requirement not judged, or "evidenced" with no evidence (`unjudged-claim`) |
| loop | a round without the earlier rounds' history, a finding of last round not carried, the cap passed without the owner's escalation (`lost-history`, `dropped-finding`, `unescalated-exhaustion`) |
| outcome | `recommend.action` other than what the rows and claims (and the owner's choice at the cap) require |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-wave |
| skill-version | 3.0.0-rc.9.2 |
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

1. Write only `docs/spec/{id}/closeout/reviews/W{wave}.md` and the wave's question log.
2. Every claimed requirement is judged against the test that proves it.
3. The outcome follows the table; never choose it.
4. Fresh context only.
