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
in a **pull-request comment**. Top-level key: `attestation`. Extra keys are
closed. `gate` is the merge-gate id (`prd`, `spec`, `wave`, `release`,
`rollout`, `closure`) — not a label. `pull-request` is the GitHub PR
**number**. `repo` is `owner/name`. `head` is a 40-character commit SHA.

Digests: SHA-256, lowercase hex. A file digest is SHA-256 of the file
bytes. A directory digest is SHA-256 of newline-joined `path + " " +
file-digest` lines, paths sorted. Map `digests` by artifact-path.

`upstream-heads` is a list of `{repo, pull-request, head}`. A spec gate
records the approved PRD in the meta repo that way. Empty list when the
gate has no upstream.

Do not invent a Mandate-only copy of the attestation as the only record.
The pull request comment is the record. `check-stale` parses this same
block.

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
  actors, non-goals
- spec: behaviour, interfaces, data, acceptance-tests, waves
- work-manifest: refuse a task without exit-criteria or proof

After spec is signed, the work-manifest is protected: changing it reopens
spec.

## Stamp

Write these fields inside the attestation `stamp`. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sign-gate |
| skill-version | 3.0.0-rc.1 |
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
4. Do not apply v2 labels. On pass, v3 gate labels only
   (`prd/approved`, `spec/approved`, `wave/approved`, `release/approved`,
   `rollout/approved`, `closure/approved`). On revise: `*/revised`. Never
   invent extra label vocabularies.
5. Do not author REVIEWERS or CODEOWNERS.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Confirm the document standard. Read
REVIEWERS from `develop`. Compute digests of artifact-paths. Post the
YAML attestation comment on the pull-request with Stamp. Stop.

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
