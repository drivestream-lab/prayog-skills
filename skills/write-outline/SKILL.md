---
name: write-outline
description: >-
  Write an outline against the outline standard at docs/outline/{id}.md.
  Use when starting an initiative, before write-prd. One skill for a person
  and an agent. New v3 job — no v0.5.6 package to compose.
disable-model-invocation: true
---

# Write outline

## Job

Write an outline against the outline standard. Challenge the brief; do not
copy it into headings. This is a new v3 job (`from: []` in
`reports/v3-skill-mapping.yaml`).

## Inputs

1. Initiative id (`{id}`). Ask if missing. Do not invent a programme prefix.
2. Brief — notes, spoken ask, or a file the user points at.
3. Enforcement profile — `mandate` or `github` (same artifacts either way).

## Outputs

Exactly one repo file at the contract path:

- **outline** → `docs/outline/{id}.md`

Do not write a Mandate-only copy. Paperclip and Mandate may link here; they
are never the only copy.

### Required sections

Removing any section fails the standard **with the section named**.

**#50 standard** (must all appear): `problem`, `users`, `outcome`,
`out-of-scope`, `success-measure`.

**Golden sections** (must all appear): `job`, `actors`, `non-goals`.

Overlapping meaning (include both names; do not drop one):

| Golden | #50 | Treat as |
|---|---|---|
| job | problem | the job to be done / who hurts |
| actors | users | who can actually act |
| non-goals | out-of-scope | load-bearing exclusions |

`outcome` and `success-measure` have no golden alias — both are required.

## Stamp

Write these fields on the outline (`delivery-contract.yaml` stamp.fields).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-outline |
| skill-version | 3.0.0-rc.1 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the meta repo that holds the outline |
| role | product-manager |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Produce `docs/outline/{id}.md` only. Do not write the PRD.
2. Include every required section above. A missing section is a failed run;
   name the gap.
3. Do not apply v2 labels. Allowed labels later in the graph are v3 only
   (`prd/*`, `spec/*`, `wave/*`, `release/*`, `rollout/*`, `closure/*`,
   `kind/*`, `attr/*`, `hold`).
4. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Collect Inputs. Write `docs/outline/{id}.md`
with every required section and Stamp. Stop. Next: `write-prd`.

**Agent.** Read this `SKILL.md` and do the same steps, same path, same stamp.
Do not invent a second outline path.

## Enforcement profiles

Works in both `mandate` and `github`. The outline is the repo file. Do not
invent a Mandate-only-only copy of the outline.
