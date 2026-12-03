---
name: run-readiness
description: >-
  Score PRD candidates at docs/prd/{id}/{n}.md: structure table, question
  log, grilling, and a red-team rival. Exhaust blocking questions, then
  recommend revise of the latest n (fold answers). After handover yes on
  one candidate, name a different product shape for n+1 unless the PM
  skips. Then recommend which n to promote. Use after write-prd, before
  the prd gate. Product-manager scores; this skill does not write the
  candidate. As-built code mapping is /ground-prd on the service repo.
disable-model-invocation: true
---

# Run readiness

## Job

Product-manager scores PRD **candidates** (structure, grill, red-team).
The same persona (human or agent) answers questions and names which `n`
to promote. Do **not** map this PRD onto as-built code — that is
`/ground-prd` on each service repo after the prd gate.

`{n}` is a rival product shape, not a revision number. This skill asks
the blocking frontier against the **latest** candidate, clerks answers
into `questions.md`, then recommends `/write-prd` **revise** that `n`.
It does not burn `n+1` to store those answers.

After a revised candidate is handover **yes** and it is the only file,
this skill **red-teams** it (compose of
[vshrinath/virtual-product-factory `@red-team`](https://github.com/vshrinath/virtual-product-factory/blob/master/skills/red-team/SKILL.md),
MIT). Name one different job/shape for `n+1`. Do not promote a lone
candidate. `n-max` stays 4. Never invent `n=5`. Grilling is the
interview. Red team is the rival draft. Do not collapse them.

Two outputs:

- **readiness-report** → `docs/readiness/{id}/report.md`
- **question-log** → `docs/readiness/{id}/questions.md`

Do not write `docs/prd/{id}/{n}.md`. Do not write `docs/prd/{id}.md`.
Do not pick the winner.

## Inputs

1. Initiative id (`{id}`).
2. Candidates at `docs/prd/{id}/{n}.md` (`n` = 1..4). If only a live
   `docs/prd/{id}.md` exists (legacy), treat it as `n=1` and say so.
3. Service catalogue if present (seams only — which actor/repo *might*
   care). Do not open sibling app clones. Do not claim as-built.
4. Community skill `grilling` if `.harness/skills/grilling/SKILL.md` (or
   a runtime symlink) exists. **Start that interview in this turn.** If
   missing, write `questions.md` and stop for the PM to edit the file.
5. Enforcement profile — `mandate` or `github`.

## Eval loop

**Checks:** [references/checks.md](references/checks.md). Pass 1 is the
delivery bar R1–R15 (material flags); pass 2 is consistency V1–V6 (purity,
adjacent PRDs, ambiguity, intra-document, cross-references, rival
integrity). Score each candidate **blind**, every row with **id + quote**.
Read adjacent live PRDs in `docs/prd/*.md` for V2. Run
`prayog-skills/scripts/prd_lint.py` on each candidate when it is on the path;
its findings are evidence for the matching rows (V5, R7a, R8, R15, V2,
missing challenge). A lint finding is never overruled by a PASS in the
table. Read `supersedes:` in in-flight candidate folders too: two
initiatives that touch the same live PRD are a V2 finding.

**Read scope.** Read only this initiative's candidates and readiness papers,
live `docs/prd/*.md`, the service catalogue, and — for V2 only — the
frontmatter and adjacent lines of other in-flight candidates. Never other
initiatives' readiness papers or outlines, `_compare/`, or chat and agent
transcripts: another run's answer is not this PM's answer
(`borrowed-answer`).
Recommend with **numbered** reasons.

Score the **latest** `n` first (blind against the checks). Then:

| Result | Next |
|---|---|
| handover **no**, blocking `answer` empty | Interview. Clerk each answer into `questions.md`. Do not recommend `n+1`. Do not call `/write-prd`. |
| question set done, answers filled, not yet in the latest candidate | Recommend `/write-prd` **revise** latest `n`. Do not recommend `n+1`. |
| handover **yes**, only one candidate, `n < 4`, no PM skip | Red-team that `n`. Name one rival job/shape. Recommend `/write-prd` `n+1`. Do **not** recommend promote. |
| handover **yes** on 2+ candidates | Recommend one `n` with why (compare). PM may choose otherwise. |
| PM recorded `red-team: skip` with why | Recommend promote the named `n`. |
| handover **no** and `n = 4` | Recommend revise `n=4`. Never invent `n=5`. If leftover gaps are spec HOW, set `blocks: false`. |

After this skill stops, the **PM turn** is to fill `answer` on every
`blocks: true` row if a row is still empty, then `/write-prd` **revise**;
or to draft `n+1` when this report named a rival shape; or to **skip**
red team (clerk `red-team: skip` and why) and then name `n` to promote.
Do not draft or promote in this turn. Do not call `/write-prd` during
the interview.

Handover **yes** = `/write-spec` would not guess a visitor-visible
product outcome of this job: capabilities, observable requirements,
journeys, negative paths or explicit N/A, seams, WHAT not HOW, open
questions first-class (HOW may remain non-blocking). Measured as: **zero
material FAILs on R1–R15 and zero Critical on V1–V6**. A "yes" backed by
prose without the check tables is a failed run.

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
| raiser | product-manager |
| blocks | **true** when spec would guess a visitor-visible product outcome of this job (what is the current result, what is refused, what remains after a failed attempt). **false** for spec HOW: protocol, field names, cancel implementation, debounce, retry, exact notice sentence |
| answer | filled by PM, or empty |
| round | 1-based, matches candidate `n` |

### When `grilling` is installed

Read `.harness/skills/grilling/SKILL.md` for **wait** and the design
tree. **This compose overrides grilling's "ask the whole frontier in one
round"**: use its design tree and frontier to choose the *next* question,
but ask one question per turn. **Do not ask the whole frontier in one message.** That dump is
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
the section named. `impact` / `grounding` here are **catalogue seams**
(who might care). They are not as-built. A report that claims it mapped
the api tree from meta is a failed run. As-built is `/ground-prd`.

`eval` must include: per-`n` R1–R15 and V1–V6 tables (id + quote),
material FAIL and Critical counts, handover yes/no, recommend
(revise latest `n`, or `n+1` as a named rival shape, or promote `n` after
red team or skip).

### Red team (after handover yes on one candidate)

Do not write the rival PRD. Name the shape. `write-prd` authors `n+1`.

Required subsection **`red-team`** in the report (failed run if missing
when only one candidate is handover yes and the PM has not skipped):

1. **Why** — if this job did not exist, what happens? Observed pain or assumed?
2. **Simplicity** — what is the no-build or smaller job, and why is it insufficient?
3. **Tradeoff** — explicit costs of *this* shape (complexity, maintenance, visitor load).
4. **Assumption** — one requirement treated as settled with no evidence. `Assumption: [X]. Evidence: None / Weak / Anecdotal.`
5. **Failure** — Easy / Hard / Irreversible to un-build, and why.
6. **Alternative path** — one different **job/shape** for `n+1` (not the same echo plus more REQs). One or two sentences the PM can hand to `/write-prd`.

The rival must do the **same job** by a different shape (V6). A rival that
drops the core capability or fails the job by construction is a strawman:
`strawman-rival` is a failed run. Name the red-team assumption (test 4) so
`/write-prd` carries it into `assumptions`.

Verdict in the report: `RIVAL` (recommend `n+1`) or `SKIP` only when the PM
said skip. A lone handover-yes with no `red-team` section is a failed run.

PM skip: clerk `red-team: skip` plus why into `questions.md` (or the report)
in the same turn. Chat-only skip is a failed run.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-readiness |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | a contract kind (`initiative` on this walk). Never `feature`. |
| repo | `owner/name` of the meta repo |
| role | product-manager |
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
9. Do not recommend promote of a lone candidate. Red-team a rival `n+1`
   or clerk `red-team: skip`. `unred-teamed-prd` is a failed run.
10. Do not map as-built code from meta. That is `codebase-map-from-meta`.
11. Score every candidate blind against `references/checks.md` with id +
    quote. Handover yes only with zero material FAILs and zero Critical.
12. A FAIL that needs a PM decision becomes a `questions.md` row.

## How to run

**Person.** Open this `SKILL.md`. Score candidates. Write the report.
If grilling is installed: ask **Q1 only** in this turn (table + why),
wait. After each answer, one-sentence recap, clerk `answer` into
`questions.md`, next question. If not: write `questions.md` and stop.
Do not call `/write-prd` during the interview. Do not invent `answer`.
Do not emit `open_draft_pr`. After the last answer: **PM answers now**
if a blocking row is still empty; if answers are filled, `/write-prd`
**revise** latest `n`; if handover is **yes** on one candidate, red-team
and recommend `/write-prd` `n+1` (named rival shape) unless the PM
skips; if 2+ candidates (or skip), `/write-prd` **promote** the named
`n` (that skill emits the PR baton).

**Agent.** Same steps. Same wait. Never put two questions in one reply.

## This pin

This skill owns readiness. Frozen v0.5.6 packages are **not** on this
tree. Community `grilling` is optional compose: when installed, this
skill **starts** it. Red team is compose of virtual-product-factory
`@red-team` (MIT): the five tests plus one alternative path. Not a v2
remount of `/prd-think`.

## Enforcement profiles

Works in both `mandate` and `github`. Artifacts are the repo files.
