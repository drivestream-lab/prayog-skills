---
name: review-learnings
description: >-
  Cluster docs/records/{id}/learnings.yaml by skill and skill-version.
  Use before a skill PR, or when the team reviews its learnings.
  Does not grade; humans already graded via human-artifact.
disable-model-invocation: true
---

# Review learnings

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Summarise open LEARN rows. Group by `skill` × `skill-version`. Cite
`human-artifact`. Propose a skill change per cluster (what the skill should do
differently); in prayog-skills it lands with a test that fails before it — a
validator fixture, or a planted defect when only the judge can see it — and
bumps skill-version.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

1. `docs/records/{id}/learnings.yaml` files still on the branch (walk-time),
   and the `learnings` rows of the closeouts `docs/spec/{id}/closeout/W{wave}.md`
   (the build lane's rows: `/close-wave` copies them from the `review-change`
   review blocks; read them on the feature branch or the merged closeout pull
   requests, since the integrate gate drops the closeouts).

## Outputs

A summary on the pull-request or chat. Not a new report on the integration branch.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-learnings |
| skill-version | 3.0.0-rc.9.2 |
| kind | chore |
| repo | the repo that holds the LEARN files |
| role | platform-engineer |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Do not invent LEARN rows. Do not questionnaire.
2. Skip rows missing `human-artifact`.
3. Same skill for a person and an agent.

## How to run

**Person.** `/review-learnings`. Read the yaml. Cluster. Stop.
**Agent.** Same.
