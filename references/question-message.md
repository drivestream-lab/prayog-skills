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

1. **Write the full body in your reply** as chat text (§ Body). The person
   reads your reply, never tool output: a body only in a file or a command
   is a failed run (`body-not-shown`).
2. **The person replies in chat** — a letter or their own words. **Never
   call a question tool** (no picker: Cursor `AskQuestion`, Claude Code
   `AskUserQuestion`, or any other): one way of asking on every runtime, and
   the body cannot be lost to a widget (`picker-call`).
3. **No tool call in a question turn** — nothing after the body: no script,
   lint, read or write (`tool-in-question-turn`). Models put the body into
   the command instead of the chat when a tool call comes first.
4. **End the turn.**
5. **On each answer:** recap it in one sentence; where the skill keeps a
   questions log, pipe the question's body with a meta block (the answer and
   the fields) to `python3 prayog-skills/scripts/ask.py record LOG` — it
   checks the body is complete, writes the persisted shape and runs
   `questions_lint`; fix every finding. Then ask the next question exactly
   like the first. One question per turn. Q2 and every later question carry
   the same full body as Q1 (table with pros and cons, example,
   recommendation and why); a shorter follow-up is a failed run
   (`short-question`).
**A runtime with no chat** (an orchestrated agent): the walker names the
channel that stands in for the reply — for example a comment on the work
item. Post the same full body there and end the turn; the answer comes back
through that channel, and the answer turn still runs `ask.py record`. The
body is never skipped or shortened because nobody reads a chat.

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
   text in your reply, (b) then end the turn — no tool call after the body
   (`tool-in-question-turn`), no question tool (`picker-call`). The person reads the chat, not
   your files or tool output: the body only in a file (`questions.md`, a
   manifest) or only in a script's output is a failed run
   (`body-not-shown`), even when that copy is complete. **The person
   replies in chat**; never call a question tool (`picker-call`). **Do not write the log in a question turn**:
   the question and the answer are written to the log together, in the turn
   that receives the answer (`log-before-answer`). Only when the person
   pauses the interview are open questions written with an empty answer.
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

You write this body in your reply — in every skill that asks a person
anything, with no exception; `scripts/ask.py record` checks it when the
answer comes back and writes the log.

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
**Decision:** {kind} — {owner}'s   (a contract decision kind; § Who answers)

Reply **A**, **B**, **C**, or your own words. I'll wait.
```

**Numbering.** `Q{n}` ids are unique across the whole log and continue from
round to round (round 2 starts after the last id of round 1). `{total-known}`
is the number of questions known once this round's list is set: every earlier
question plus every question you listed for this round before asking. It is
the same for every question of the round — round 2 with five questions after
one in round 1 reads `Q2 of 6` … `Q6 of 6`, never `Q2 of 2`, `Q3 of 3`. If a new
question appears mid-round (a promote question after a skip), raise the total
from then on and say so; a total never shrinks (`bad-numbering`).

`(checks: …)` names the challenge checks the question settles (outline);
leave it out where the skill has none. Two options are allowed when only two
are real; never pad with a strawman.

## Who answers

The question's `kind` names its owner role (`decision_kinds`). An `ask: always`
kind is the owner's decision — the lane that asks never settles it alone. The
owner answers, or a walker answers on the owner's behalf under an answer
policy the owner recorded for the programme (for example: take the skill's
recommendation); either way the answer is recorded with the question.

**Escalation kinds (`prd-escalation`, `spec-escalation`) are never answered
by policy:** a loop at its cap waits for its owner in person, so a review that
keeps failing can never run on unattended.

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
| kind | the decision kind the question settles (`decision_kinds`; one per question), named when it is asked — a kind the asker's lane may ask (`bad-kind`). Who may answer: see § Who answers |
