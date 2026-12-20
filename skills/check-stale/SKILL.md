---
name: check-stale
description: >-
  Report stale-signoff from attested files and git history / upstream heads.
  Use after sign-gate or when a push may have dismissed an approval. Gate
  helper; stamp is that gate's decider. Reports; policy-gate enforces.
disable-model-invocation: true
---

# Check stale

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Report stale sign-off. Decision name: **stale-signoff**. Compare the attested head (the drop commit, which merges) and upstream-heads to files plus
git history.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

1. Gate id and attested decision (from `sign-gate` on the pull-request).
2. Current head.
3. Artifact files at contract paths and **git history** (commits since
   the attested head; **upstream** heads of parent gates).

## Outputs

A **stale-signoff** report: whether the signoff is current or stale, and
why (file digest drift, git history moved, upstream head changed). On
meta, also report, from the PRD manifests: **superseded pairs** — a live
`docs/prd/{id}.md` whose manifest `supersedes` names a PRD still in
`docs/prd/` (expected until the new PRD's prd gate; stale after it) — and
**cites-superseded** PRDs — a live PRD or candidate whose manifest
`adjacent` touches a PRD another initiative supersedes (`prayog lint prd`
reports it). The
person finds this as a report on the pull-request or a file they can
open — never a notice only another tool shows.

This skill does **not** merge and does **not** rewrite attestations.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Stamp

Write these fields on the report. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | check-stale |
| skill-version | 3.0.0-rc.9.2 |
| kind | initiative (or the recorded kind) |
| repo | the repository being checked |
| role | the gate's decider (`intent-decider` at prd; `design-decider`
at spec; `release-decider` at wave/release; `housekeeping-decider` at
closure). Helper default: intent-decider |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Read attestations and git history. Do not guess staleness. Parse the
   YAML `attestation:` block (`sign-gate` example) from the latest
   **non-dismissed Approve review body** or **pull-request comment**
   (`records.attestation.location`: `approve-review-body`, `pr-comment`).
   It counts only if nobody edited it after posting (`unedited`) and its
   author is an attester autonomy allows (`.github/prayog/policy.json`
   `gates.<gate>.attesters`: the decider team, or a listed agent where
   `autonomy.sign.<gate>.<kind>` is `agent`). Ignore any other block.
2. Name the gate, the attested head, the current head, and any drifted
   artifact-paths or upstream heads.
3. Report; do not block on your own. `policy-gate` counts an attestation
   only at the pull request's current head, so a stale sign-off already
   holds the gate. A stale sign-off is a stop
   (`prayog-skills/references/stop.md`): mention the gate's decider team,
   NEXT `/sign-gate <gate> <id>` at the new head. Check the `hold` label at
   the start and before applying a `*/stale` label.
4. When reporting stale, the `*/stale` labels only
   (`prd/stale`, `spec/stale`, `wave/stale`, `release/stale`,
   `rollout/stale`, `closure/stale`).
5. Same skill for a person and an agent.
6. Report superseded pairs on meta (warn; do not delete — deletion is
   `/sign-gate` at the new PRD's prd gate).

## How to run

**Person.** Open this `SKILL.md`. Find the latest counting attestation
(Approve body or pull-request comment; rule 1) and parse its YAML. Diff artifact files and git
history against attested head and upstream heads. Write the stale-signoff
report. Stamp. Stop.

**Agent.** Read this `SKILL.md` and do the same steps.
