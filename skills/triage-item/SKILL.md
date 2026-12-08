---
name: triage-item
description: >-
  Record kind and attributes for a work item, mark its intake issue with the
  board key, then dispatch the kind graph. The first step of every kind with
  an intake issue (initiative included). Does not write a PRD.
disable-model-invocation: true
---

# Triage item

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Record **kind** and **attributes**, then follow that kind's graph in
`workflow.yaml`. New v3 job (`from: []` in `reports/v3-skill-mapping.yaml`).

Intake lives on the repo that owns the item. **initiative** is PM on
meta. Daily kinds on a service are **tech-lead** (the SWE who filed a
bug still runs this skill; the stamp is tech-lead, not a fake PM).

## Inputs

1. Work item id (`{id}`). If missing, ask (`question-message.md` § Asking):
   options from what exists, with your recommendation. Write the full body
   in your reply (the person never sees tool output) and **End your turn** —
   the person replies in chat. **Never call a question tool** (no picker) (`picker-call`); **No tool call in a question turn**
   after the body (`tool-in-question-turn`).
2. Enough of the ask to choose a kind. Do not invent a kind to skip a gate.

## Outputs

A recorded triage on the intake issue (the item's GitHub issue in the meta
repo):

1. Labels `kind/{kind}` and `attr/{attr}`.
2. The item key marker `<!-- prayog-board: {id} -->` appended to the issue
   body (once; keep the rest of the body as it is). `/sync-board` adopts the
   issue by this marker as the item ticket; without it sync-board stops
   `no-intake`.
3. The stamp (§ Stamp) as a comment on the issue.

Then `/sync-board {id}`: the item ticket shows `planned` from triage on.
For **spike**, also write the finding:

- **finding** → `docs/spike/{id}.md`

Kinds (exactly one):

`initiative`, `enhancement`, `bug`, `incident-fix`, `chore`, `spike`,
`rollout`, `data-migration`, `deprecation`.

Attributes (zero or more): `security`, `performance`, `infrastructure`,
`docs`.

Then dispatch:

| Kind | Path |
|---|---|
| enhancement | write-spec → write-tests → one wave → sign-gate |
| bug | failing write-tests first → spec → wave → sign-gate |
| chore | wave + existing tests; no new PRD |
| spike | `docs/spike/{id}.md`; **no merge** |
| initiative | write-outline → write-prd → run-readiness → prd … (the first is the walking skeleton) |
| incident-fix / rollout / data-migration / deprecation | declared graph in `workflow.yaml` |

## Stamp

Write these fields on the triage record (finding for spike, otherwise the
stamp comment on the intake issue).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | triage-item |
| skill-version | 3.0.0-rc.8 |
| kind | the recorded kind |
| repo | the repo that holds this item |
| role | product-manager on **initiative** (meta). **tech-lead** on daily
kinds in a service repo (enhancement, bug, chore, spike, …) |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | triage |
| actor | the GitHub login that ran the triage |
| actor-type | human or agent (agent: an identity governance lists under `agents`) |
| model | recorded at run time for an agent; n/a for a person |

## NON-NEGOTIABLE

1. Choose exactly one kind from the list above. Name attributes from the
   list or none.
2. Spike never merges. Do not open a merge gate for a spike.
3. Do not write a PRD from this skill.
4. Do not apply v2 labels. v3 only (`kind/*`, `attr/*`, `hold`, and gate
   labels already on the work).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.
7. Check the item's `hold` label at the start and again before applying labels; a held item is paused: say so and end the run (no stop comment; `prayog-skills/references/stop.md`).

## How to run

**Person.** Open this `SKILL.md`. Record kind and attributes, write the
board marker and the stamp on the intake issue, run `/sync-board {id}`. For
spike, write `docs/spike/{id}.md` and stop. Else follow the kind table.

**Agent.** Read this `SKILL.md` and do the same steps.
