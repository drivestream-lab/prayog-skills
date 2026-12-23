---
name: review-solution
description: >-
  Judge one solution paper at its stage — candidate 1, candidate 2, or the
  promoted solution — with the impact map, in a fresh context given only the
  files: score eight rows (coverage, providers, order, evidence, outs, the CTR
  trace, compatibility and rollout, risks), challenge every out, record each
  risk against the requirement it threatens, and derive the outcome. Writes
  docs/solution/{id}-review.md in the solution-design repo. Never compares two
  candidates. One skill for a person and an agent.
disable-model-invocation: true
---

# Review solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Find what is wrong with the impact map and the solution before anyone builds on
them. A wrong **out** is the costliest miss in a programme of many repos; a
compatible-looking change that breaks a consumer is the next. Challenge both,
with evidence.

**One paper, one stage** (`prayog-skills/references/prompt-architecture.md`): the manifest's `stage` is the
workflow stage you run in (contract `steps.review-solution.stages`). `candidate-<n>` judges candidate n alone
(`docs/solution/{id}/{n}.md`, the latest on disk; never the red team's no-rival record); `promoted` judges the
promoted solution (`docs/solution/{id}.md`) once its owner resolved the packet and reviewed it
(`judged-before-resolved`). You never compare two candidates; the comparison is a step of its own.

Run **in another context than the author's**, as
`prayog-skills/references/judge-context.md` defines (its invocation
`/review-solution {id}`), and record `judge` in the manifest (`leaked-brief`).

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or handed to a
named later lane, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.review-solution.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |
| `impact` (`docs/impact/{id}.md`) | yes | this lane's branch |
| `solution-candidate` (`docs/solution/{id}/{n}.md`): candidate n, at a candidate stage | no | this lane's branch |
| `solution` (`docs/solution/{id}.md`): the promoted solution, at the `promoted` stage | no | this lane's branch |
| the code of the impacted and out repos (`prayog-skills/references/code-access.md`), the catalog | context | the repos beside this one |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

Declare every file read in `read` (`prayog-skills/references/code-access.md` §
Read scope; `borrowed-answer`).

## Rows

| Row | Pass when |
|---|---|
| D1 coverage | every PRD requirement lands in at least one impacted repo |
| D2 providers | each contract has exactly one provider, and it is impacted |
| D3 order | the order has no cycle and keeps every consumer working: what builds on another repo's code comes after it; whoever must accept a change comes before whoever starts sending it |
| D4 evidence | each in and maybe cites a **use site** (the call, subscription, read or import) that reads as quoted — a version pin or a catalog entry is not one |
| D5 outs | every out is challenged: its searches covered every link type (calls, topics with their wildcards, shared types, data, settings), and the catalog does not declare it a consumer of an interface this item changes |
| D6 trace | every PRD contract appears by its CTR id; a contract the PRD does not name carries its question |
| D7 compatibility | each `extension` really adds only optional things (nothing a consumer relies on is removed or tightened); each `new-version` says why; each rollout fits: nothing reaches users before what it depends on is live, in whichever direction the dependency runs |
| D8 risks | each decision and contract is read for what could fail a requirement: a **risk** (it threatens a requirement), a **sensitivity point** (a small change here ripples into a requirement), or a **non-risk** (sound). Every risk names the requirement it threatens; an unmitigated risk to a requirement FAILs |

Quote the files for each verdict, verbatim; a row that rests on code cites it
(`evidence`, `prayog-skills/references/code-access.md`). For every out row,
search for what the author did not: `agree` records your own `searched` (the
check runs them again), `disagree` cites the code that links the repo.

## Outcome (derived, never chosen)

| Facts | `recommend.action` |
|---|---|
| an out is disagreed | `impact` |
| a row FAILs (on the promoted solution: major — it returns as candidate 1) | `findings` |
| at the loop's cap, the owner chose upstream: the cause is in the signed PRD, which this lane rejects — stop with "PRD rejected: re-triage" (`prayog-skills/references/stop.md`) | `failed` |
| at the loop's cap, the owner chose stop | `failed` |
| otherwise | `pass` |

On the promoted solution, `pass` is **minor**: an owner's changed answer or a review edit is the fold's,
never a finding.

**Decision packet.** At `pass`, every owner decision of the lane answered for
the owner (`acting`, `policy`) waits in `docs/solution/{id}-decisions.md` for
its owner (`decision_kinds`; `prayog-skills/references/decision-packet.md` §
The judge). The packet **never holds a loop**: you collect into it at every
stage, and the owner resolves it after promote (§ When the owner resolves). On
the promoted solution a new owner decision is asked of the owner in this
session and answered in the question log, never a new packet cycle
(`promoted-packet-cycle`).

A row its owner knowingly accepts is `ACCEPTED`, not a pass: its owner answers one
question in the lane's question log, then copy the row into the signed paper's
`callouts` (`prayog-skills/references/escalation.md` § Accepting one failing row).
An accepted row does not count as failing.

The loop is `prayog-skills/references/escalation.md` (contract
`steps.review-solution.loop`: its round and question caps, its escalation
kind; the questions counted are the solution questions log's). One round history: each
`history` round names its `stage` and `outcome`, and rounds count per stage —
each stage's loop has its own cap. Its questions
(an accepted row, the escalation) are asked as
`prayog-skills/references/question-message.md` § Asking and § Targets define and recorded
with `python3 prayog-skills/bin/prayog ask record docs/solution/{id}-questions.md`.

Write `docs/solution/{id}-review.md` to `references/solution-review-schema.md`,
run `prayog check review-solution {id}` (the id may be left out), and end the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check (`prayog lint solution-review`, `prayog check`) | Refuses |
|---|---|
| sources | a missing PRD, impact map or paper of the stage; a status git does not show; a non-signed source with no callout |
| stage | a stage the contract does not name, a candidate that is not the latest on disk or is the no-rival record, promoted with no promoted solution (`bad-stage`) |
| context | no `judge` record, or a sub-agent brief carrying more than the fixed one (`leaked-brief`) |
| rows | a row D1–D8 without a verdict and a quote |
| outs | an out of the impact map not challenged; an agreement without searches, or one a search contradicts; a disagreement without code (`out-contradicted`) |
| evidence | a quote that is not in a source paper, a citation that does not read back (`unquoted-verdict`, `unverified-evidence`) |
| risks | a risk without the requirement it threatens and where it comes from |
| owner | on the promoted solution, the packet unresolved or the review unrecorded (`judged-before-resolved`), a new packet cycle (`promoted-packet-cycle`) |
| outcome | `recommend.action` other than what the rows require |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-solution |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | the lane's role from the contract (`lanes.solution.personas`) |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/solution/{id}-review.md`.
2. Every row has a verdict and a quote; every out is challenged; every risk names its requirement.
3. The outcome follows the table; never choose it.
4. Fresh context only.
5. One paper at its stage; never compare candidates, never ask which one goes on.
