---
name: ground-prd
description: >-
  Map the approved PRD onto this service repo's as-built code. Record in
  or out, cite files, and raise product questions back to the PM. Use after
  the prd gate, before write-spec. Principal-engineer. Does not write the
  spec or the PRD.
disable-model-invocation: true
---

# Ground PRD

## Job

Principal engineer maps the **approved live PRD** onto **this repo as it
exists today**. Product-manager answers user-visible questions. Tech-lead
does not draft a spec until this report is `in` with no unanswered
blocking rows.

This is the spec lane. It is **not** `/run-readiness` (that is PM quality
on meta). Do not score candidates. Do not promote. Do not invent Graphify
or a codegraph provider.

Two outputs:

- **grounding-report** → `docs/grounding/{id}/report.md`
- **grounding-questions** → `docs/grounding/{id}/questions.md`

Do not write `docs/prd/{id}.md`. Do not write `docs/spec/{id}/`. Do not
edit `src/` or tests.

## Inputs

1. Initiative id (`{id}`) and **this** service repo.
2. Approved PRD from **meta `develop`**, not a `docs/prd/{id}.md` that
   lives in this service tree. Resolve in this order and **fail closed**
   if none exist:
   1. Sibling clone `../<slug>-meta/docs/prd/{id}.md` (programme layout).
   2. `gh` (or the forge) of the meta repo on `develop` at
      `docs/prd/{id}.md`.
3. Profile `source_roots` and an as-built file if the profile names one.
4. Enforcement profile — `mandate` or `github`.

A run that cites only the PRD text, with no path under `source_roots`,
is a failed run for verdict **in**.

## Verdict

| Verdict | Next |
|---|---|
| **in** | This repo must implement one or more CAP/REQ. Write the report. Raise questions. |
| **out** | This repo is not affected. Write why (cite PRD ids + what this repo owns). Stop. Do not call `/write-spec`. |
| **needs-input** | `in`, but a `blocks: true` row has an empty `answer`. Stop. PM fills `questions.md`. Re-run this skill. Do not call `/write-spec`. |

`/write-spec` refuses `ungrounded-prd` when this report is missing, is
`out`, or has unanswered blocking questions.

## Required sections (report)

`in-or-out`, `as-built`, `questions`. Removing one fails with the
section named.

`in-or-out` must name CAP/REQ this repo owns, or why **out**.
`as-built` must quote **this clone**: path, symbol, or test name for
each in-scope CAP, or `absent` with the path that was searched.
`questions` may be `none` only when no user-visible outcome is still
guessed.

## Questions (PM loop)

Each row uses `records.question`. Persist in `questions.md`. Cap **10**.
`raiser` is **principal-engineer**.

`blocks: true` only when `/write-spec` would guess a **user-visible
product outcome** (what the user sees, what is refused, what remains
after a failed attempt). Protocol, field names, retry, and module layout
are `blocks: false` (spec HOW).

The PM fills `answer` in this file. Writing the choice only into chat
does not count. After answers that change WHAT, the PM **revise-live**s
the PRD on meta (`/write-prd`); then re-run this skill.

When `needs-input`, also put the same unanswered blocking rows on the
**meta PRD pull-request** as a comment (`body-from` this questions file).
That comment is evidence-off-tree. Do not invent `pr-body.md`. Do not
open a spec PR.

## Stamp

Write these fields on both files. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | ground-prd |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | a contract kind (`initiative` on this walk). Never `feature`. |
| repo | `owner/name` of **this** service repo |
| role | principal-engineer |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Write only the two grounding paths. Do not edit the PRD. Do not write
   the spec, tests, or production code.
2. Include `in-or-out`, `as-built`, `questions`. Name any gap.
3. Read the PRD from meta `develop`. A `docs/prd/{id}.md` that exists
   only in this service clone is `prd-not-from-meta`.
4. Do not require Graphify, a codegraph CLI, or v2 `engg-reviews`.
5. Do not apply v2 labels. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.
7. `sign-gate` at `spec` deletes this directory (`drop-at: spec-gate`).
8. Clerk `answer` into `questions.md`. Chat-only clerking is a failed run.
9. Do not call `/write-spec` while blocking `answer` rows are empty.

## How to run

**Person.** Open this `SKILL.md` in the **service** repo. Resolve the
PRD from meta. Read `source_roots`. Write the report and question log.
Verdict `out` → stop. Verdict `needs-input` → comment on the meta PRD
PR, wait for the PM, re-run. Verdict `in` and questions answered →
`/write-spec`.

**Agent.** Same steps. Same paths. Same stamp.

## This pin

This skill owns spec-lane grounding. Frozen v0.5.6 `/prd-codebase-map`
and `/post-product-questions` are **not** on this tree. Catalogue-only
seams stay on meta `/run-readiness`. As-built lives here.

## Enforcement profiles

Works in both `mandate` and `github`. Artifacts are the repo files.
