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
4. Community skill `grilling` if `.harness/skills/grilling/SKILL.md` (or
   a runtime symlink) exists. **Start that interview in this turn.** If
   missing, write `questions.md` and stop for the PM to edit the file.
5. Enforcement profile — `mandate` or `github`.

## Eval loop

Score the **latest** `n` first (blind against the structure bar). Then:

| Result | Next |
|---|---|
| handover **no** and `n < 4` | Recommend `/write-prd` for `n+1`. Name the gaps. Do not write `n+1`. |
| handover **no** and `n = 4` | Stop. Keep `blocks: true`. Do not invent `n=5`. |
| handover **yes** and only one candidate | Recommend promote that `n`. |
| handover **yes** on 2+ candidates | Recommend one `n` with why. PM may choose otherwise. |

After this skill stops, the **PM turn** is to fill `answer` on every
`blocks: true` row in `questions.md`. Then `/write-prd` (next `n`, or
promote when handover is yes and the PM names `n`). Do not draft or
promote in this turn.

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
| recommendation | preferred option id **and why** (not the letter alone) |
| options | A/B/C each with text, pros, cons |
| raiser | principal-engineer |
| blocks | true when spec would guess |
| answer | filled by PM, or empty |
| round | 1-based, matches candidate `n` |

### When `grilling` is installed

Read `.harness/skills/grilling/SKILL.md` for **wait** and the design
tree. **Do not ask the whole frontier in one message.** That dump is
unreadable. This compose is **one question per turn**, then wait, then
discuss the answer in one sentence, clerk it, then the next question.
Human PM and agent PM get the same turn-taking.

A message that contains more than one `Qn —` is a failed run. A message
that packs A/B/C into one paragraph is a failed run.

Start **Q1 only** in this turn. Do not dump a finished log and stop.
Do not say "grilling isn't installed."

Each question in **chat** must use this body (blank lines required).
Persist the same fields in `questions.md`:

```
## Q<n> of <total-known> — <short title>

**When:** <scenario, one or two sentences>

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | <what happens> | <one line> | <one line> |
| **B** | <what happens> | <one line> | <one line> |
| **C** | <what happens> | <one line> | <one line> |

**Example to paste:** <one short paragraph for the next candidate>

**Recommendation:** <A|B|C>
**Why:** <why this option, not the others — two sentences max>

Reply **A**, **B**, **C**, or your own wording. I wait. After you answer
we lock it and take the next question.
```

After the PM replies: restated choice in one sentence, clerk `answer`,
then the next question in a **new** message. Cap **10**.

### When `grilling` is not installed

Write `questions.md` with empty answers. Stop. PM edits that file.

`blocks: true` holds `/write-prd` for `n>1` and promote, and holds
`/sign-gate` prd, until `answer` is non-empty. Filling `answer` is the
PM's job in `questions.md`. Writing the choice only into the next
candidate does not count.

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
| kind | a contract kind (`initiative` on this walk). Never `feature`. |
| repo | `owner/name` of the meta repo |
| role | principal-engineer |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Write only the two readiness paths. Do not edit candidates or the live
   PRD. Do not promote.
2. Include `impact`, `grounding`, `questions`, `eval`. Name any gap.
3. Every question has a choice table (A/B/C with Pros and Cons), an
   **Example to paste**, and **Recommendation** plus **Why:**. Missing
   any is a failed run. If grilling is installed: **one question per
   turn**, wait, discuss, then the next. Never dump Q1–Qn together.
4. Do not apply v2 labels. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.
6. `sign-gate` at `prd` deletes this directory (`drop-at: prd-gate`).

## How to run

**Person.** Open this `SKILL.md`. Score candidates. Write the report.
If grilling is installed: ask **Q1 only** in this turn (table + why),
wait. After each answer, one-sentence recap, clerk, next question. If
not: write `questions.md` and stop. Do not call `/write-prd` during the
interview. Do not invent `answer`. Do not emit `open_draft_pr`. After
the last answer: **PM answers now** if a blocking row is still empty;
if handover is **no**, `/write-prd` for `n+1`; if **yes**, `/write-prd`
**promote** (that skill emits the PR baton).

**Agent.** Same steps. Same wait. Never put two questions in one reply.

## This pin

This skill owns readiness. Frozen v0.5.6 packages are **not** on this
tree. Community `grilling` is optional compose: when installed, this
skill **starts** it. Not a v2 remount.

## Enforcement profiles

Works in both `mandate` and `github`. Artifacts are the repo files.
