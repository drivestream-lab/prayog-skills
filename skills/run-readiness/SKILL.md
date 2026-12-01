---
name: run-readiness
description: >-
  Score PRD candidates at docs/prd/{id}/{n}.md: structure table, question
  log with recommendation and options, and either recommend another round
  (n-max 4) or recommend which n to promote. Use after write-prd, before
  promote and the prd gate. PE evaluates; this skill does not write the
  next candidate or the live PRD.
disable-model-invocation: true
---

# Run readiness

## Job

Principal engineer evaluates PRD **candidates**. Product-manager (human or
agent) answers questions and names which `n` to promote.

Two outputs:

- **readiness-report** → `docs/readiness/{id}/report.md`
- **question-log** → `docs/readiness/{id}/questions.md`

Do not write `docs/prd/{id}/{n}.md`. Do not write `docs/prd/{id}.md`.
Do not pick the winner.

## Inputs

1. Initiative id (`{id}`).
2. Candidates at `docs/prd/{id}/{n}.md` (`n` = 1..4). If only a live
   `docs/prd/{id}.md` exists (legacy), treat it as `n=1` and say so.
3. Service catalogue / repo graph if present.
4. Community skill `grilling` if installed (use it; persist **our**
   question record). If missing, inline the same question shape.
5. Enforcement profile — `mandate` or `github`.

## Eval loop

Score the **latest** `n` first (blind against the structure bar). Then:

| Result | Next |
|---|---|
| handover **no** and `n < 4` | Recommend `/write-prd` for `n+1`. Name the gaps. Do not write `n+1`. |
| handover **no** and `n = 4` | Stop. Keep `blocks: true`. Do not invent `n=5`. |
| handover **yes** and only one candidate | Recommend promote that `n`. |
| handover **yes** on 2+ candidates | Recommend one `n` with why. PM may choose otherwise. |

Handover **yes** = `/write-spec` would not guess: capabilities, observable
requirements, journeys, negative paths or explicit N/A, seams, WHAT not
HOW, open questions first-class.

Heading names without that structure is handover **no**. Name the gap.
A heading-only candidate with zero blocking questions is a failed run.

## Questions (PM loop)

Each row uses `records.question`. Persist in `questions.md`. Cap **10**.
Priority: seam conflict → missing observable REQ → negative path.

| Field | Rule |
|---|---|
| question | the ask |
| scenario | when it happens |
| example | a concrete case the PM can paste into the PRD |
| recommendation | preferred option id + one line |
| options | A/B/C each with text, pros, cons |
| raiser | principal-engineer |
| blocks | true when spec would guess |
| answer | filled by PM, or empty |
| round | 1-based, matches candidate `n` |

If `grilling` is installed, use it for the interview. Still write this
record. Do not leave answers only in chat.

`blocks: true` holds `/sign-gate` prd until `answer` is non-empty.

### Required sections (report)

`impact`, `grounding`, `questions`, **`eval`**. Removing one fails with
the section named.

`eval` must include: per-`n` structure table, handover yes/no, recommend
(next round `n+1` **or** promote `n`).

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-readiness |
| skill-version | 3.0.0-rc.4 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the meta repo that holds readiness |
| role | principal-engineer |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Write only the two readiness paths. Do not edit candidates or the live
   PRD. Do not promote.
2. Include `impact`, `grounding`, `questions`, `eval`. Name any gap.
3. Every question has options + recommendation + example. Missing any is
   a failed run.
4. Do not apply v2 labels. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.
6. `sign-gate` at `prd` deletes this directory (`drop-at: prd-gate`).

## How to run

**Person.** Open this `SKILL.md`. Score candidates. Write report +
questions. Recommend next round or promote. Stop. PM answers, then
`/write-prd` (draft or promote).

**Agent.** Same steps, same paths, same stamp.

## This pin

This skill owns readiness. Frozen v0.5.6 packages are **not** on this
tree. Community `grilling` is optional compose, not a v2 remount.

## Enforcement profiles

Works in both `mandate` and `github`. Artifacts are the repo files.
