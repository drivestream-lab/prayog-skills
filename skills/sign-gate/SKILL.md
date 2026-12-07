---
name: sign-gate
description: >-
  Write attested approval at a merge gate (prd, spec, wave, release,
  rollout, closure) onto the pull-request. Use whenever a v3 gate needs a
  sign. Gate helper; default role intent-decider. Reads REVIEWERS from the
  base branch (the integration branch).
disable-model-invocation: true
---

# Sign gate

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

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
5. **REVIEWERS from the base branch (the integration branch)**, never from the PR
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
is the 40-character SHA of the commit the decider approves — after the drop,
the one that merges; `facts-head` is the SHA the gate's facts were read at,
before the drop (§ Drop, then sign).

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
  item: INIT-1
  kind: initiative
  gate: spec
  repo: acme/payments
  pull-request: 12
  head: 0123456789abcdef0123456789abcdef01234567
  facts-head: fedcba9876543210fedcba9876543210fedcba98
  artifact-paths:
    - docs/spec/INIT-1/spec.md
    - docs/spec/INIT-1/manifest.yaml
  digests:
    docs/spec/INIT-1/spec.md: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
    docs/spec/INIT-1/manifest.yaml: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
  upstream-heads:
    - repo: acme/payments-meta
      pull-request: 4
      head: 89abcdef0123456789abcdef0123456789abcdef
  stamp:
    contract-version: "3"
    skill: sign-gate
    skill-version: <this skill's skill-version from § Stamp>
    kind: initiative
    repo: acme/payments
    role: design-decider
    lane: ops
    act: sign
    actor: the signer's GitHub login
    actor-type: human
    model: recorded-at-run-time
```

### Document standard at the gate

Refuse a document missing a required section, **naming the gap**:

- outline: problem, users, outcome, out-of-scope, success-measure, job,
  actors, non-goals
- prd: intent, requirements, journeys, constraints, open-questions, job,
  actors, non-goals. In the meta repo run `python3 prayog-skills/scripts/check.py prd {id}` and refuse
  on every finding. It runs the gate's validator from the workflow
  (`prd_gate.py`: the live PRD under `--gate prd`, so `assumption-open-at-gate`;
  the readiness report, `promote-without-readiness`, `unred-teamed-prd`;
  `questions.md`, `unanswered-blocking-question`; the other live PRDs,
  `cites-superseded-prd`; `unpromoted-prd` when the live PRD is missing) and
  the walk record (`readiness_lint --post-promote`: rows, red team, the PM's
  promote decision, answers folded into the live PRD), and prints the drop
  paths and accepted risks. Show the signer the result.
- spec: in the service repo run `python3 prayog-skills/scripts/check.py spec {id}` and refuse on every
  finding. It runs `spec_gate.py` (`spec_lint`, `tests_lint`, `review_lint`;
  `review-not-pass`, `adr-not-accepted`, `unanswered-blocking-question`,
  `missing-artifact`, and `stale-prd` when a meta clone is beside the repo)
  and the spec walk record. Without a clone, compare
  `docs/grounding/{id}/prd.md` with the PRD on meta's integration branch, read through
  the forge (`prayog-skills/references/forge-reads.md`; the meta repo is in
  the grounding's `prd_source`), and refuse `stale-prd` if they differ.

After spec is signed, the work-manifest is protected: changing it reopens
spec.

### Walk-time papers this sign must drop

Same PR as the Approve, only on the **touched** repo. Missing files are
ok (already gone). Do not add a purge skill.

| Gate | Delete if present |
|---|---|
| `prd` | Every `drop:` path `check.py prd {id}` prints (derived from `drop-at`; `prd_gate.py` refuses): `docs/readiness/{id}/`, a leftover `docs/prd/{id}/` or `docs/outline/{id}.md`, and — when the live PRD's manifest and frontmatter set `supersedes: INIT-…` — the superseded PRD (`superseded-prd`, from the contract's `superseded-drop-at`). **Keep** `docs/prd/{id}.md` until `closure`. |
| `spec` | Every `drop:` path `check.py spec {id}` prints (`drop-at: spec`; `spec_gate.py` refuses): the grounding folder, `docs/spec/{id}/questions.md` and `docs/spec/{id}/review.md`. **Keep** the spec, the work-manifest, the tests and the ADRs. |
| `wave` (last sign on this service) | fold `tests/acceptance/{id}/` into `tests/acceptance/{area}/`, then delete the `{id}` spec, work-manifest, test cases and `{id}` test dir. |
| `closure` on **meta** | `docs/prd/{id}.md` and leftover meta walk-time papers. |

### LEARN clerk (walk-time)

On `*/revised`, append `docs/records/{id}/learnings.yaml` if a human
comment or label exists. Refuse a LEARN row without `human-artifact`.
`skill` is the producer of the artifact, **not** `sign-gate` grading
itself. No questionnaire. Harvest later copies the row into
`skills/{producer}/evals/regression/`.

## Repair (`/sign-gate <gate> {id} --repair`)

Every step checks its upstream gate's receipt before it starts:
`python3 prayog-skills/scripts/receipt.py <gate> {id}` on the integration
branch of the repo the gate merged into (`prayog-skills/references/gate-script.md`
§ Receipts). A broken receipt stops the step. The stop names this repair. The
repair restores the receipt; it never edits history.

| Refusal | What happened | The repair pull request |
|---|---|---|
| `missing-receipt` | the change merged without the gate's attestation | re-sign the item's papers as they are on the integration branch |
| `bypassed-receipt` | it merged at a head the attestation does not sign (an admin bypass, or a push after the sign) | re-sign the merged head |
| `stale-receipt` | a signed path changed or went after the gate | revert the edit, or keep it and re-sign the new content |
| `undropped-papers` | a paper the gate drops is still on the tree | commit the drop |

1. Run `receipt.py <gate> {id}` and name each refusal to the decider team.
2. Branch from the integration branch as the gate's own pull request would
   (`gates.<gate>.merge.from`). Commit the fix: the revert or the drop. When
   nothing changes on the tree (a re-sign), make one empty commit,
   `repair: <gate> receipt for {id}`.
3. Open the pull request ready, with the title `repair: <gate> {id}`, and run
   this skill's sign on it as usual: `check.py <gate> {id}` must pass, then
   drop, then sign, and `attest.py` prints the attestation (§ NON-NEGOTIABLE 12).
   The gate's policy check guards the merge like any other signing of this gate.
4. After the merge, `receipt.py <gate> {id} --pr <repair PR>` must print
   `PASS`. Then resume the stopped step (fix-and-resume).

A repair is a full sign. The same decider rules, independence and autonomy
apply, and an author of the edit that broke the receipt does not sign its repair.

## Stamp

Write these fields inside the attestation `stamp`. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sign-gate |
| skill-version | 3.0.0-rc.8 |
| kind | initiative (or the recorded kind) |
| repo | the repository of this pull-request |
| role | the gate's decider (`intent-decider` at prd; `design-decider` at spec; `release-decider` at wave/release/rollout; `housekeeping-decider` at closure). Helper default: intent-decider |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | sign |
| actor | the signer's GitHub login |
| actor-type | human or agent (agent: an identity governance lists under `agents`) |
| model | recorded at run time for an agent; n/a for a person |

## NON-NEGOTIABLE

1. Write every attestation field. Do not skip digests or upstream-heads.
2. Read REVIEWERS from the integration branch, never from the PR under review.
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
9. At `prd`: `check.py prd {id}` (meta repo) must print `PASS`, and
   `walk_check.py prd {id}` must pass. The gate refuses
   `unpromoted-prd`, `unanswered-blocking-question`,
   `assumption-open-at-gate` (`prd_lint --gate prd`),
   `promote-without-readiness`, `unred-teamed-prd`, and
   `cites-superseded-prd` (another live PRD still touches the PRD being
   dropped; fix it first with `/write-prd revise-live`). Drop every `drop:`
   path in the same change, including the PRD named by `supersedes:`
   (`superseded-prd`).
10. At `spec`: `check.py spec {id}` (service repo) must print `PASS`, and
    `walk_check.py spec {id}` must pass. Drop every `drop:` path in
    the same change.
11. **Accepted risks are the second key.** When a loop was escalated and its
    owner accepted failing rows (`prayog-skills/references/escalation.md`),
    the gate script prints each as `ACCEPTED RISK`. Show every one to the
    decider before signing: signing accepts them; refusing sends the work
    back.
12. **Drop, then sign** — one approval per gate, never dismissed:
    (a) read the facts on the pull request's head H: `check.py <gate> {id}`;
    (b) commit every `drop:` path as the next commit of the same pull request
    (head H′); (c) re-check the facts at H: `check.py <gate> {id} --ref H`;
    (d) submit the attestation on **H′** with `facts-head: H` —
    `python3 prayog-skills/scripts/attest.py <gate> {id} --pr <number>
    --facts-ref H --signer <your login> --actor-type human|agent [--model <id>]`
    prints it with every digest computed. It refuses a draft, a head it cannot
    read, and a signer who is among the change's authors. A push after the
    approval dismisses it (stale reviews are dismissed), so nothing is pushed
    between the attestation and the merge. A later re-run reads the facts with
    `--ref <facts-head>`.
13. **Labels.** On signing, the gate's projection labels follow the
    attestation: add `{gate}/approved`, remove `{gate}/revised` and
    `{gate}/stale`.
14. **Then the board.** A gate whose workflow step carries
    `forge.sync_board` (`prd`, `spec`, `wave`, `closure`) ends with
    `/sync-board {id}` (github profile; Mandate writes tickets itself): the
    initiative ticket after `prd`, wave tickets after `spec`, derived states
    after `wave` and `closure`.

## How to run

**Person.** Open this `SKILL.md`. Confirm the document standard. Read
REVIEWERS from the integration branch. If the PR is a draft, stop. Compute digests of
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
