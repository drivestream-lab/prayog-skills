---
name: close-wave
description: >-
  Validate a finished wave against its requirements before the wave gate.
  Use after review-code. Composes v0.5.6 ground-spec as a tool. Evidence
  path is mandate-verify-bundle when the profile supplies it.
disable-model-invocation: true
---

# Close wave

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Validate a finished wave against its requirements. Check before the wave
gate. Record leftover risk. Do not merge.

## Inputs

1. Initiative id (`{id}`), wave id.
2. Spec at `docs/spec/{id}/spec.md` and manifest at
   `docs/spec/{id}/manifest.yaml` (this wave's tasks, exit-criteria, proof).
3. Merged-ready pull-request(s) for the wave's tasks.
4. Evidence: `mandate-verify-bundle` when the `mandate` profile produced
   one; in `github`, the same proof commands and pull-request checks.
5. Enforcement profile — `mandate` or `github`.

## Outputs

A wave closeout recorded on the **pull-request** only (comment or Approve
body). Required golden sections: `requirements-met`, `leftover-risk`.
Removing one fails with the section named.

Do **not** write a Ground-Report or a file beside the spec on the integration branch.
When Mandate produced `mandate-verify-bundle`, link it from the PR.

### Forge baton (pass)

Emit `handoff.forge`. Same style as `/write-prd`. Closeout stays on the
pull-request. Do not write `pr-body.md`.

```yaml
handoff:
  contract: sdd-delivery/v3
  stage: close-wave
  outcome: pass
  artifact:
    path: null
  next_candidates:
    - wave-pr-action
  human_checkpoint: true
  external_action: true
  forge:
    action: open_pr
    draft: false
    title: "wave: {id}"
    body-from: docs/spec/{id}/spec.md
    head_ref: {wave-branch}
    base_ref: <the integration branch>
    includable:
      - (paths this wave actually changed)
```

## Stamp

Write these fields on the closeout. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | close-wave |
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the service repo for this wave |
| role | software-engineer |
| lane | implement (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Do not merge. Wave merge is `sign-gate` at the wave gate.
2. Include `requirements-met` and `leftover-risk`. Name any gap. Closeout
   is on the pull-request, never a repo markdown next to the spec.
3. Evidence required at the wave gate (`delivery-contract.yaml` wave
   `evidence: required`). Point at `mandate-verify-bundle` or the github
   proof that stands in for it — same facts, not a second standard.
4. Do not apply v2 labels. v3 only (`wave/approved`, `wave/revised`,
   `wave/stale`, `kind/*`, `attr/*`, `hold`).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Check each task's proof against the
spec. Write `requirements-met` and `leftover-risk`. Stamp. Emit the
wave-pr baton. Stop. Next: `/commit-workspace` then `/open-pr`,
then wave `/sign-gate`.

**Agent.** Read this `SKILL.md` and do the same steps.

## This pin

This skill owns wave closeout on the pull request. Frozen v0.5.6 packages
are **not** on this tree. Do not write a Ground-Report on the integration branch.

## Enforcement profiles

Works in both `mandate` and `github`. Same requirements, same leftover
risk. Do not invent a Mandate-only-only copy of the closeout.
