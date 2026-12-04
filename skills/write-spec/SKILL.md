---
name: write-spec
description: >-
  Draft a repo spec and work-manifest from the PRD at docs/spec/{id}/spec.md
  and docs/spec/{id}/manifest.yaml. Use after /ground-prd, before write-tests.
  Composes v0.5.6 spec-draft and spec-implementation-plan as sub-steps.
disable-model-invocation: true
---

# Write spec

## Job

Draft a repo spec and work-manifest from the PRD. Schema name:
**work-manifest**. One pull request per manifest task.

## Inputs

1. Initiative id (`{id}`) and service repo.
2. Approved PRD from **meta `develop`** (`../<slug>-meta/docs/prd/{id}.md`
   or `gh` of the meta repo). A `docs/prd/{id}.md` that exists only in
   this service clone is `prd-not-from-meta` — refuse.
3. Grounding report at `docs/grounding/{id}/report.md` with verdict
   **in**, and `docs/grounding/{id}/questions.md` with every
   `blocks: true` row answered. Missing report, verdict **out**, or
   empty blocking `answer` is `ungrounded-prd` — refuse.
4. Enforcement profile — `mandate` or `github`.

## Outputs

Both files in the same directory (contract paths):

- **spec** → `docs/spec/{id}/spec.md`
- **work-manifest** → `docs/spec/{id}/manifest.yaml`

Do not write a Mandate-only copy of either file.

### Spec required sections (#50)

Removing any section fails the standard **with the section named**.
`review-spec` and `sign-gate` (spec gate) refuse a spec missing a required
section, naming the gap.

Required on `spec.md`: `behaviour`, `interfaces`, `data`,
`acceptance-tests`, `waves`.

### Work-manifest schema (walking skeleton)

`manifest.yaml` is waves, each with tasks. Each task has:

| Field | Rule |
|---|---|
| id | stable contract id (`TASK-W{n}-{nn}`). Ticket match key is `{initiative}/{id}` (for example `INIT-1/TASK-W1-01`). Do not treat the bare task id as unique across initiatives. |
| title | non-empty |
| kind | work kind for the ticket model |
| files | list of `{path, action}` (`create` \| `modify` \| `delete` \| `inspect`) |
| context | `{prd-sections, spec-sections, adrs, code-paths}` — the builder loads only this |
| depends-on | same-wave task ids (`depends_on` in YAML) |
| exit-criteria | non-empty observable results |
| proof | `{command, expected}` |

Refuse a task without **exit-criteria** or **proof**. Work outside a task's
`files` and `context` is visible to its reviewer. One pull request per task.

Self-contained tasks: a builder loads only that context. When an upstream
PRD or spec section changes, tasks that reference it are found through
`context`.

### Prefer still-validate (existing WorkManifest contract)

Emit `apiVersion: prayog/v1` + `kind: WorkManifest` so
`prayog-skills/references/workmanifest-contract.md`, `scripts/workmanifest_contract.py`,
and `tests/fixtures/workmanifest/` still validate. Do not migrate fixtures
this slice. Walking-skeleton names map onto that schema:

- **waves** → `work[]`
- **depends-on** → `depends_on`
- **exit-criteria** → `exit.criteria`
- **proof** → `exit.proof` with `kind`, `command`, `expected`
- keep `implements` (REQ-*) and wave `verification` so the existing
  validator still passes
- additive v3 fields the validator ignores: task `title`, task `kind`,
  `context`, and manifest `area:` (fold destination under
  `tests/acceptance/{area}/`, default `core`)

Do not put ticket `state` or `status` on the manifest (forbidden mutable
fields on the approved WorkManifest). State lives on tickets (`sync-tickets`).

After the **spec** gate the work-manifest is protected: changing it
**reopens spec** and makes downstream waves stale. State this; do not
implement Mandate.

Spec + `{id}` tests are **walk-time**. Last `/sign-gate` on this service
folds tests into `tests/acceptance/{area}/` and deletes `docs/spec/{id}/`.

## Stamp

Write these fields on spec.md and manifest.yaml. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-spec |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the service repo this spec belongs to |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Produce both `docs/spec/{id}/spec.md` and `docs/spec/{id}/manifest.yaml`.
2. Include every spec section. Name any gap.
3. Refuse a task without exit-criteria or proof.
3a. Refuse `ungrounded-prd` and `prd-not-from-meta`. Cite the grounding
    report in task `context`.
4. Do not implement production code. Do not write acceptance tests (that is
   `write-tests`).
5. Do not apply v2 labels. v3 only (`spec/approved`, `spec/revised`,
   `spec/stale`, `kind/*`, `attr/*`, `hold`, and other v3 gate labels).
6. Do not author REVIEWERS or CODEOWNERS.
7. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Draft `spec.md` with the five sections.
Draft `manifest.yaml` as a WorkManifest that still validates, with every
task field above. Stamp both. Stop. Next: `write-tests`.

**Agent.** Read this `SKILL.md` and do the same steps, same paths, same stamp.
Validate with `python3 scripts/workmanifest_contract.py docs/spec/{id}/manifest.yaml`
when that script is on the path.

## This pin

This skill owns the spec and work-manifest. Frozen v0.5.6 packages are
**not** on this tree. Write `docs/spec/{id}/` here.

## Enforcement profiles

Works in both `mandate` and `github`. Spec and manifest are repo files. Do
not invent Mandate-only-only copies.
