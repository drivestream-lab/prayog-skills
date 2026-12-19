---
name: sign-gate
description: >-
  Write attested approval at a gate (prd, spec, wave, integrate, release,
  rollout, closure, harness) onto the pull request: the decider team's
  approval, or an attestation by a person or an agent the programme's
  autonomy allows. Use whenever a v3 gate needs a sign, and for
  /sign-gate {gate} {id} --repair. Gate helper; the role is the gate's decider.
disable-model-invocation: true
---

# Sign gate

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Attested approval at a merge gate. Nobody writes digests by hand. Schema
name: **attestation**. Used at several gates; stamp.role is that gate's
decider (contract `gates.<gate>.decider`).

## Inputs

1. Gate id: `prd` | `spec` | `wave` | `integrate` | `release` | `rollout` |
   `closure` | `harness` (and advisory `outline`). The task gate has no
   decider: `policy-review` guards it, never an attestation.
2. Item id, its kind, repo, pull-request, head SHA.
3. Artifact paths this gate covers (contract paths).
4. Upstream heads (e.g. spec gate records the approved PRD head).
5. Who may sign: the gate's decider (§ Who signs) and the programme's
   `autonomy.sign.<gate>.<kind>` (governance; contract default `human`).

## Outputs

- **decision** → `pull-request`

Write an attestation (all `records.attestation` fields) as a fenced **YAML**
block, either in the body of a GitHub **Approve** review on the attested SHA
or in a **pull-request comment** (`records.attestation.location`:
`approve-review-body`, `pr-comment`; a Comment review's body does not
count). Top-level key: `attestation`. Extra
keys are closed. `gate` is the gate id (`prd`, `spec`, `wave`, `integrate`,
`release`, `rollout`, `closure`, `harness`) — not a label. `policy-gate`
counts it only when (`records.attestation.accept`): its author is a decider
of the gate (a member of `.github/prayog/policy.json`
`gates.<gate>.decider_team`, read live) or listed in its `attesters`, and
`autonomy.sign.<gate>.<kind>` allows them, its `gate` is the gate this pull request leads to, its `item`
is the item the head branch names, its `head` is the pull request's
current head, its author is not among the change's authors, nobody edited
it after posting, and its digests verify (below).
`pull-request` is the GitHub PR **number**. `repo` is `owner/name`. `head`
is the 40-character SHA of the commit the decider approves — after the drop,
the one that merges; `facts-head` is the SHA the gate's facts were read at,
before the drop (§ Drop, then sign).

Refuse if the pull request is still a **draft**. The PR must be
reviewable. This pin opens ready PRs; this skill does not convert a
draft. A hand-made draft is a failed sign.

Digests follow `records.attestation.digest` in the contract (repo-root
paths, UTF-8, `{path} {file-digest}` lines sorted, newline-joined, trailing
newline, SHA-256 hex; `digest-algorithm` names it). Map `digests` by
artifact-path. Use the contract's worked folder example as the shared test.

`upstream-heads` is a list of `{repo, pull-request, head}`. A spec gate
records the approved PRD in the meta repo that way. When the kind's path has
no prd gate, the spec grounded on the triaged intake issue instead
(`gates.spec.upstream_else: intake`), recorded as `{repo, issue}`
(`prayog attest --upstream owner/name#ISSUE`, the grounding's `intake_source`;
`prayog check spec` prints it). Empty list when the gate has no upstream.

A gate that signs artifacts (`gates.<gate>.signs` not empty: outline, prd,
spec, wave, integrate, spike-record) needs this attestation: `policy-gate`
verifies its digests at `facts-head` (`digest-algorithm`, the paths in
`artifact-paths`) and the receipt reads it. A gate that signs nothing
(`signs: []`: release, rollout, closure, harness) needs no attestation: a
decider's approval on the head, by someone who is not an author, is its sign
and its receipt (`prayog receipt` accepts it).

The attestation on the pull request is the record; there is no second copy
elsewhere. A person who signs by approving uses the Approve review body; an
agent identity (an App or a machine user) that cannot approve posts it as a
pull-request comment. `check-stale` and `prayog receipt` parse this same block.

### Example (spec gate)

```yaml
attestation:
  item: INIT-1
  kind: initiative
  gate: spec
  repo: <owner>/<service-repo>
  pull-request: 12
  head: 0123456789abcdef0123456789abcdef01234567
  facts-head: fedcba9876543210fedcba9876543210fedcba98
  digest-algorithm: sha256
  artifact-paths:
    - docs/spec/INIT-1/spec.md
    - docs/spec/INIT-1/manifest.yaml
  digests:
    docs/spec/INIT-1/spec.md: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
    docs/spec/INIT-1/manifest.yaml: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
  upstream-heads:
    - repo: <owner>/<meta-repo>
      pull-request: 4
      head: 89abcdef0123456789abcdef0123456789abcdef
  stamp:
    contract-version: "3"
    skill: sign-gate
    skill-version: <this skill's skill-version from § Stamp>
    kind: initiative
    repo: <owner>/<service-repo>
    role: design-decider
    lane: forge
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
  actors, non-goals. In the meta repo run `python3 prayog-skills/bin/prayog check prd {id}` and refuse
  on every finding. It runs the gate's validator from the workflow
  (`prayog gate prd`: the live PRD under `--gate prd`, so `assumption-open-at-gate`;
  the readiness report, `promote-without-readiness`, `unred-teamed-prd`;
  `questions.md`, `unanswered-blocking-question`; the other live PRDs,
  `cites-superseded-prd`; `unpromoted-prd` when the live PRD is missing) and
  the walk record (`prayog lint readiness --post-promote`: rows, red team, the PM's
  promote decision, answers folded into the live PRD), and prints the drop
  paths and accepted risks. Show the signer the result.
- spec: in the service repo run `python3 prayog-skills/bin/prayog check spec {id}` and refuse on every
  finding. It runs `prayog gate spec` (`prayog lint spec`, `prayog lint tests`, `prayog lint spec-review`;
  `review-not-pass`, `adr-not-accepted`, `unanswered-blocking-question`,
  `missing-artifact`, and `stale-prd` when a meta clone is beside the repo)
  and the spec walk record. The PRD checks apply only when the prd gate is on
  the item's kind path; a kind without it is checked on its intake snapshot
  (`ungrounded-intake`, `unmarked-intake`, `untriaged-intake`, `unquoted-req`
  in the walk). Without a clone, compare
  `docs/grounding/{id}/prd.md` with the PRD on meta's integration branch, read through
  the forge (`prayog-skills/references/forge-reads.md`; the meta repo is in
  the grounding's `prd_source`), and refuse `stale-prd` if they differ.

- wave (only when the repo's `wave_signoff` is `gate`): in the service repo
  run `python3 prayog-skills/bin/prayog check wave {id}` on the closeout pull
  request and refuse on every finding. It runs the walk (`prayog lint closeout` on
  the wave's closeout: `untraced-req`, `unmerged-task`, `unverified-task`,
  `open-escalation`, …) and `prayog gate wave` (`missing-closeout` for an earlier
  wave, `shortcut-closeout`, `wave-signoff-not-gate`, `undropped-papers`).
  With `wave_signoff: label` the wave closes on `wave/accepted` on the wave
  ticket (the accept act), with `none` on the required checks: nothing to sign.
- integrate: in the service repo run `python3 prayog-skills/bin/prayog check integrate {id}`
  on the integrate pull request (the integrate branch `{kind}/{id}-integrate`,
  cut from the tip of `feature/{id}`, → the integration branch; on a shortcut,
  the task pull request, whose task gate `prayog gate task` still checks after the
  drop: it reads the task record at the facts-head) and refuse on every finding. It runs
  `prayog gate integrate`: the branch checks (`feature-head`: the pull request is
  from `feature/{id}` itself, which never merges into the integration branch;
  `integrate-behind`: the integrate branch must contain the integration branch
  — merge it into the integrate branch and re-run; `feature-not-contained`:
  the integrate branch must contain the tip of `feature/{id}`, the contract's
  `gates.integrate.contains` rule `feature-tip-contained`), every wave of the
  work-manifest with its closeout (`missing-closeout`), every closeout clean
  (`closeout-lint`), and the upstream receipt's papers (`undropped-papers`).
  The drop and any merge of the integration branch are commits on the
  integrate branch, by its opener or its agent (never the signer):
  `feature/{id}` takes task and closeout pull requests only. After the merge,
  delete `feature/{id}` (the integrate branch is deleted on merge; prayog check's
  Next names it).
  Run `prayog receipt spec {id}` too (the spec gate's attestation and digests on
  the forge) and, when the repo's `wave_signoff` is `gate`, `prayog receipt wave {id}`
  (under none or label it prints `N/A` and exits 0: there is no wave gate),
  **before the drop commit** (on the integrate branch's pre-drop commit, the
  facts-head: `git switch --detach <facts-head>`). On the drop head the spec
  papers are gone and no integrate receipt holds until this pull request
  merges, so it refuses `stale-receipt … the integrate gate drops it by
  design`; after the merge it passes again.

After spec is signed, the work-manifest is protected: changing it reopens
spec (a `spec-change` question; the spec pull request shows `spec/stale`).

### Walk-time papers this sign must drop

Same PR as the Approve, only on the **touched** repo. Missing files are
ok (already gone). Do not add a purge skill.

| Gate | Delete if present |
|---|---|
| `prd` | Every `drop:` path `prayog check prd {id}` prints (derived from `drop-at`; `prayog gate prd` refuses): `docs/readiness/{id}/`, a leftover `docs/prd/{id}/` or `docs/outline/{id}.md`, and — when the live PRD's manifest and frontmatter set `supersedes: {other-id}` — the superseded PRD (`superseded-prd`, from the contract's `superseded-drop-at`). **Keep** `docs/prd/{id}.md` until `closure`. |
| `spec` | Every `drop:` path `prayog check spec {id}` prints (`drop-at: spec`; `prayog gate spec` refuses): the grounding folder, `docs/spec/{id}/questions.md` and `docs/spec/{id}/review.md`. **Keep** the spec, the work-manifest, the tests and the ADRs. |
| `wave` | nothing: the closeout stays on the feature branch until integrate. |
| `integrate` | On the integrate branch `{kind}/{id}-integrate`: every `drop:` path `prayog check integrate {id}` prints (`drop-at: integrate`): first fold `tests/acceptance/{id}/` into `tests/acceptance/{area}/` (`python3 prayog-skills/bin/prayog fold {id}`; the area is the work-manifest's `area`; a case-id test file takes the item id in its name, and a file the area already has with other content refuses `fold-conflict`), then delete `docs/spec/{id}/` (spec, work-manifest, test cases, task records, closeouts) and `tests/acceptance/{id}/`. The attestation digests the closeouts at `facts-head`, before the drop. |
| `closure` on **meta** | `docs/prd/{id}.md` and leftover meta walk-time papers. The pull request's opener also moves the item's claims in `docs/contracts/ledger.yaml` from `claims:` to `released:`, each with its `published` record; the signer never commits it (`prayog gate closure` refuses `unreleased-claim`, `unpublished-release`). |

### LEARN clerk (walk-time)

On `*/revised`, when a human comment or label exists, write one LEARN row
(`records.learning`) as a fenced `yaml` block with the top key `learnings:`
in the body of your revise review (or a pull-request comment) — never
inside the `attestation` block (its keys are closed). **The signer never
commits it:** a commit makes the signer an author of the change, and an
author cannot sign (independence). The pull request's opener (or its agent)
appends the row to `docs/records/{id}/learnings.yaml` in the next commit of
the same pull request — the revision or the drop commit (§ NON-NEGOTIABLE
11). In the build lane the rows land in the closeout's `learnings` instead
(`/close-wave` copies them). Refuse a LEARN row without `human-artifact`
(the review's URL). `skill` is the producer of the artifact, **not**
`sign-gate` grading itself. No questionnaire. `/review-learnings` later
clusters the rows into a change to the producer skill.

## Repair (`/sign-gate <gate> {id} --repair`)

Every step checks its upstream gate's receipt before it starts:
`python3 prayog-skills/bin/prayog receipt <gate> {id}` on the integration
branch of the repo the gate merged into (`prayog-skills/references/gate-script.md`
§ Receipts). A broken receipt stops the step. The stop names this repair. The
repair restores the receipt; it never edits history.

| Refusal | What happened | The repair pull request |
|---|---|---|
| `missing-receipt` | the change merged without the gate's attestation (a gate that signs nothing: without a decider's approval on the merged head) | re-sign the item's papers as they are on the integration branch |
| `bypassed-receipt` | it merged at a head the attestation does not sign (an admin bypass, or a push after the sign) | re-sign the merged head |
| `stale-receipt` | a signed path changed or went after the gate | revert the edit, or keep it and re-sign the new content |
| `undropped-papers` | a paper the gate drops is still on the tree | commit the drop |

1. Run `prayog receipt <gate> {id}` and name each refusal to the decider team.
2. Branch from the integration branch as the gate's own pull request would
   (`gates.<gate>.merge.from`). The opener (or its agent), never the signer,
   commits the fix: the revert or the drop. When nothing changes on the tree
   (a re-sign), make one empty commit,
   `repair: <gate> receipt for {id}`.
3. Open the pull request ready, with the title `repair: <gate> {id}`, and run
   this skill's sign on it as usual: `prayog check <gate> {id}` must pass, then
   drop, then sign, and `prayog attest` prints the attestation (§ NON-NEGOTIABLE 11).
   The gate's policy check guards the merge like any other signing of this gate.
4. After the merge, `prayog receipt <gate> {id}` must print `PASS`: the latest
   merged repair pull request for the gate and item supersedes the original.
   Then resume the stopped step (fix-and-resume).

A repair is a full sign. The same decider rules, independence and autonomy
apply, and an author of the edit that broke the receipt does not sign its repair.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Stamp

Write these fields inside the attestation `stamp`. `skill` is this skill.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sign-gate |
| skill-version | 3.0.0-rc.9.2 |
| kind | initiative (or the recorded kind) |
| repo | the repository of this pull-request |
| role | the gate's decider (§ Who signs: `intent-decider` at prd; `design-decider` at spec and wave; the kind's integrate decider at integrate; `release-decider` at release/rollout; `housekeeping-decider` at closure and harness). Helper default: intent-decider |
| lane | forge (from `delivery-contract.yaml` lanes) |
| act | sign |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write every attestation field. Do not skip digests or upstream-heads.
2. Who may sign comes from `.github/prayog/policy.json` on the integration branch (the gate's
   deciders, autonomy, independence), never from the pull request under review.
3. Distinct decider: the signer **must** not be an author of the change (the
   pull request's opener or any commit author; `independence`). Refuse
   `author-is-decider` and stop; `prayog attest` refuses it too. Never refuse a
   signer for their persona: only the decider team, autonomy and
   independence decide who may sign (§ Who signs).
4. Refuse a draft pull request. The PR must already be reviewable.
5. Post the YAML as the Approve review body on the attested SHA, or as a
   pull-request comment (an agent identity that cannot approve). Never edit
   it after posting: an edited attestation does not count (`unedited`).
6. On pass, the gate labels only
   (`prd/approved`, `spec/approved`, `wave/approved`, `integrate/approved`,
   `release/approved`, `rollout/approved`, `closure/approved`). On revise: `*/revised`. Never
   invent extra label vocabularies.
7. Same skill for a person and an agent.
8. At `prd`: `prayog check prd {id}` (meta repo) must print `PASS` (it
   checks the walk to the gate too). The gate refuses
   `unpromoted-prd`, `unanswered-blocking-question`,
   `assumption-open-at-gate` (`prayog lint prd --gate prd`),
   `promote-without-readiness`, `unred-teamed-prd`, `bad-supersedes`
   (`supersedes:` names no PRD under `docs/prd/`), and
   `cites-superseded-prd` (another live PRD still touches the PRD being
   dropped, unless it is a revision of the same item; its PM re-triages it first). Drop every `drop:`
   path in the same change, including the PRD named by `supersedes:`
   (`superseded-prd`).
9. At `spec`: `prayog check spec {id}` (service repo) must print `PASS` (it
    checks the walk to the gate too). Drop every `drop:` path in
    the same change.
10. **Accepted risks are the second key.** When a loop was escalated and its
    owner accepted failing rows (`prayog-skills/references/escalation.md`),
    the gate script prints each as `ACCEPTED RISK`. Show every one to the
    decider before signing: signing accepts them; refusing sends the work
    back.
11a. **Refuse a version, or stop the item — two different acts.** A decider
    who will not sign *this version* refuses it:
    `python3 prayog-skills/bin/prayog send-back <gate> {id} --at gate --reason
    "<why>" --finding "<row: what fails>"…` (plus the instance), committed on
    the pull request's branch. The work goes back to the producer (the
    gate's `revise` outcome), then the review runs again, then the gate; the
    record is walk-time and this gate drops it when it passes. A gate refuses
    at most `gate_rounds` times (the lock's `gate_rounds`); the next refusal
    is refused by the script, which names the gate's `escalation` kind: its
    owner decides as `prayog-skills/references/escalation.md` § The gate's cap
    (`gate_rounds`) defines.
    `failed` — stopping the item — is § Stop, never a refusal.
11. **Drop, then sign** — one approval per gate, never dismissed:
    (a) read the facts on the pull request's head H: `prayog check <gate> {id}`;
    (b) the pull request's opener or its agent — **never the signer** — commits
    every `drop:` path as the next commit of the same pull request (head H′) —
    policy-gate refuses while any `drop:` path (policy.json
    `gates.<gate>.drops`) is still at the head (`undropped-papers`), so the
    drop is never skipped; a signer who commits the drop becomes an author and cannot sign
    (independence) — the same holds for every earlier commit of the pull
    request (the spec's `review.md` included: the opener commits it); (c) re-check the facts at H: `prayog check <gate> {id} --ref H`
    (its Next then reads "sign on HEAD");
    (d) submit the attestation on **H′** with `facts-head: H` —
    `python3 prayog-skills/bin/prayog attest <gate> {id} --pr <number>
    --facts-ref H --signer <your login> --actor-type human|agent [--model <id>]`
    prints it with every digest computed. It refuses while a paper the gate
    drops is still at the head (`papers not dropped`, as policy-gate), a draft,
    a head it cannot read, a signer who is among the change's authors, and a signer policy-gate
    would not accept (not in the gate's decider team nor its attesters,
    an `--actor-type` that does not match the governance agents list, or an
    agent where `autonomy.sign.<gate>.<kind>` is human); the refusal names
    who may sign. A push after the
    approval dismisses it (stale reviews are dismissed), so nothing is pushed
    between the attestation and the merge. A later re-run reads the facts with
    `--ref <facts-head>`.
12. **Labels.** On signing, the gate's projection labels follow the
    attestation: add `{gate}/approved`, remove `{gate}/revised` and
    `{gate}/stale`.
13. **Then the board.** A gate whose workflow step carries
    `forge.sync_board` ends with `/sync-board {id}`, which writes the tickets
    for every programme (board v2): the item ticket (it adopts the intake
    issue) after `prd`; the wave and task sub-issues (`{id}/{repo}/W{wave}`,
    `{id}/{repo}/{task}`) after `spec`; their derived states after `task`,
    `wave`, `integrate` and `closure`.
14. **At `wave` and `integrate`:** `prayog check wave {id}` / `prayog check integrate {id}`
    must print `PASS`. Sign `wave` only when the repo's `wave_signoff` is
    `gate`. Sign `integrate` only on the integrate branch `{kind}/{id}-integrate`
    (or a shortcut task branch), on a head that contains the integration
    branch (drift guard) and the tip of `feature/{id}`, with every wave's
    closeout present and clean.

## How to run

**Person.** Open this `SKILL.md`. Confirm the document standard. If the PR is a draft, stop. Run
`prayog attest` (digests of artifact-paths from the contract digest rule).
Submit an Approve review whose body is the YAML attestation, on the attested
SHA, with Stamp. Stop.

**Agent.** Read this `SKILL.md` and do the same steps. Do not ask anyone
to paste digests by hand.

## Who signs

Each gate's decider is the contract's (`gates.<gate>.decider`; the integrate
gate's may be overridden per kind, `kind_flows.<kind>.integrate_decider`),
bound to a team in governance. `.github/prayog/policy.json` names the
team (`gates.<gate>.decider_team`), never its people: they are added to the
team by hand in the forge, and the policy checks and `prayog attest` read its
members live. When a team cannot be read (the session lacks `read:org`),
`prayog attest` refuses and names the fix; never sign around it.

`autonomy.sign.<gate>.<kind>` (governance; default `human` everywhere) says
who of that team may sign:

- `human`: a person of the decider team approves the pull request (`policy-gate`
  accepts the approval) and posts the attestation in the Approve body, signing
  with `prayog attest … --signer <login> --actor-type human`.
- `agent`: a person as above, **or** an agent identity governance lists under
  `agents` posts the attestation (`--signer <agent login> --actor-type agent
  --model <model id>`). An unlisted bot counts as a person and is not allowed
  where only an agent rule would admit it.

An agent attestation where autonomy says `human` does not pass `policy-gate`:
stop (§ Stop) and mention the decider team. The stamp records the act (`sign`),
the actor, its type and, for an agent, the model.

## Stop

Follow `prayog-skills/references/stop.md`. A refusal is a stop, never silence. Post a comment on the pull request with
each finding and its fix, mentioning the decider team's handle from governance
(the integrate gate's: the kind's integrate decider). Write the stop record in
that comment as a fenced `yaml` block with the `records.stop` fields (`item`,
`step: <gate>`, `finding`, `next`, `mention`, `actor`, `actor-type`, `at`,
`status: open`); the board shows the item `blocked`. End with one `Next:`
line. Check the `hold` label at the start and before posting the attestation:
a held item is not signed. Fix-and-resume: once the finding is fixed
(a push, a merged dependency, an answer), re-run the sign from § Drop, then sign.