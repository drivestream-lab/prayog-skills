---
name: write-prd
description: >-
  Write a PRD candidate at docs/prd/{id}/{n}.md (n=1..4) by challenging the
  brief. Promote a named candidate to docs/prd/{id}.md when the PM chooses.
  Use after write-outline; run-readiness evaluates each candidate. Do not
  write the live PRD on the first run.
disable-model-invocation: true
---

# Write PRD

## Job

Write the PRD by challenging the brief. Expanding outline headings is a
failed run. Schema name: **prd**.

Two modes:

1. **Draft** — next free `docs/prd/{id}/{n}.md` (`n` is 1..4). Never overwrite
   an earlier `n`. Never write `docs/prd/{id}.md` in this mode.
2. **Promote** — only after `/run-readiness` and the PM (human or agent)
   **names** `n`. Copy that file to `docs/prd/{id}.md`. Delete
   `docs/prd/{id}/` in the same change (`drop-at: promote`). Write
   `docs/readiness/{id}/pr-body.md` and emit `handoff.forge` for
   `/commit-workspace` then `/open-draft-pr`. Do not open the PR here.

If the live PRD already exists and the user is not drafting a new `n`,
do **not** rewrite it. Write `pr-body.md` if missing and emit the same
baton so a human can re-run forge without a second promote.

`n=1` may run with no question log. For `n>1` and for promote: refuse
`unanswered-blocking-question` if `docs/readiness/{id}/questions.md` has
`blocks: true` and empty `answer`. The PM fills those answers **after**
`/run-readiness` and **before** this skill runs again. Draft `n>1` from
the answers, not from the PE recommendation alone.

`/run-readiness` scores and recommends. This skill does not score. This
skill does not pick the winner. This skill does not invent answers.

## Inputs

1. Initiative id (`{id}`).
2. Outline at `docs/outline/{id}.md` (context on `n=1`; challenge it).
3. Prior candidates under `docs/prd/{id}/` and the latest readiness
   report (required for `n>1` — eval named the gaps).
4. For `n>1` and promote: `docs/readiness/{id}/questions.md` with every
   `blocks: true` row answered. Refuse `unanswered-blocking-question`
   otherwise. Do not write `n+1` in the same turn as `/run-readiness`.
5. For promote: the PM's named `n` (may differ from the PE recommendation).
6. Enforcement profile — `mandate` or `github`.

## Outputs

- **prd-candidate** → `docs/prd/{id}/{n}.md` (`n-max: 4`)
- **prd** (promote only) → `docs/prd/{id}.md`
- **prd-pr body** (promote, or live PRD already present) →
  `docs/readiness/{id}/pr-body.md`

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
    draft: true
    apply_labels: [prd/revised]
    title: "prd: {id}"
    body_path: docs/readiness/{id}/pr-body.md
    includable:
      - docs/prd/{id}.md
      - docs/readiness/{id}/report.md
      - docs/readiness/{id}/questions.md
      - docs/readiness/{id}/pr-body.md
```

`pr-body.md` is a short PR description: live path, named `n`, handover
yes. `/commit-workspace` may stage **only** `includable`. Harness, pin,
submodule, and `AGENTS.md` stay unstaged.

On first draft (`n=1`), delete walk-time `docs/outline/{id}.md` in the
same change (`drop-at: write-prd`).

### Required sections

Removing any section fails the standard **with the section named**.

**#50 standard:** `intent`, `requirements`, `journeys`, `constraints`,
`open-questions`.

**Golden sections (and schema prd):** `job`, `actors`, `non-goals`.

**Structure (handover bar, scored by `/run-readiness`):** capabilities,
observable requirements (condition + result), journeys, negative paths
or explicit N/A, seams (repo/actor), WHAT not HOW. Silent "None" on
open-questions when spec would guess is a failed draft.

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
| skill-version | 3.0.0-rc.4 |
| profile | mandate or github |
| kind | a contract kind (`initiative` on this walk). Never `feature`. |
| repo | `owner/name` of the meta repo |
| role | product-manager |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Draft writes `docs/prd/{id}/{n}.md` only. Promote writes
   `docs/prd/{id}.md` and deletes `docs/prd/{id}/`. Do not write the spec
   or tests.
2. Never overwrite an existing `{n}`. Never emit `{n}>4`.
3. Do not write the live path until the PM names `n`.
4. Include every required section. Name any gap. WHAT not HOW.
5. Do not score candidates. Do not recommend another round (that is
   `/run-readiness`).
6. Do not apply v2 labels. v3 only (`prd/approved`, `prd/revised`,
   `prd/stale`, `kind/*`, `attr/*`, `hold`, and later gate labels).
7. Do not author REVIEWERS or CODEOWNERS.
8. Same skill for a person and an agent.
9. Do not invoke `/prd-think` or `/validate-requirements`.
10. Refuse `unanswered-blocking-question` on `n>1` and on promote.
11. On promote (or live PRD already present): write `pr-body.md` and emit
    `handoff.forge` with `title`, `body_path`, and `includable`. Do not
    open the PR. Do not `git add` outside `includable`.

## How to run

**Person.** Open this `SKILL.md`. Draft mode unless the user named a
candidate to promote. If `n>1` or promote, stop when any blocking
`answer` is empty — that is the PM's turn, not this skill. Otherwise
write the next free `{n}` from the answers. Stop. Next: `/run-readiness`.
After eval + named `n` + filled answers: promote, write `pr-body.md`,
emit the forge baton. Next: `/commit-workspace` then `/open-draft-pr`.
Not `/run-readiness`.

**Agent.** Same steps, same paths, same stamp. Do not fill `answer` for
the PM. Do not draft `n+1` in the same turn as `/run-readiness`. Do not
`git add` paths outside `forge.includable`.

## This pin

This skill owns the PRD job. Frozen v0.5.6 packages are **not** on this
tree (they live on tag `v0.5.6`).

## Enforcement profiles

Works in both `mandate` and `github`. The PRD is the repo file. Do not
invent a Mandate-only-only copy.
