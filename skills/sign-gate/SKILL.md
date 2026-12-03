---
name: sign-gate
description: >-
  Write attested approval at a merge gate (prd, spec, wave, release,
  rollout, closure) onto the pull-request. Use whenever a v3 gate needs a
  sign. Gate helper; default role intent-decider. Reads REVIEWERS from the
  base branch (develop).
disable-model-invocation: true
---

# Sign gate

## Job

Attested approval at a merge gate. Nobody writes digests by hand. Schema
name: **attestation**. Used at several gates; stamp.role is that gate's
decider. Golden / helper default role: **intent-decider**.

## Inputs

1. Gate id: `prd` | `spec` | `wave` | `release` | `rollout` | `closure`
   (and advisory `outline`).
2. Initiative, repo, pull-request, head SHA.
3. Artifact paths this gate covers (contract paths).
4. Upstream heads (e.g. spec gate records the approved PRD head).
5. **REVIEWERS from the base branch (`develop`)**, never from the PR
   under review. Blocking vs advisory. Consume generated CODEOWNERS; do
   not author REVIEWERS or CODEOWNERS.
6. Enforcement profile — `mandate` or `github`.

## Outputs

- **decision** → `pull-request`

Write an attestation (all `records.attestation` fields) as a **YAML** block
in the body of a GitHub **Approve** review on the attested SHA. Top-level
key: `attestation`. Extra keys are closed. `gate` is the merge-gate id
(`prd`, `spec`, `wave`, `release`, `rollout`, `closure`) — not a label.
`pull-request` is the GitHub PR **number**. `repo` is `owner/name`. `head`
is a 40-character commit SHA.

Refuse if the pull request is still a **draft**. The PR must be
reviewable. This pin opens ready PRs; this skill does not convert a
draft. A hand-made draft is a failed sign.

Digests follow `records.attestation.digest` in the contract (repo-root
paths, UTF-8, `{path} {file-digest}` lines sorted, newline-joined, trailing
newline, SHA-256 hex). Map `digests` by artifact-path. Use the contract's
worked folder example as the shared test.

`upstream-heads` is a list of `{repo, pull-request, head}`. A spec gate
records the approved PRD in the meta repo that way. Empty list when the
gate has no upstream.

Do not invent a Mandate-only copy of the attestation as the only record.
The Approve review body is the record. Do not use a pull-request comment
as the attestation. `check-stale` parses this same block from the latest
non-dismissed Approve.

### Example (spec gate)

```yaml
attestation:
  initiative: INIT-1
  gate: spec
  repo: drivestream-lab/payments
  pull-request: 12
  head: 0123456789abcdef0123456789abcdef01234567
  artifact-paths:
    - docs/spec/INIT-1/spec.md
    - docs/spec/INIT-1/manifest.yaml
  digests:
    docs/spec/INIT-1/spec.md: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
    docs/spec/INIT-1/manifest.yaml: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
  upstream-heads:
    - repo: drivestream-lab/payments-meta
      pull-request: 4
      head: 89abcdef0123456789abcdef0123456789abcdef
  stamp:
    contract-version: "3"
    skill: sign-gate
    skill-version: 3.0.0-rc.1
    profile: github
    kind: initiative
    repo: drivestream-lab/payments
    role: design-decider
    model: recorded-at-run-time
```

### Document standard at the gate

Refuse a document missing a required section, **naming the gap**:

- outline: problem, users, outcome, out-of-scope, success-measure, job,
  actors, non-goals
- prd: intent, requirements, journeys, constraints, open-questions, job,
  actors, non-goals. Refuse if live `docs/prd/{id}.md` is missing
  (unpromoted candidates only). Refuse if `docs/readiness/{id}/questions.md`
  has `blocks: true` and empty `answer`. Refuse `unred-teamed-prd` if
  the readiness report scored only one candidate and has no
  `red-team: skip`. Run `prayog-skills/scripts/prd_lint.py --gate prd
  docs/prd/{id}.md` when it is on the path and refuse on any finding;
  in particular refuse `assumption-open-at-gate` while an
  evidence-`none` assumption due by promote or by the prd gate is still
  `open`.
- spec: behaviour, interfaces, data, acceptance-tests, waves.
  Refuse `ungrounded-prd` if `docs/grounding/{id}/report.md` is missing
  on this service (or verdict is not **in** with blocking answers filled).
- work-manifest: refuse a task without exit-criteria or proof

After spec is signed, the work-manifest is protected: changing it reopens
spec.

### Walk-time papers this sign must drop

Same PR as the Approve, only on the **touched** repo. Missing files are
ok (already gone). Do not add a purge skill.

| Gate | Delete if present |
|---|---|
| `prd` | `docs/readiness/{id}/` (answers already in the PRD). Leftover `docs/prd/{id}/` candidate folder if still present. If `docs/prd/{id}.md` sets `supersedes: INIT-…`, delete `docs/prd/INIT-….md` (the superseded PRD, `superseded-prd`) and name it in the attestation `artifact-paths`. **Keep** `docs/prd/{id}.md` until `closure`. |
| `spec` | `docs/grounding/{id}/` (`drop-at: spec-gate`). |
| `wave` (last sign on this service) | fold `tests/acceptance/{id}/` into `tests/acceptance/{area}/`, then delete `{id}` spec, manifest, and `{id}` test dir (slice 2). |
| `closure` on **meta** | `docs/prd/{id}.md` and leftover meta walk-time papers. |

### LEARN clerk (walk-time)

On `*/revised`, append `docs/records/{id}/learnings.yaml` if a human
comment or label exists. Refuse a LEARN row without `human-artifact`.
`skill` is the producer of the artifact, **not** `sign-gate` grading
itself. No questionnaire. Harvest later copies the row into
`skills/{producer}/evals/regression/`.

## Stamp

Write these fields inside the attestation `stamp`. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sign-gate |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the repository of this pull-request |
| role | the gate's decider (`intent-decider` at prd; `design-decider` at spec; `release-decider` at wave/release/rollout; `housekeeping-decider` at closure). Helper default: intent-decider |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Write every attestation field. Do not skip digests or upstream-heads.
2. Read REVIEWERS from `develop`, never from the PR under review.
3. Distinct decider: under `profile: mandate`, the author of the change
   **must** not be the decider. Refuse `author-is-decider` and stop. Under
   `profile: github`, prefer a distinct decider.
4. Refuse a draft pull request. The PR must already be reviewable.
5. Post the YAML as the Approve review body on the attested SHA. Do not
   treat a pull-request comment as the attestation.
6. Do not apply v2 labels. On pass, v3 gate labels only
   (`prd/approved`, `spec/approved`, `wave/approved`, `release/approved`,
   `rollout/approved`, `closure/approved`). On revise: `*/revised`. Never
   invent extra label vocabularies.
7. Do not author REVIEWERS or CODEOWNERS.
8. Same skill for a person and an agent.
9. At `prd`: refuse `unpromoted-prd` if `docs/prd/{id}.md` is missing.
   Refuse `unanswered-blocking-question` if a question has `blocks: true`
   and empty `answer`. Refuse `assumption-open-at-gate` (lint `--gate
   prd`). With `supersedes:`, drop the superseded PRD in the same change
   (`superseded-prd`). Before dropping it, run `prd_lint.py` on every other
   live `docs/prd/*.md`; refuse `cites-superseded-prd` while another live
   PRD still builds on the PRD being dropped (fix it first with
   `/write-prd revise-live`).

## How to run

**Person.** Open this `SKILL.md`. Confirm the document standard. Read
REVIEWERS from `develop`. If the PR is a draft, stop. Compute digests of
artifact-paths from the contract digest rule. Submit an Approve review
whose body is the YAML attestation, on the attested SHA, with Stamp. Stop.

**Agent.** Read this `SKILL.md` and do the same steps. Do not ask anyone
to paste digests by hand.

## Enforcement profiles

Works in both `mandate` and `github`. Same attestation shape.

- `mandate`: required check mandate/gate-decision; REVIEWERS enforced in
  full (blocking, advisory, thresholds).
- `github`: no Mandate; GitHub required approvals, generated CODEOWNERS,
  dismiss stale approvals. Thresholds, enforced staleness, recorded-no
  blocking, blind calls, earned autonomy, and the bypass sweep are
  unavailable. Switching profile is a recorded decision.

Do not invent a Mandate-only-only copy of the attestation.
