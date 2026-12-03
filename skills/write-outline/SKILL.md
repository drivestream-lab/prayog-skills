---
name: write-outline
description: >-
  Write an outline against the outline standard at docs/outline/{id}.md.
  Use when starting an initiative, before write-prd. One skill for a person
  and an agent. New v3 job — no v0.5.6 package to compose.
disable-model-invocation: true
---

# Write outline

## Job

Write an outline against the outline standard. Challenge the brief; do not
copy it into headings. This is a new v3 job (`from: []` in
`reports/v3-skill-mapping.yaml`).

**Challenge procedure:** run C1–C7 in
[references/challenge.md](references/challenge.md) before writing any section
(job not solution, why now, solution-vs-job fork, actors, adjacent PRDs and
non-goals, kill assumption, measurable success). Its **must-ask triggers**
decide which checks become questions — not your judgment of whether the
answer is obvious. Product choices belong to the PM: you recommend, the PM
decides (`decided-for-pm`).

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only what § Read scope allows.
2. **Challenge.** Run C1–C7. List every check whose must-ask trigger fires.
   Group checks that one question can settle (e.g. C6 + C7 thresholds).
3. **Ask Q1 only**, in the § Question message shape. **End your turn.**
   Never call a write tool in the same turn as a question
   (`outline-before-answers`). If your runtime has a question tool, put the
   same content in it.
4. **On each answer:** recap it in one sentence, then ask the next question
   and end your turn — **one question per turn**. Do not ask two questions in
   one message.
5. **Write** `docs/outline/{id}.md` only when every listed question has the
   PM's answer. Each `asked` row in `challenge` names its question; the
   `questions` section quotes the answer.
6. **Gate.** Run `python prayog-skills/scripts/outline_lint.py
   docs/outline/{id}.md` (or `scripts/outline_lint.py` in the skills repo)
   and fix every finding. Then stop. Next: `write-prd`.

**Pausing.** If the PM must leave before all answers are in, you may write
the outline with `status: questions-open` in its frontmatter, the open
questions with empty `answer`, and stop. `write-prd` refuses it until every
answer is filled and the status line is removed.

### Read scope

Read only: the brief, live PRDs `docs/prd/*.md`, and
`config/service-catalog*.yaml`. You may open another initiative's in-flight
candidate (`docs/prd/{other}/*.md`) **only** to name a conflict in
`adjacent`. Never read other initiatives' outlines, readiness papers,
`_compare/`, chat or agent transcripts, or earlier runs of this brief: an
earlier answer is not this PM's answer (`borrowed-answer`).

### Question message

Send exactly this shape, one question per message:

```markdown
**Q{n} — {short title}** (checks: C3)

{one-line question}

**Scenario:** {who, what happens, why the outline cannot decide alone}

| Option | What it means | Pros | Cons |
|---|---|---|---|
| A | … | … | … |
| B | … | … | … |
| C | … | … | … |

**Recommendation: {letter}** — {why, in one or two sentences}

Reply A, B, C, or your own words. I'll wait.
```

## Inputs

1. Initiative id (`{id}`). Ask if missing. Do not invent a programme prefix.
2. Brief — notes, spoken ask, or a file the user points at.
3. Enforcement profile — `mandate` or `github` (same artifacts either way).
4. Live PRDs in `docs/prd/*.md` — read for C5 (adjacent constraints,
   requirements, and non-goals this initiative may change). Nothing outside
   § Read scope.

## Outputs

Exactly one repo file at the contract path:

- **outline** → `docs/outline/{id}.md`

Do not write a Mandate-only copy. Paperclip and Mandate may link here; they
are never the only copy.

### Required sections

Removing any section fails the standard **with the section named**.

**#50 standard** (must all appear): `problem`, `users`, `outcome`,
`out-of-scope`, `success-measure`.

**Golden sections** (must all appear): `job`, `actors`, `non-goals`.

Overlapping meaning (include both names; do not drop one):

| Golden | #50 | Treat as |
|---|---|---|
| job | problem | the job to be done / who hurts |
| actors | users | who can actually act |
| non-goals | out-of-scope | load-bearing exclusions |

`outcome` and `success-measure` have no golden alias — both are required.

**Challenge sections** (must all appear; from C1–C7):

| Section | Content |
|---|---|
| `why-now` | Date/trigger and what happens if nothing ships (C2) |
| `kill-assumption` | `Fails if ___` with a threshold; evidence status of the brief's main claim (C6) |
| `adjacent` | Table `PRD \| Line \| Effect \| Q \| Note`. Line is quoted. **Effect is one word** from: `stands`, `reversed`, `reversed-in-part`, `amended`, `read-as`, `replaced`. Any effect other than `stands` names its `Q{n}`. "None" when no live PRD line is touched (C5) |
| `exposures` | Table `Exposure \| Who \| Accepted`: anything the shape lets someone see or send that they did not enter (second person on a shared device, data leaving the device). Accepted is `PM (Q{n})`. "None" when there is no exposure (C4) |
| `challenge` | Table `Check \| Trigger \| Verdict \| Q \| Evidence` for C1–C7. Trigger is `yes`/`no` (references/challenge.md § Must-ask triggers). Verdict is `settled` / `asked` / `parked`. Trigger `yes` → verdict `asked` and a `Q{n}` |
| `questions` | One block per question asked: `### Q{n} — title`, then `- checks:`, `- question:`, `- options:`, `- recommendation:`, `- answer:` (the PM's reply, quoted), `- round:`. "None" only when no must-ask trigger fired |

`success-measure` names what is counted, threshold, window, and where the count
lands (C7). `success-measure` and `kill-assumption` each end with a line
`- threshold-source: PM (Q{n})` — the PM gave the number or said "use your
number" — or `- threshold-source: none` when the section has no number. Never
invent a threshold.

## Stamp

Write these fields on the outline (`delivery-contract.yaml` stamp.fields).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-outline |
| skill-version | 3.0.0-rc.6 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | the meta repo that holds the outline |
| role | product-manager |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Produce `docs/outline/{id}.md` only. Do not write the PRD.
2. Include every required section above. A missing section is a failed run;
   name the gap.
2a. Run C1–C7. A silently skipped check is a failed run. Copying the brief's
    solution into `job` without naming another shape is a failed run.
2b. Never put more than one question in a message.
2c. A parked check names who confirms, by when, and what happens if the
    answer is no (`parked-without-owner`).
2d. A must-ask trigger answered by you instead of the PM is a failed run
    (`decided-for-pm`). An `asked` row with no quoted PM answer is a failed
    run (`asked-without-answer`).
2e. Writing the outline before every question is answered (other than the
    `status: questions-open` pause) is a failed run
    (`outline-before-answers`).
2f. Reading outside § Read scope is a failed run (`borrowed-answer`).
2g. `outline_lint.py` must pass before you stop.
3. Do not apply v2 labels. Allowed labels later in the graph are v3 only
   (`prd/*`, `spec/*`, `wave/*`, `release/*`, `rollout/*`, `closure/*`,
   `kind/*`, `attr/*`, `hold`).
4. Do not author REVIEWERS or CODEOWNERS.
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Collect Inputs. Follow § Sequence: run
C1–C7 from `references/challenge.md`, ask every must-ask question one per
turn, then write `docs/outline/{id}.md` with every required section and
Stamp, and run `outline_lint.py`. Stop. Next: `write-prd`.

**Agent.** Read this `SKILL.md` and do the same steps, same path, same stamp.
Do not invent a second outline path.

## Enforcement profiles

Works in both `mandate` and `github`. The outline is the repo file. Do not
invent a Mandate-only-only copy of the outline.
