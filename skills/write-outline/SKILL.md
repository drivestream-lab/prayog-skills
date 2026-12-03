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

**Challenge procedure:** run C1–C7 in
[references/challenge.md](references/challenge.md) before writing any section
(job not solution, why now, solution-vs-job fork, actors, adjacent PRDs and
non-goals, kill assumption, measurable success). On a job/solution fork,
**stop** and put the fork to the PM. Ask only what the brief and repo cannot
answer: **one question per turn**, A/B/C choice table, recommendation and
why, then wait (same turn-taking as `/run-readiness`).

## Inputs

1. Initiative id (`{id}`). Ask if missing. Do not invent a programme prefix.
2. Brief — notes, spoken ask, or a file the user points at.
3. Enforcement profile — `mandate` or `github` (same artifacts either way).
4. Live PRDs in `docs/prd/*.md` — read for C5 (adjacent constraints,
   requirements, and non-goals this initiative may change).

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

**Challenge sections** (must all appear; from C1–C7):

| Section | Content |
|---|---|
| `why-now` | Date/trigger and what happens if nothing ships (C2) |
| `kill-assumption` | `Fails if ___` with a threshold; evidence status of the brief's main claim (C6) |
| `adjacent` | Live PRD lines this initiative changes, quoted, or "none" (C5) |
| `challenge` | Table C1–C7: settled / asked / parked, one line of evidence |

`success-measure` names what is counted, threshold, window, and where the count
lands (C7). A number nobody confirmed is marked `assumed`.

## Stamp

Write these fields on the outline (`delivery-contract.yaml` stamp.fields).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-outline |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the meta repo that holds the outline |
| role | product-manager |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Produce `docs/outline/{id}.md` only. Do not write the PRD.
2. Include every required section above. A missing section is a failed run;
   name the gap.
2a. Run C1–C7. A silently skipped check is a failed run. Copying the brief's
    solution into `job` without naming another shape is a failed run.
2b. Never put more than one question in a message.
2c. A parked check names who confirms, by when, and what happens if the
    answer is no (`parked-without-owner`).
3. Do not apply v2 labels. Allowed labels later in the graph are v3 only
   (`prd/*`, `spec/*`, `wave/*`, `release/*`, `rollout/*`, `closure/*`,
   `kind/*`, `attr/*`, `hold`).
4. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Collect Inputs. Run C1–C7 from
`references/challenge.md`, asking the PM one question per turn where needed.
Write `docs/outline/{id}.md` with every required section and Stamp. Stop.
Next: `write-prd`.

**Agent.** Read this `SKILL.md` and do the same steps, same path, same stamp.
Do not invent a second outline path.

## Enforcement profiles

Works in both `mandate` and `github`. The outline is the repo file. Do not
invent a Mandate-only-only copy of the outline.
