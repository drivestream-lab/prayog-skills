---
name: write-prd
description: >-
  Write a PRD candidate at docs/prd/{id}/{n}.md (n=1..4) by challenging the
  brief. Fold answered questions into the latest n (revise). Promote a named
  candidate to docs/prd/{id}.md when the PM chooses. Use after write-outline;
  run-readiness evaluates. Revise-live folds PE grounding answers into
  the promoted PRD. Do not write the live PRD on the first run.
disable-model-invocation: true
---

# Write PRD

## Job

Write the PRD by challenging the brief. Expanding outline headings is a
failed run. Schema name: **prd**.

`{n}` is a **rival product shape**, not a revision number. Answers fold
into the latest `n`. Do not burn `n+1` to hold the same product plus
the answers. `n-max` stays 4. Never emit `{n}>4`.

Three modes:

1. **Draft** — next free `docs/prd/{id}/{n}.md` (`n` is 1..4). Use for
   `n=1`, or for `n+1` when `/run-readiness` named a **different product
   shape** (red-team rival) and `n < 4`. Never overwrite an **earlier**
   `n`. Never write `docs/prd/{id}.md` in this mode. **A candidate is
   self-contained:** never cite another candidate ("as candidate 1",
   "same as n=1"); copy the text. Only one candidate survives promote.
   `cross-candidate-reference` is a failed run.
2. **Revise** — default after `/run-readiness` when blocking `answer`
   rows are filled. Fold those answers into the **latest**
   `docs/prd/{id}/{n}.md` only. Allowed at `n=4`. Do not open `{n+1}`
   to fold. Refuse `unanswered-blocking-question` if any `blocks: true`
   row has an empty `answer`. **Closing an `OQ-*`:** remove its row and
   replace **every** citation of it (requirements, journeys,
   negative-paths, contracts, nfr) with the new `REQ-*` or `D-*` that
   answers it. A closed id left anywhere is `dangling-id`.
3. **Promote** — only after `/run-readiness` and the PM (human or agent)
   **names** `n`. Refuse `unred-teamed-prd` if there is only one
   candidate and the readiness report has no `red-team: skip`. Copy that
   file to `docs/prd/{id}.md`, then apply every answered blocking
   question into the live PRD so it is not stale vs `questions.md`.
   Before the readiness folder can drop, fold into the live PRD:
   the red-team assumption into `assumptions`, and the red-team verdict,
   the readiness recommendation, the PM's named `n` and **why** into
   `decisions`. Refuse `unrecorded-promote` without the PM's why.
   Delete `docs/prd/{id}/` in the same change (`drop-at: promote`). Emit
   `handoff.forge` for `/commit-workspace` then `/open-draft-pr`. Do not
   open the PR here. Do not write `pr-body.md`.
4. **Revise-live** — after promote, when `/ground-prd` on a service
   raised blocking WHAT questions and the PM answered them. Fold those
   answers into `docs/prd/{id}.md`. Do not open `{n+1}`. Do not delete
   the live PRD. Emit the same forge baton as promote.

If the live PRD already exists and this is **not** revise-live, do
**not** rewrite it. Emit the same baton so a human can re-run forge
without a second promote. Revise-live is the exception.

`n=1` may run with no question log. For **revise**, for draft `n>1`,
and for promote: refuse `unanswered-blocking-question` if
`docs/readiness/{id}/questions.md` has `blocks: true` and empty
`answer`. The PM fills those answers **after** `/run-readiness` and
**before** this skill runs again. Revise from the answers, not from
the readiness recommendation alone.

`/run-readiness` scores and recommends. This skill does not score. This
skill does not pick the winner. This skill does not invent answers.

## Inputs

1. Initiative id (`{id}`).
2. Outline at `docs/outline/{id}.md` (context on `n=1`; challenge it).
3. Prior candidates under `docs/prd/{id}/` and the latest readiness
   report (required for revise and for `n>1` — eval named the gaps).
4. For revise, draft `n>1`, and promote: `docs/readiness/{id}/questions.md`
   with every `blocks: true` row answered. Refuse
   `unanswered-blocking-question` otherwise. Do not write `n+1` in the
   same turn as `/run-readiness`.
5. For promote: the PM's named `n` (may differ from the readiness recommendation).
6. For revise-live: `docs/grounding/{id}/questions.md` on the service
   that raised the questions (or the same rows on the meta PRD PR
   comment), every `blocks: true` row answered.
7. Enforcement profile — `mandate` or `github`.

## Outputs

- **prd-candidate** → `docs/prd/{id}/{n}.md` (`n-max: 4`)
- **prd** (promote only) → `docs/prd/{id}.md`

Do **not** write `pr-body.md`. The GitHub PR description is
evidence-off-tree. `/open-draft-pr` composes it from the live PRD
(`body-from`).

### Forge baton (promote / live present)

Do not commit, push, or open a PR. Emit this in chat (`sdd-delivery/v3`):

```yaml
handoff:
  contract: sdd-delivery/v3
  stage: write-prd
  outcome: pass
  artifact:
    path: docs/prd/{id}.md
  next_candidates:
    - prd-pr-action
  human_checkpoint: true
  external_action: true
  forge:
    action: open_draft_pr
    draft: false
    apply_labels: [prd/revised]
    title: "prd: {id}"
    body-from: docs/prd/{id}.md
    includable:
      - docs/prd/{id}.md
      - docs/readiness/{id}/report.md
      - docs/readiness/{id}/questions.md
```

`/commit-workspace` may stage **only** `includable`. Harness, pin,
submodule, and `AGENTS.md` stay unstaged. If `pr-body.md` is already in
the tree, do not add it; `/sign-gate` prd deletes the readiness folder.

On first draft (`n=1`), delete walk-time `docs/outline/{id}.md` in the
same change (`drop-at: write-prd`). **Carry before you delete:** `why-now`,
`success-measure`, the kill assumption (into `assumptions`), shapes
considered (into `job`), `adjacent` PRD lines (into `non-goals` and
`decisions`), and the `challenge` table (into the `decisions` challenge
table). Dropping outline content that has no PRD home is
`outline-content-lost` — a failed run.

### Required sections

Removing any section fails the standard **with the section named**.

**Full schema:** [references/prd-schema.md](references/prd-schema.md) — ids
(`CAP-{nn}`, `REQ-{nn}`, `J-{nn}`, `CTR-{nn}`, `OQ-{nn}`, `A-{nn}`, `D-{nn}`),
section order, and when each section fails. Depth sections (all required;
N/A with why is allowed): `why-now`, `success-measure`, `capabilities`,
`negative-paths`, `contracts`, `nfr`, `assumptions`, `decisions`, `seams`.
Small initiatives (one repo, no new boundary, no new stored or sent data, no
reversed adjacent line) may use the schema's **compact form**
(`form: compact`): every heading stays; N/A areas share one line of why.

**#50 standard:** `intent`, `requirements`, `journeys`, `constraints`,
`open-questions`.

**Golden sections (and schema prd):** `job`, `actors`, `non-goals`.

**Structure (handover bar, scored by `/run-readiness`):** capabilities,
observable requirements (condition + result), journeys, negative paths
or explicit N/A, seams (repo/actor), WHAT not HOW. Silent "None" on
open-questions when spec would guess a visitor-visible product outcome
is a failed draft.

Include both heading sets. Overlapping meaning (do not drop either name):

| Golden | #50 | Treat as |
|---|---|---|
| job | intent | job-to-be-done / why this PRD exists |
| actors | (restated under journeys) | who can act |
| non-goals | constraints | load-bearing exclusions and limits |

## Stamp

Write these fields on each candidate and on the live PRD. `skill` is this
skill. `contract-version` is 3. Candidates also stamp `candidate: {n}`.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-prd |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | a contract kind (`initiative` on this walk). Never `feature`. |
| repo | `owner/name` of the meta repo |
| role | product-manager |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Draft and revise write `docs/prd/{id}/{n}.md` only. Promote writes
   `docs/prd/{id}.md` and deletes `docs/prd/{id}/`. Do not write the spec
   or tests.
2. Never overwrite an **earlier** `{n}`. Revise overwrites **latest**
   `{n}` only, to fold answers. Never emit `{n}>4`.
3. Do not write the live path until the PM names `n`.
4. Include every required section, including the schema depth sections.
   Name any gap. WHAT not HOW: a control or layout from the brief goes to
   `decisions`, not REQ text.
4a. Mint ids per the schema. Every REQ cites a CAP; every cited `J-*` is
    defined in `journeys`. Never renumber after promote.
4b. Carry outline content before deleting the outline
    (`outline-content-lost`). On promote, record the red-team and the PM's
    choice and why in `decisions` (`unrecorded-promote`).
4c. Refuse `dangling-id` (a cited id that is not defined, including a
    closed `OQ-*`) and `cross-candidate-reference` (a candidate citing
    another). `decisions.source` names the stage and the question's
    title, never a bare `Q{n}`: the readiness log drops at the prd gate.
4d. Before handing off, run `python prayog-skills/scripts/prd_lint.py <file>`
    (or `scripts/prd_lint.py` inside the skills repo) when it is on the path,
    and fix every finding. Among them: `success-is-output` (count what the
    actor does, not what the system did), `kill-assumption-after-gate` (a
    checkable kill fact is confirmed by the prd gate or names a spike),
    `brief-only-why` (the brief is not a reason), `reinterpreted-adjacent`
    (a "read as" on another PRD's line needs its owner's confirmation),
    `summary-too-long` (≤10 lines). Resolve a `WARN cites-superseded-prd`
    in `non-goals`: name the superseding initiative and what happens if it
    lands first.
4e. On promote: the why gives a reason (`promote-why-empty`); if the PM
    chose a different `n` than readiness recommended, the why answers
    readiness's numbered reasons (`override-unanswered`). Every
    evidence-`none` assumption due by promote is `confirmed` or
    `overridden: <why>` before the live PRD is written
    (`assumption-open-at-gate`). Carry the outline's C1–C7 verdicts into
    the `decisions` challenge table (`missing-challenge`). A PRD that
    replaces another sets `supersedes:` (`missing-supersedes`). Write the
    ≤10-line `summary` last.
4f. **Outline gate.** Before drafting `n=1` from an outline, run
    `python prayog-skills/scripts/outline_lint.py docs/outline/{id}.md`.
    Refuse `outline-not-ready` on any finding (an unanswered question,
    `status: questions-open`, a decision taken for the PM) and send the PM
    back to `/write-outline`. Carry each outline `questions` answer into
    `decisions` (source `outline: <question title>`).
4g. **Read scope.** Read only the outline (or brief), live `docs/prd/*.md`,
    this initiative's own candidates and readiness papers, and the service
    catalogue. Never other initiatives' outlines, readiness papers,
    `_compare/`, or chat and agent transcripts (`borrowed-answer`). Another
    initiative's candidate may be read only to name a conflict in
    `non-goals`.
5. Do not score candidates. Do not recommend another round (that is
   `/run-readiness`).
6. Do not apply v2 labels. v3 only (`prd/approved`, `prd/revised`,
   `prd/stale`, `kind/*`, `attr/*`, `hold`, and later gate labels).
7. Do not author REVIEWERS or CODEOWNERS.
8. Same skill for a person and an agent.
9. Do not invoke `/prd-think` or `/validate-requirements`.
10. Refuse `unanswered-blocking-question` on revise, on draft `n>1`,
    and on promote.
11. On promote (or live PRD already present): emit `handoff.forge` with
    `title`, `body-from`, and `includable`. Do not write `pr-body.md`.
    Do not open the PR. Do not `git add` outside `includable`. Fold
    answered blocking questions into the live PRD before emitting the
    baton.
12. After answers, default is **revise** latest `n`. Opening `{n+1}`
    only to store those answers is a failed run.
13. Refuse `unred-teamed-prd` on promote of a lone candidate unless the
    report clerks `red-team: skip`. When readiness named a rival shape,
    draft `{n+1}` — that is red team, not folding.
14. **Revise-live** is the only write of `docs/prd/{id}.md` after
    promote. Do not refuse it as "live already exists." Fold PE
    `blocks: true` answers. Refuse `unanswered-blocking-question` if a
    grounding row is still empty.

## How to run

**Person.** Open this `SKILL.md`. If no candidate exists, draft `n=1`.
If blocking answers are filled and readiness did not name a different
shape, **revise** the latest `{n}`. If readiness named a rival shape
(red team) and `n < 4`, draft the next free `{n}` from that alternative
path — do not copy `{n-1}` and relabel it. Never draft `{n}>4`; at
`n=4` always revise. If the user named a candidate to promote, promote
only after red team (2+ candidates) or `red-team: skip`. Fold answers
into the live PRD. If the live PRD exists and `/ground-prd` left
answered WHAT questions, **revise-live**. Stop when any blocking
`answer` is empty — that is the PM's turn, not this skill. After draft
or revise: `/run-readiness`. After promote or revise-live: emit the
forge baton. Next: `/commit-workspace` then `/open-draft-pr`.

**Agent.** Same steps, same paths, same stamp. Do not fill `answer` for
the PM. Do not draft `n+1` in the same turn as `/run-readiness`. Do not
`git add` paths outside `forge.includable`.

## This pin

This skill owns the PRD job. Frozen v0.5.6 packages are **not** on this
tree (they live on tag `v0.5.6`).

## Enforcement profiles

Works in both `mandate` and `github`. The PRD is the repo file. Do not
invent a Mandate-only-only copy.
