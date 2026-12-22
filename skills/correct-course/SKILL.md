---
name: correct-course
description: >-
  One entry for a change found mid-way: a repo the impact missed, a contract
  that must change, a spec that cannot be built as written, a blocker, or work
  that belongs to another kind. Asks what changed, routes it to the right
  question kind and owner, and says which lane reopens. Use in any repo, at
  any step. One skill for a person and an agent.
disable-model-invocation: true
---

# Correct course

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

People should not need to know the question kinds to raise a change. Ask
**what changed**, then route it: the right kind, the right owner, the lane
that reopens. Never decide the change yourself — it is the owner's call.

## Start

Follow `prayog-skills/references/next-step.md` § Start (the item comes from where
you are). No claim: this skill opens a question, it does not do a step.

## Route

| What changed | Question kind (its owner: contract `decision_kinds`) | What reopens |
|---|---|---|
| a repo the impact map missed (or included for nothing) | `impact` | an impact amendment in the solution-design repo: the repo is added with evidence and the solution signed again; repos in flight are untouched |
| a contract must change (a field, a version, breaking) | `contract-scope` | the contract in the provider repo; the contract gate is signed again |
| the spec cannot be built as written | `spec-change` | the spec lane in that repo |
| the cross-repo order no longer works | `plan-order` | the plan in the solution-design repo |
| something blocks the work | `blocked` | nothing until it is answered |
| the work is another kind (it is a bug, not an enhancement) | `reclassify` | triage |

## Sequence

Every question this skill puts to the person is asked as
`prayog-skills/references/question-message.md` § Asking and § Targets define.

1. Ask the person (or read from the finding) what changed, in one sentence.
2. Pick the row above. If two fit, ask which.
3. Raise the question of the row's kind (§ Body: scenario, options,
   recommendation), recorded in the log of the lane that reopens; it
   mentions the owner's team.
4. Stop, and end the run as `prayog-skills/references/next-step.md` § End
   defines, its next steps from `prayog frontier`: the item now shows the
   question as blocking, and who answers it.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | correct-course |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of this repo |
| role | the role you act in |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | triage |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Route; never decide the change.
2. One question per change, to its owner, in the reopening lane's log.
3. Same skill for a person and an agent.
