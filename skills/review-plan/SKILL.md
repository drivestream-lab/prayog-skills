---
name: review-plan
description: >-
  Judge a cross-repo build plan in a fresh context, given only the files: score
  six rows (coverage, library order, switch-on after what it depends on is live, the
  critical path, each wave testable on its own, honest waiting), name the
  critical path, and derive the outcome. Writes docs/plan/{id}-review.md in the
  solution-design repo. One skill for a person and an agent.
disable-model-invocation: true
---

# Review plan

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Find what is wrong with the build order before anyone builds on it: a wave that
switches something on before what it depends on is live, a library needed before
it is built, a repo waiting on a dependency it does not have, a wave nobody can
test on its own. The checks catch the mechanical ones; judge the rest.

Run **in another context than the author's**, as
`prayog-skills/references/judge-context.md` defines (its invocation
`/review-plan {id}`), and record `judge` in the manifest (`leaked-brief`).

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or handed to a
named later lane, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.review-plan.consumes`) | Mandatory | Read from |
|---|---|---|
| `plan` (`docs/plan/{id}.md`) | yes | this lane's branch |
| `solution` (`docs/solution/{id}.md`): contract types and rollouts | yes | the solution-design repo's integration branch |
| `work-manifest` (`docs/spec/{id}/manifest.yaml`) of each covered repo | yes | each covered repo's integration branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

## Rows

| Row | Pass when |
|---|---|
| P1 coverage | every wave of every covered repo is planned; every impacted repo is covered or waiting |
| P2 library order | a library is built before any wave that needs it |
| P3 switch-on | nothing is switched on for users before every wave it depends on is live, in whichever direction (a provider it needs; a reader that must accept before it sends) — read each wave's work, not only its `enables` field: a wave that turns something on without saying so FAILs |
| P4 critical path | the critical path has no avoidable wait, and no repo is a bottleneck it need not be (a wave that could start against a signed contract is not made to wait) |
| P5 testable | each wave can be tested on its own: the plan or the repo's spec says how its needs are met while it is tested |
| P6 waiting | each waiting repo is truly still specifying, and what its spec may change in this order is said |

Quote the files for each verdict and name the critical path.

## Outcome (derived, never chosen)

| Facts | `recommend.action` |
|---|---|
| a row FAILs | `findings` |
| otherwise | `pass` |
| at the loop's cap, the owner chose upstream: the cause is in a signed paper (the solution or a spec), which this lane does not reopen — stop with the reason (`prayog-skills/references/stop.md`) | `failed` |
| at the loop's cap, the owner chose stop | `failed` |

A row its owner knowingly accepts is `ACCEPTED`, not a pass: its owner answers one
question in the lane's question log, then copy the row into the signed paper's
`callouts` (`prayog-skills/references/escalation.md` § Accepting one failing row).
An accepted row does not count as failing.

The loop is `prayog-skills/references/escalation.md` (contract
`steps.review-plan.loop`: its round cap, its escalation kind). Its questions
(an accepted row, the escalation) are asked as
`prayog-skills/references/question-message.md` § Asking and § Targets define and recorded
with `python3 prayog-skills/bin/prayog ask record docs/plan/{id}-questions.md`.

Write `docs/plan/{id}-review.md` to `references/plan-review-schema.md`, run
`prayog check review-plan {id}` (the id may be left out), and end the run as `prayog-skills/references/next-step.md` § End defines. On `pass` the manifest's
`handoff.forge` carries the pull request's title, body and paths; the review
is its first comment.

## Checks

| Check (`prayog lint plan-review`, `prayog check`) | Refuses |
|---|---|
| sources | a missing plan, solution or work manifest; a status git does not show; a non-signed source with no callout |
| context | no `judge` record, or a sub-agent brief carrying more than the fixed one (`leaked-brief`) |
| rows | a row P1–P6 without a verdict and a quote |
| critical path | the critical path not named |
| loop | a round without the earlier rounds' history, a finding of last round not carried, the cap passed without the owner's escalation (`lost-history`, `dropped-finding`, `unescalated-exhaustion`) |
| outcome | `recommend.action` other than what the rows (and the owner's choice at the cap) require |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-plan |
| skill-version | 3.0.0-rc.9.3 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | the lane's role from the contract (`lanes.plan.personas`) |
| lane | plan (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/plan/{id}-review.md`.
2. Every row has a verdict and a quote; the critical path is named.
3. The outcome follows the table; never choose it.
4. Fresh context only.
