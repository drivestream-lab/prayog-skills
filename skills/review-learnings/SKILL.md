---
name: review-learnings
description: >-
  Cluster docs/records/{id}/learnings.yaml by skill and skill-version.
  Use on Friday or before a skill PR. Helper; no Mandate.
  Does not grade; humans already graded via human-artifact.
disable-model-invocation: true
---

# Review learnings

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Summarise open LEARN rows. Group by `skill` × `skill-version`. Cite
`human-artifact`. Propose a skill PR that adds regression cases and bumps
skill-version.

## Inputs

1. `docs/records/{id}/learnings.yaml` files still on the branch (walk-time).
2. Optional: `skills/{name}/evals/`.

## Outputs

A summary on the pull-request or chat. Not a new report on the integration branch.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-learnings |
| skill-version | 3.0.0-rc.8 |
| kind | chore |
| repo | the repo that holds the LEARN files |
| role | platform-engineer |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | the GitHub login that ran this skill |
| actor-type | human or agent (agent: an identity governance lists under `agents`) |
| model | recorded at run time for an agent; n/a for a person |

## NON-NEGOTIABLE

1. Do not invent LEARN rows. Do not questionnaire.
2. Skip rows missing `human-artifact`.
3. Canary: in-flight items keep their stamp `skill-version`; only **new**
   items use the bumped version.
4. Same skill for a person and an agent.
5. Do not apply v2 labels. Do not author REVIEWERS or CODEOWNERS.

## How to run

**Person.** `/review-learnings`. Read the yaml. Cluster. Stop.
**Agent.** Same.
