---
name: review-code
description: >-
  Blocking code review of the wave pull-request, never one's own. Use after
  build-wave, before close-wave. New v3 job. Reads REVIEWERS from the base
  branch (the integration branch). Refuses review-own-change and merge.
disable-model-invocation: true
---

# Review code

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Blocking code review, never one's own. Recorded decision name:
**code-review**. New v3 job (`from: []`).

## Inputs

1. The code-change pull-request.
2. Task id, spec at `docs/spec/{id}/spec.md`, manifest at
   `docs/spec/{id}/manifest.yaml` (this task's `files` and `context`).
3. Test cases at `docs/spec/{id}/test-cases.md` and the tests under
   `tests/acceptance/{id}/`: every case this task covers has a test named
   with its id that asserts the case's `then` at its boundary; a missing or
   weakened test is a blocking finding.
4. **REVIEWERS from the base branch (the integration branch)**, never from the PR under
   review. Blocking vs advisory as written there. Consume generated
   CODEOWNERS; do not author REVIEWERS or CODEOWNERS.
5. Enforcement profile — `mandate` or `github`.

## Outputs

A **code-review** decision on the pull-request (`decision` path is
`pull-request`). Do not invent a Mandate-only copy as the only record.

Work outside the task's `files` and `context` is in scope for this review
and must be named if present.

### LEARN clerk (walk-time)

On **request-changes** (or `wave/revised`), append one row to
`docs/records/{id}/learnings.yaml`. `human-artifact` is required (the
review comment or label). `skill` is the **producer that missed**
(`build-wave`), never this reviewer skill grading itself. No questionnaire.

## Stamp

Write these fields on the decision. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-code |
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the service repo under review |
| role | code-reviewer |
| lane | implement (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. **Refuses review-own-change.** If you authored the pull-request, stop.
   Another holder of `code-reviewer` (or the REVIEWERS path) must review.
2. **Refuses merge.** This skill records a review; it does not merge.
3. Blocking REVIEWERS entries block the next merge until revised or
   withdrawn; advisory entries are recorded only. Thresholds are Mandate-only
   (`mandate` profile); in `github`, GitHub required approvals + generated
   CODEOWNERS enforce blocking paths.
4. Do not apply v2 labels. v3 only (`wave/*`, `kind/*`, `attr/*`, `hold`).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Confirm you did not author the change.
Read REVIEWERS from the integration branch. Review the diff against the task context.
Record the code-review decision. Stamp. Stop. Next: `close-wave`.

**Agent.** Read this `SKILL.md` and do the same steps. If the author is
you, refuse `review-own-change`. If asked to merge, refuse `merge`.

## Enforcement profiles

Works in both `mandate` and `github`.

- `mandate`: REVIEWERS enforced in full (blocking, advisory, thresholds).
- `github`: GitHub required approvals and generated CODEOWNERS; advisory
  and thresholds are stated as unavailable.

The decision is on the pull-request. Do not invent a Mandate-only-only copy.
