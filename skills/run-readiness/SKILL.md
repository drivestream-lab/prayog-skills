---
name: run-readiness
description: >-
  Score PRD candidates at docs/prd/{id}/{n}.md: structure table, question
  log with recommendation and options. Exhaust blocking questions, then
  recommend revise of the latest n (fold answers). Recommend n+1 only for
  a different product shape (n-max 4), or which n to promote. Use after
  write-prd, before promote and the prd gate. PE evaluates; this skill
  does not write the candidate or the live PRD.
disable-model-invocation: true
---

# Run readiness

## Job

Principal engineer evaluates PRD **candidates**. Product-manager (human or
agent) answers questions and names which `n` to promote.

`{n}` is a rival product shape, not a revision number. This skill asks
the blocking frontier against the **latest** candidate, clerks answers
into `questions.md`, then recommends `/write-prd` **revise** that `n`.
It does not burn `n+1` to store those answers. `n-max` stays 4. Never
invent `n=5`.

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
| handover **no**, blocking `answer` empty | Interview. Clerk each answer into `questions.md`. Do not recommend `n+1`. Do not call `/write-prd`. |
| question set done, answers filled, not yet in the latest candidate | Recommend `/write-prd` **revise** latest `n`. Do not recommend `n+1`. |
| after a revise, the **job/shape** is wrong and `n < 4` | Recommend `n+1` as a rival draft. Name how the shape differs. |
| handover **no** and `n = 4` | Recommend revise `n=4`. Never invent `n=5`. If leftover gaps are spec HOW, set `blocks: false`. |
| handover **yes** and only one candidate | Recommend promote that `n`. |
| handover **yes** on 2+ candidates | Recommend one `n` with why. PM may choose otherwise. |

After this skill stops, the **PM turn** is to fill `answer` on every
`blocks: true` row in `questions.md` if a row is still empty. Then
`/write-prd` **revise** the latest `n` (or promote when handover is yes
and the PM names `n`). Do not draft or promote in this turn. Do not
call `/write-prd` during the interview.

Handover **yes** = `/write-spec` would not guess a visitor-visible
product outcome of this job: capabilities, observable requirements,
journeys, negative paths or explicit N/A, seams, WHAT not HOW, open
questions first-class (HOW may remain non-blocking).

Heading names without that structure is handover **no**. Name the gap.
A heading-only candidate with zero blocking questions is a failed run.

## Questions (PM loop)

Each row uses `records.question`. Persist in `questions.md`. Cap **10**.
Priority: seam conflict → missing observable REQ → negative path.
Exhaust the known blocking frontier in **this** readiness run before
recommending `/write-prd`. Do not peel one new race per candidate.

| Field | Rule |
|---|---|
| question | the ask |
| scenario | when it happens |
| example | a concrete case the PM can paste into the PRD |
| recommendation | preferred option id **and why** (not the letter alone) |
| options | A/B/C each with text, pros, cons |
| raiser | principal-engineer |
| blocks | **true** when spec would guess a visitor-visible product outcome of this job (what is the current result, what is refused, what remains after a failed attempt). **false** for spec HOW: protocol, field names, cancel implementation, debounce, retry, exact notice sentence |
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

After the PM replies: restated choice in one sentence, then **write
`answer:` on that row in `questions.md` before claiming it is clerked**.
A recap in chat with an empty `answer:` field is a failed run. Then the
next question in a **new** message. Cap **10**.

After the last answer of this set: recommend `/write-prd` **revise**
latest `n`. Do not recommend `n+1` only because the answer is not yet
in the candidate.

### When `grilling` is not installed

Write `questions.md` with empty answers. Stop. PM edits that file.
**PM answers now** in `questions.md`.

`blocks: true` holds `/write-prd` revise, draft `n>1`, and promote, and
holds `/sign-gate` prd, until `answer` is non-empty. Filling `answer` is
the PM's job in `questions.md`. Writing the choice only into chat does
not count.

### Required sections (report)

`impact`, `grounding`, `questions`, **`eval`**. Removing one fails with
the section named.

`eval` must include: per-`n` structure table, handover yes/no, recommend
(revise latest `n`, or next round `n+1` only for a different shape, or
promote `n`).

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-readiness |
| skill-version | 3.0.0-rc.5 |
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
7. Clerk `answer` into `questions.md` in the same turn as the recap.
   Chat-only clerking is a failed run.
8. Do not recommend `n+1` to fold answers. That is revise. Do not invent
   `n=5`.

## How to run

**Person.** Open this `SKILL.md`. Score candidates. Write the report.
If grilling is installed: ask **Q1 only** in this turn (table + why),
wait. After each answer, one-sentence recap, clerk `answer` into
`questions.md`, next question. If not: write `questions.md` and stop.
Do not call `/write-prd` during the interview. Do not invent `answer`.
Do not emit `open_draft_pr`. After the last answer: **PM answers now**
if a blocking row is still empty; if answers are filled, `/write-prd`
**revise** latest `n`; if handover is **yes**, `/write-prd` **promote**
(that skill emits the PR baton). Recommend `n+1` only for a different
product shape and only when `n < 4`.

**Agent.** Same steps. Same wait. Never put two questions in one reply.

## This pin

This skill owns readiness. Frozen v0.5.6 packages are **not** on this
tree. Community `grilling` is optional compose: when installed, this
skill **starts** it. Not a v2 remount.

## Enforcement profiles

Works in both `mandate` and `github`. Artifacts are the repo files.
