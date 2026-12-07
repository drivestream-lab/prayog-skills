---
name: check-stale
description: >-
  Report stale-signoff from attested files and git history / upstream heads.
  Use after sign-gate or when a push may have dismissed an approval. Gate
  helper; stamp is that gate's decider. Warns in the github profile; does
  not block there.
disable-model-invocation: true
---

# Check stale

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Report stale sign-off. Decision name: **stale-signoff**. New v3 job
(`from: []`). Compare the attested head (the drop commit, which merges) and upstream-heads to files plus
git history.

## Inputs

1. Gate id and attested decision (from `sign-gate` on the pull-request).
2. Current head.
3. Artifact files at contract paths and **git history** (commits since
   the attested head; **upstream** heads of parent gates).
4. Enforcement profile — `mandate` or `github`.

## Outputs

A **stale-signoff** report: whether the signoff is current or stale, and
why (file digest drift, git history moved, upstream head changed). On
meta, also report, from the PRD manifests: **superseded pairs** — a live
`docs/prd/{id}.md` whose manifest `supersedes` names a PRD still in
`docs/prd/` (expected until the new PRD's prd gate; stale after it) — and
**cites-superseded** PRDs — a live PRD or candidate whose manifest
`adjacent` touches a PRD another initiative supersedes (`prd_lint.py`
reports it). The
person finds this as a report on the pull-request or a file they can
open — not a Mandate-only notice.

This skill does **not** merge and does **not** rewrite attestations.

## Stamp

Write these fields on the report. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | check-stale |
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the repository being checked |
| role | the gate's decider (`intent-decider` at prd; `design-decider`
at spec; `release-decider` at wave/release; `housekeeping-decider` at
closure). Helper default: intent-decider |
| lane | ops (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Read attestations and git history. Do not guess staleness. Parse the
   YAML `attestation:` block from the latest **non-dismissed Approve
   review body** (`sign-gate` example; `records.attestation.location` is
   `approve-review-body`). Ignore pull-request comments for attestation.
2. Name the gate, the attested head, the current head, and any drifted
   artifact-paths or upstream heads.
3. In the **github** profile: **warns; does not block**. GitHub may
   dismiss stale approvals natively; this skill still reports.
4. Do not apply v2 labels. When reporting stale, v3 `*/stale` labels only
   (`prd/stale`, `spec/stale`, `wave/stale`, `release/stale`,
   `rollout/stale`, `closure/stale`).
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.
7. Report superseded pairs on meta (warn; do not delete — deletion is
   `/sign-gate` at the new PRD's prd gate).

## How to run

**Person.** Open this `SKILL.md`. Open the latest non-dismissed Approve
review and parse its YAML attestation. Diff artifact files and git
history against attested head and upstream heads. Write the stale-signoff
report. Stamp. Stop.

**Agent.** Read this `SKILL.md` and do the same steps. In `github`, warn
only — do not fail the check as a required blocker.

## Enforcement profiles

Works in both `mandate` and `github`. Same report shape.

- `mandate`: staleness may be enforced by Mandate's gate check.
- `github`: check-stale only warns; enforced staleness is unavailable.
  Native GitHub "dismiss stale approvals" may still apply.

Do not invent a Mandate-only-only copy of the report.
