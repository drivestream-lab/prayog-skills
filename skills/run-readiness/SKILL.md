---
name: run-readiness
description: >-
  Impact per repo, grounding report, and question log at
  docs/readiness/{id}/report.md and docs/readiness/{id}/questions.md. Use
  after write-prd, before the prd gate. Composes v0.5.6 impact-map, repo-graph,
  codebase-map, and product-question skills as tools.
disable-model-invocation: true
---

# Run readiness

## Job

Impact per repo, grounding report, and question log. Principal engineer
reviews the PRD against the fleet; the product-manager answers questions.

## Inputs

1. Initiative id (`{id}`).
2. PRD at `docs/prd/{id}.md`.
3. Service catalogue / repo graph if present.
4. Enforcement profile — `mandate` or `github`.

## Outputs

Repo files at the contract paths (never Mandate-only copies):

- **readiness-report** → `docs/readiness/{id}/report.md`
- **question-log** → `docs/readiness/{id}/questions.md`

The question log is a file. H9 of human-compatibility: a person finds it
at that path. Each question row uses the **question** record fields:

| Field | Rule |
|---|---|
| question | the ask |
| scenario | when it happens |
| example | a concrete case |
| recommendation | what the raiser would do |
| raiser | who asked |
| blocks | whether the prd gate waits |
| answer | filled by product-manager, or empty |
| round | 1-based |

### Required sections (golden)

The report must include: `impact`, `grounding`, `questions`. Removing one
fails with the section named.

## Stamp

Write these fields on both outputs. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-readiness |
| skill-version | 3.0.0-rc.1 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the meta repo that holds readiness |
| role | principal-engineer |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Write only the two readiness paths above. Do not edit the PRD.
2. Include `impact`, `grounding`, `questions`. Name any gap.
3. Do not apply v2 labels. v3 only (`prd/*`, `spec/*`, `wave/*`,
   `release/*`, `rollout/*`, `closure/*`, `kind/*`, `attr/*`, `hold`).
4. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Read the PRD. Write the report and
question log. Wait for answers on open questions that block the prd gate.
Fold answers into the PRD. `sign-gate` at `prd` deletes this readiness
directory (`drop-at: prd-gate`).

**Agent.** Read this `SKILL.md` and do the same steps, same paths, same stamp.

## Compose (v0.5.6 tools — do not copy those packages)

If installed, invoke then return here to write the v3 paths:

- `prd-impact-map` — `skills/requirements/prd-impact-map/SKILL.md` (impact per repo)
- `ensure-repo-graph` — `skills/engg-reviews/ensure-repo-graph/SKILL.md`
- `prd-codebase-map` — `skills/engg-reviews/prd-codebase-map/SKILL.md`
- `post-product-questions` — `skills/engg-reviews/post-product-questions/SKILL.md`
- `review-product-questions` — `skills/engg-reviews/review-product-questions/SKILL.md`

Translate any v0.5.6 report paths into `docs/readiness/{id}/`. Do not keep
a second copy under old paths as the source of truth.

## Enforcement profiles

Works in both `mandate` and `github`. Artifacts are the repo files. Do not
invent Mandate-only-only copies.
