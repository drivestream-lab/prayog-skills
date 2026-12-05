# Question message (every skill that asks for input)

One shape for every request any prayog skill puts to a person or to another
agent, in every lane. Read this file before you ask anything.

## Rule 0 — every request for input is a question

Whenever a skill needs input it cannot derive from the files — a decision, a
missing input (an id, a link, a source, a path), a choice between ways to
proceed, a confirmation — it asks with the **full body** below:
**contextual options** built from what this run found (this initiative, this
repo), **pros and cons for every option**, a **recommendation with its why**,
and a free-text choice. A bare ask ("which one?", "please paste the link",
"should I continue?") is a failed run (`bare-ask`). **Do not ask what the
facts decide**: when the files settle it, act and say so in one line.

## Asking (the turn, in every skill)

1. **Render it.** Write the question as JSON (§ Fields to persist, plus
   `total`, `title`, `why`) and run `python3 prayog-skills/scripts/ask.py show
   [LOG] <<'EOF' … EOF`. It refuses an incomplete question (no pros and cons,
   no why, a bare id) and prints the body and the picker payload.
2. **Write the chat body verbatim in your reply** as chat text. The person
   never sees tool output: the body `ask.py` printed reaches them only if you
   write it in your reply. A picker with no chat text before it is a failed
   run (`body-not-shown`).
3. **Then pass the picker payload as is** to the runtime's question tool when
   it has one. Both, always: the chat body and the picker. The picker stands on its own — recommendation and why in its
   prompt, pros and cons in every option label — so a person who reads only
   the picker can still decide (`thin-picker`).
4. **End the turn.** Never write a file in a question turn.
5. **On each answer:** recap it in one sentence; where the skill keeps a
   questions log, run `ask.py record LOG` with the question and the answer —
   it writes the persisted shape and runs `questions_lint`; then render and
   ask the next question **with the full body again**. One question per turn.
   Q2 and every later question carry the same full body as Q1 (table with
   pros and cons, example, recommendation and why); a shorter follow-up is a
   failed run (`short-question`).
6. **Name every id the first time** (`unnamed-id`; `references/ids.md`).
7. **Resume, never re-ask.** On a re-run, read the questions log first: an
   answered question is settled; continue at the first unanswered one, with
   its number unchanged.

Skills point here wherever they ask (`Ask (question-message.md § Asking)`).

## Rules

1. **Every question carries the full body below** — Q1, Q2, and every
   question after. A follow-up that drops the table, the pros and cons, or
   the recommendation's why is a failed run (`short-question`).
2. **One question per message.** A message with two `Q{n}` headings is a
   failed run.
3. **The body is visible chat text, in this order:** (a) the full body as
   text in your reply, (b) then the picker, (c) then end the turn. The
   person reads the chat, not your files: writing the body only to a file
   (`questions.md`, a manifest) is a failed run (`body-not-shown`), even when
   the file is complete. **Do not write the log in a question turn**: the
   question and the PM's answer are written to the log together, in the
   turn that receives the answer (`log-before-answer`). Only when the PM
   pauses the interview are open questions written with an empty answer.
   If your runtime has a
   question tool (a picker with option buttons — e.g. Cursor `AskQuestion`,
   Claude Code `AskUserQuestion`), you **must** call it for **every**
   question, right after the chat body, with the option letters and short
   labels plus a free-text choice. The person chooses there. Asking only in
   text when a picker exists is a failed run (`no-picker`). The picker is
   in addition to the chat body, never instead of it. Without a picker, the
   person replies in chat. **The picker stands on its own**: its prompt
   carries the *When* line and the *Recommendation* with its why, and each
   option label carries its pros and cons — someone who reads only the picker
   can still decide (`thin-picker`).
4. **End your turn after the question**, and wait for the answer. Do not
   write the artifact in the same turn as a question.
5. **On the answer:** restate it in one sentence, record it in the skill's
   log (the PM's own words, or the chosen option's full text when they reply
   with a letter), then send the next question in a **new** message with the
   full body again.
6. **Persist the same fields** in the skill's log (`questions.md` for
   readiness, the outline `manifest` `questions[]` for the outline). The
   skill's validator checks every field.

7. **Let the decider accept part of it.** When one question covers several
   items whose terms differ (several data flows with different retention or
   basis, several exposures, several adjacent lines), the options include
   accepting a subset — or ask one question per item. A single option that
   accepts everything at once is a failed run (`all-or-nothing`).

## Body

`scripts/ask.py show` renders this body and the picker from the question's
JSON — in every skill that asks a person anything, with no exception. Never
write the body or the picker by hand: a hand-written question is the one
that loses its table on Q3 (`hand-written-question`).

```markdown
## Q{n} of {total-known} — {short title}   (checks: C3)

{the question, one line}

**When:** {scenario: who, what happens, why the artifact cannot decide alone}

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | {what happens} | {one line} | {one line} |
| **B** | {what happens} | {one line} | {one line} |
| **C** | {what happens} | {one line} | {one line} |

**Example to paste:** {one short paragraph the next artifact can carry}

**Recommendation:** {A|B|C}
**Why:** {why this option and not the others — two sentences max}

Reply **A**, **B**, **C**, or your own words. I'll wait.
```

**Numbering.** `Q{n}` ids are unique across the whole log and continue from
round to round (round 2 starts after the last id of round 1). `{total-known}`
is the number of questions known once this round's list is set: every earlier
question plus every question you listed for this round before asking. It is
the same for every question of the round — round 2 with five questions after
one in round 1 reads `Q2 of 6` … `Q6 of 6`, never `Q2 of 2`, `Q3 of 3`. If a new
question appears mid-round, raise the total from then on and say so
(`bad-numbering`).

`(checks: …)` names the challenge checks the question settles (outline);
leave it out where the skill has none. Two options are allowed when only two
are real; never pad with a strawman.

## Fields to persist

| Field | Rule |
|---|---|
| question | the one-line question |
| scenario | the **When** line |
| example | the **Example to paste** paragraph |
| options | A/B/C, each with text, pros, cons |
| recommendation | option id **and why** (not the letter alone) |
| answer | the PM's words, or the chosen option's full text; empty until answered |
| applies-to | the candidate `n` (or `n`s) the question is about, where the skill has candidates (readiness) |
