---
name: write-prd
description: >-
  Write the PRD by challenging the brief; produce docs/prd/{id}.md against
  the PRD standard. Use after write-outline, before run-readiness. May compose
  v0.5.6 prd-think and prd-quality as sub-steps; validate-prd is a named
  sub-step, not a top-level package.
disable-model-invocation: true
---

# Write PRD

## Job

Write the PRD by challenging the brief. Expanding outline headings is a
failed run. Schema name: **prd**.

## Inputs

1. Initiative id (`{id}`).
2. Outline at `docs/outline/{id}.md` (context; challenge it).
3. Enforcement profile — `mandate` or `github`.

## Outputs

Repo file at the contract path:

- **prd** → `docs/prd/{id}.md`

In the **same PR**, delete walk-time `docs/outline/{id}.md` if it exists
(`drop-at: write-prd`). Do not keep the outline on `develop`.

### Required sections

Removing any section fails the standard **with the section named**. Gates
(`sign-gate` at prd) refuse a PRD missing a required section, naming the gap.

**#50 standard:** `intent`, `requirements`, `journeys`, `constraints`,
`open-questions`.

**Golden sections (and schema prd):** `job`, `actors`, `non-goals`.

Include both sets. Overlapping meaning (do not drop either name):

| Golden | #50 | Treat as |
|---|---|---|
| job | intent | job-to-be-done / why this PRD exists |
| actors | (restated under journeys) | who can act |
| non-goals | constraints | load-bearing exclusions and limits |

## Stamp

Write these fields on the PRD. `skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-prd |
| skill-version | 3.0.0-rc.1 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the meta repo that holds the PRD |
| role | product-manager |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Produce `docs/prd/{id}.md`. Delete `docs/outline/{id}.md` in this PR when
   present. Do not write the spec or tests. Do not leave the outline on
   `develop`.
2. Include every required section. Name any gap.
3. WHAT not HOW — no routes, payloads, frameworks, or module names in
   requirement text.
4. Do not apply v2 labels. v3 only (`prd/approved`, `prd/revised`,
   `prd/stale`, `kind/*`, `attr/*`, `hold`, and later `spec/*` / `wave/*` /
   `release/*` / `rollout/*` / `closure/*`).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Challenge the outline. Write
`docs/prd/{id}.md` with every required section and Stamp. Delete
`docs/outline/{id}.md` in the same change. Optionally run named sub-steps
below. Stop. Next: `run-readiness`.

**Agent.** Read this `SKILL.md` and do the same steps, same path, same stamp.

## Compose (v0.5.6 tools — do not copy those packages)

If installed, invoke as named sub-steps then return here to write
`docs/prd/{id}.md`:

- `prd-think` — `skills/requirements/prd-think/SKILL.md`
- `prd-quality` — `skills/requirements/prd-quality/SKILL.md` (standard check
  inside write-prd and at the prd gate)
- **validate-prd** (sub-step, not a new directory): compose
  `validate-requirements`, `review-findings`, `update-documents` from
  `skills/requirements/` before the prd gate

## Enforcement profiles

Works in both `mandate` and `github`. The PRD is the repo file. Do not
invent a Mandate-only-only copy.
