---
name: write-tests
description: >-
  Write acceptance tests owned outside the coder at tests/acceptance/{id}/.
  Use after write-spec, before review-spec. New v3 job — do not implement
  production code.
disable-model-invocation: true
---

# Write tests

## Job

Acceptance tests owned outside the coder. Quality-engineer writes tests
from the spec; software-engineer does not author this package. New v3 job
(`from: []`).

## Inputs

1. Initiative id (`{id}`) and service repo.
2. Spec at `docs/spec/{id}/spec.md` (behaviour, acceptance-tests, waves).
3. Work-manifest at `docs/spec/{id}/manifest.yaml` (task exit-criteria / proof).
4. Enforcement profile — `mandate` or `github`.

## Outputs

Directory at the contract path **while the item is open**:

- **tests** → `tests/acceptance/{id}/`

Last `/sign-gate` on this service **folds** these files into
`tests/acceptance/{area}/` (`area:` on the manifest, default `core`) and
deletes the `{id}` directory. Do not write a Mandate-only copy.

## Stamp

Write these fields on the test package (file or directory stamp). `skill`
is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-tests |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the service repo under test |
| role | quality-engineer |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Produce tests only under `tests/acceptance/{id}/`.
2. **Refuses implement-production-code.** Do not write production code. Do
   not edit `src/`, application modules, or the spec/manifest except to
   quote them.
3. Cover the spec's `acceptance-tests` section and each task's
   exit-criteria / proof that this wave can exercise.
4. Do not apply v2 labels. v3 only (`spec/*`, `wave/*`, `release/*`,
   `rollout/*`, `closure/*`, `kind/*`, `attr/*`, `hold`).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Read the spec and manifest. Write
acceptance tests under `tests/acceptance/{id}/`. Stamp. Do not implement
features. Stop. Next: `review-spec`.

**Agent.** Read this `SKILL.md` and do the same steps. If asked to implement
production code, refuse `implement-production-code` and stop.

## Enforcement profiles

Works in both `mandate` and `github`. Tests are repo files at
`tests/acceptance/{id}/`. Do not invent a Mandate-only-only copy.
