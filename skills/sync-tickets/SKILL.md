---
name: sync-tickets
description: >-
  One-way sync of the neutral ticket-model in the github profile from
  docs/spec/{id}/manifest.yaml. Use after the spec gate or when tickets
  must match the manifest. Composes v0.5.6 create-board-tickets as a tool.
  Refuses two-way-sync.
disable-model-invocation: true
---

# Sync tickets

## Job

One-way sync of the **ticket-model**. This skill is the **github profile**
writer. In the `mandate` profile, Mandate writes tickets through a tracker
adapter; do not compete with that writer. Tickets are never the source of
truth.

## Inputs

1. Work-manifest at `docs/spec/{id}/manifest.yaml` (and parent initiative
   identity).
2. Tracker target already seeded by Launchpad (GitHub issues + programme
   board). Use `project_board.number` and `project_board.url` from
   governance (Launchpad `status` prints the number). Do not create
   REVIEWERS or CODEOWNERS. Do not seed the board layout here.
3. Profile: this skill runs as the writer only for **github profile**.
4. Existing tickets keyed by `{initiative}/{id}` (task `id` plus parent
   initiative). Never match on task `id` alone.

## Outputs

Tracker tickets projected from the manifest. Schema name: **ticket-model**.

Each ticket has:

| Field | Rule |
|---|---|
| id | ticket match key `{initiative}/{id}` (example `INIT-1/TASK-W1-01`); match on initiative **and** task id so a retry never duplicates and two initiatives cannot share a ticket |
| title | from the task |
| kind | from the task / initiative kind |
| attributes | `attr/*` from the contract (`security`, `performance`, `infrastructure`, `docs`) |
| links | upstream, pull request, wave, introduced-in, requirement |
| state | **derived**, never set by hand: `planned`, `in-progress`, `in-review`, `done`, `stopped` |

State comes from what happened (a pull request merged, a gate signed, a
stop recorded). The **last blocking gate** for `{id}` derives `done`.
`done` and `stopped` project to GitHub issue state **CLOSED**. Other
derived states stay **OPEN**. Closing a ticket by hand in the tracker
changes nothing; the next one-way sync restores derived state (re-opens
if the item is not done). Match `{initiative}/{id}` only — never close a
different id.

Security items get a restricted ticket, or only a placeholder where the
tracker cannot restrict.

## Stamp

Write these fields on the sync record (pull-request comment or local
log the person can open). `skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sync-tickets |
| skill-version | 3.0.0-rc.1 |
| profile | github (writer). mandate: skip — Mandate writes tickets |
| kind | initiative (or the recorded kind) |
| repo | the service repo whose manifest is being synced |
| role | platform-engineer |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. **Refuses two-way-sync.** Never two-way. Tracker edits change nothing.
   Never treat the tracker as source of truth.
2. Match by `{initiative}/{id}`. Never match on task id alone. Two
   initiatives with the same `TASK-W1-01` are two tickets. Retry never
   duplicates.
3. One writer per profile: github → this skill; mandate → Mandate.
4. Do not apply v2 labels. v3 only (`kind/*`, `attr/*`, `hold`, and gate
   labels already on the work).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person (github profile).** Open this `SKILL.md`. Read the manifest.
For each task, find or create one ticket by `{initiative}/{id}`. Set title, kind,
attributes, links. Derive state. Stamp. Stop.

**Agent.** Read this `SKILL.md` and do the same steps. If asked to pull
tracker edits back into the manifest, refuse `two-way-sync`. If profile
is `mandate`, skip (Mandate is the writer).

## Compose (v0.5.6 tools — do not copy those packages)

If installed, invoke then return here for v3 one-way semantics:

- `create-board-tickets` — `skills/forge/create-board-tickets/SKILL.md`

Use it only as a github-profile projection helper. Do not copy v0.5.6
label names. Board issues are projections, not authority.

## Enforcement profiles

- **github profile:** this skill is the writer. Works with no Mandate.
- **mandate:** Mandate's one-way issue copies through a tracker adapter;
  this skill does not also write.

One model, one writer per profile. Do not invent a Mandate-only-only
ticket document as a second source of truth.
