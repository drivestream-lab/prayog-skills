---
name: triage-item
description: >-
  Record kind and attributes for a work item, then dispatch the kind graph.
  Use before any daily kind (enhancement, bug, chore, spike) and when the
  kind is not already recorded. Does not write a PRD.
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

A recorded triage on the work (labels `kind/{kind}` and `attr/{attr}` on
the ticket or pull-request). For **spike**, also write the finding:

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
| initiative | walking-skeleton (write-outline …) |
| incident-fix / rollout / data-migration / deprecation | declared graph in `workflow.yaml` |

## Stamp

Write these fields on the triage record (finding for spike, otherwise the
ticket body or pull-request comment the person can open).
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
| model | recorded at run time; this skill does not name a model |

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

**Person.** Open this `SKILL.md`. Record kind and attributes. For spike,
write `docs/spike/{id}.md` and stop. Else follow the kind table.

**Agent.** Read this `SKILL.md` and do the same steps.
