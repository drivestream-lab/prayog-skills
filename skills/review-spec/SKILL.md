---
name: review-spec
description: >-
  Tech-review decision against the codebase for docs/spec/{id}/spec.md and
  docs/spec/{id}/manifest.yaml. Use after write-tests, before the spec gate.
  Composes v0.5.6 initiative-feasibility and spec-technical-review as tools.
disable-model-invocation: true
---

# Review spec

## Job

Tech-review decision against the codebase. Recorded decision name:
**tech-review** (design class; blocking false in the contract's
`recorded_decisions`, but this skill still names gaps).

## Inputs

1. Initiative id (`{id}`) and service repo.
2. Spec at `docs/spec/{id}/spec.md`.
3. Work-manifest at `docs/spec/{id}/manifest.yaml`.
4. Acceptance tests at `tests/acceptance/{id}/`.
5. Enforcement profile — `mandate` or `github`.

## Outputs

A **tech-review** decision on the spec pull-request (`decision` artifact
path is `pull-request`). Do not invent a second Mandate-only decision file
as the only copy.

### Required sections (golden)

The decision must include: `gaps`, `risks`, `harness`. Removing one fails
with the section named.

This skill also refuses a spec missing a #50 section (`behaviour`,
`interfaces`, `data`, `acceptance-tests`, `waves`), **naming the gap**.
It refuses a task without exit-criteria or proof, naming the task id.

### LEARN clerk (walk-time)

When the spec is **revised**, append one row to
`docs/records/{id}/learnings.yaml`. `human-artifact` is required (comment
or `spec/revised`). `skill` is `write-spec` (the producer), not this
reviewer. No questionnaire. The producing skill does not grade itself.

### Forge baton (pass)

Emit `handoff.forge`. Same style as `/write-prd`. GitHub PR body is
evidence-off-tree.

```yaml
handoff:
  contract: sdd-delivery/v3
  stage: review-spec
  outcome: pass
  artifact:
    path: docs/spec/{id}/spec.md
  next_candidates:
    - spec-pr-action
  human_checkpoint: true
  external_action: true
  forge:
    action: open_draft_pr
    draft: false
    apply_labels: [spec/revised]
    title: "spec: {id}"
    body-from: docs/spec/{id}/spec.md
    includable:
      - docs/spec/{id}/spec.md
      - docs/spec/{id}/manifest.yaml
      - tests/acceptance/{id}/
```

If this review names reviewers, read **REVIEWERS from the base branch
(`develop`)**, never from the PR under review. Blocking vs advisory as
written on that file. Consume REVIEWERS / generated CODEOWNERS; do not
author them.

## Stamp

Write these fields on the decision. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-spec |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the service repo under review |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Do not implement. Do not merge.
2. Name missing spec sections and missing task exit-criteria / proof.
3. Do not apply v2 labels. v3 only (`spec/approved`, `spec/revised`,
   `spec/stale`, `kind/*`, `attr/*`, `hold`).
4. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Read spec, manifest, tests, and the
codebase. Write the tech-review with `gaps`, `risks`, `harness`. Stamp.
Emit the spec-pr baton. Stop. Next: `/commit-workspace` then
`/open-draft-pr` (not `sign-gate` yet).

**Agent.** Read this `SKILL.md` and do the same steps. Do not open the PR
here. Do not write `pr-body.md`.

## This pin

This skill owns the tech-review decision. Frozen v0.5.6 packages are
**not** on this tree.

## Enforcement profiles

Works in both `mandate` and `github`. The decision lives on the
pull-request. Do not invent a Mandate-only-only copy.
