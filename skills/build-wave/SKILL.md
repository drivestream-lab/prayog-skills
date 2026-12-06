---
name: build-wave
description: >-
  Prepare and run the wave; produce the code-change as a pull-request from
  the spec and docs/spec/{id}/manifest.yaml. Use after the spec gate, before
  review-code. Composes v0.5.6 pre-implement and loop-spec as sub-steps.
  Refuses self-approve.
disable-model-invocation: true
---

# Build wave

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Prepare and run the wave. Software-engineer implements one task at a time
from the protected work-manifest. Output is a **code-change**.

## Inputs

1. Initiative id (`{id}`), wave id, task id.
2. Spec at `docs/spec/{id}/spec.md`.
3. Work-manifest at `docs/spec/{id}/manifest.yaml` (load only this task's
   `context` and `files`).
4. Test cases at `docs/spec/{id}/test-cases.md` (the quality engineer's):
   for each case this task covers, write its executable test under
   `tests/acceptance/{id}/` **first** — named with the case id, asserting the
   case's `then` at its boundary — and see it fail; then write the code until
   it passes. Never change a case to fit the code.
5. Enforcement profile — `mandate` or `github`.

## Outputs

- **code-change** → `pull-request` (one pull request per task)

Do not invent a Mandate-only copy of the change. The pull request is the
artifact.

Work outside the task's `files` and `context` is visible to `review-code`.

## Stamp

Write these fields on the pull-request / commit trailers as available.
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | build-wave |
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the service repo for this wave |
| role | software-engineer |
| lane | implement (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Implement only the current task's `files`. Run its `proof`.
2. **Refuses self-approve.** Do not approve your own pull-request. Do not
   run `review-code` or `sign-gate` on your own change.
3. Do not edit the protected work-manifest. Changing it reopens spec.
4. Do not apply v2 labels. v3 only (`wave/approved`, `wave/revised`,
   `wave/stale`, `kind/*`, `attr/*`, `hold`).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Load the task context. Implement. Run
proof. Open one pull-request for this task. Stamp. Stop. Next:
`review-code` by someone else.

**Agent.** Read this `SKILL.md` and do the same steps. If asked to
self-approve, refuse `self-approve` and stop.

## This pin

This skill owns implementing the wave. Frozen v0.5.6 packages are **not**
on this tree. Do not invoke `/pre-implement` or `/loop-spec`.

## Enforcement profiles

Works in both `mandate` and `github`. The code-change is the pull-request.
Do not invent a Mandate-only-only copy.
