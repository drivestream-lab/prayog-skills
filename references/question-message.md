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
facts decide**: when the files settle it, act and say so in one line. **Look a
fact up before you ask**: read the code, the papers and the catalogue first;
only decisions, and facts you cannot check from here, go to a person.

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
   the fields) to `prayog ask record LOG` (`prayog-skills/references/next-step.md`
   § Scripts) — it
   checks the body is complete, writes the persisted shape and runs
   `prayog lint questions`; fix every finding. Then ask the next question exactly
   like the first. One question per turn. Q2 and every later question carry
   the same full body as Q1 (table with pros and cons, example,
   recommendation and why); a shorter follow-up is a failed run
   (`short-question`). The meta block goes after the body, as an HTML
   comment — never as `- key:` lines (those are the log `ask record`
   writes, not its input):

   ```markdown
   <!-- meta
   raiser: <role>
   blocks: true
   round: <r>
   applies-to: <candidate numbers, or 1>
   targets: <the ids it clears (§ Targets)>
   context-gap: <a context part, only when the intake's context would have answered it (§ Context gaps)>
   answer: <the person's words, or the chosen option's full text>
   answered-by: owner
   -->
   ```

   `prayog ask record --help` lists every further field. A record is all or
   nothing: on any finding the log is unchanged — fix and run again, never
   edit the log by hand. Before asking, `prayog ask check LOG < body.md`
   runs the same body checks and writes nothing; to correct a recorded
   question, `prayog ask amend LOG Q<n>` replaces it in place.
**A governed session** (`prayog session` says `governed`; nobody reads the
chat): pipe each question's full body, with its meta block and no answer, to
`prayog ask record LOG --open`, then end the run as a pause — not a stop. The
governor takes the open questions from the log to whoever answers, and re-runs
the step with the answer; that run records it (step 5) and the question is
filled in place (step 7). The body is never skipped or shortened because
nobody reads a chat.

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
   pauses the interview are open questions written with an empty answer
   (`prayog ask record LOG --open`); the next run asks them in chat, one per
   turn, and the answer fills the open question in place.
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
anything, with no exception; `bin/prayog ask record` checks it when the
answer comes back and writes the log.

```markdown
## Q{id} — {short title} · round {r}, {i} of {k}   (targets: C3)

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
**Rests on:** {fact} [observed: {where}]; {fact} [assumed: {register entry}]
**Decision:** {kind} — {owner}'s

Reply **A**, **B**, **C**, or your own words. I'll wait.
```

This block is the only example of a question to copy: the template's lines
carry nothing but the template. **Rests on:** follows § What the
recommendation rests on; **Decision:** names a contract decision kind and its
owner (§ Who answers). A skill's log shows what `prayog ask record` writes from
it (`- question:`, an option / text / pros / cons table): that is the log,
never a way to ask.

**Numbering.** `Q{id}` is unique across the whole log and continues from round
to round (round 2 starts after the last id of round 1). `round {r}` is the
round the question is asked in — the report's current round; `prayog ask record`
refuses a round below one already in the log: rounds only go up, and a
round's questions sit together. `{i} of {k}` counts within that round: `i` is
1, 2, … for its questions in order, and `k` is how many the round has once its
list is set (raise it, and say so, if a question appears mid-round; it never
shrinks). Round 2 with three questions after one in round 1 reads
`Q2 — … · round 2, 1 of 3` … `Q4 — … · round 2, 3 of 3` (`bad-numbering`).

`(targets: …)` names what the question settles, as its meta `targets:` does
(§ Targets; an outline question's check rows and objective lines); the meta's
line wins when both are given. Two options are allowed when only two
are real; never pad with a strawman.

No option edits the harness: `prayog-skills/`, `.harness/` and
`.cursor/rules/`, which the setup lays down. A defect in it (a check that is
wrong, two scripts that disagree) is not a question but a stop
(`prayog-skills/references/stop.md`), fixed through the setup or upstream;
every check refuses `harness-modified` while the harness differs from what
the setup landed.

The recommendation can be taken as it stands: choosing it is a complete
answer. An option that needs facts only the answerer has (a name, a date, a
figure) is never the recommendation — it carries them already, or it is not
recommended.

### What the recommendation rests on

Every recommendation names the facts it depends on — the ones that, if they
were false, would change which option you recommend — each with its status
(contract `assumption_evidence`):

| Status | Means | Write |
|---|---|---|
| `observed` | Seen in a file this run read, stated by its owner in an answer, or stated in the intake's context | `{fact} [observed: {the file, the question that settled it, or intake § Context, <line>}]` |
| `assumed` | Believed, not seen; only the real world can test it | `{fact} [assumed: ASM-nn]`, its register entry |
| `none` | A checkable fact nobody has checked yet | `{fact} [none]` |

Build the facts from **this** item's papers, never from the prompt. **A
decision never rests on a `none` fact** (`unchecked-rests-on`): before you put
the decision, ask the fact itself of whoever can check it (the code, a log, a
dashboard) as an `assumption` question with confirmed and refuted first; the
decision then rests on `[observed: Q<n>]`. Carrying a checkable fact to a later
lane is only for a fact no decision of this lane rests on. When a fact
is `assumed`, say so in **When:** before the person chooses: it is an entry of
the lane paper's assumptions register (`references/assumptions.md`) before the
question is asked, and the fact names it (`[assumed: ASM-nn]`,
`unregistered-assumed`) — it never disappears with the answer. When the person
corrects a fact a question rested on, record the correction as its own
`assumption` question closed refuted (`checked-by:` the person and their
source) before the next question, so the record shows what changed and why.
When the papers
contradict each other on a fact, it is not `observed`: name both sources and
offer the option that settles it (a check, a spike, or the owner's answer).
`prayog ask` refuses a body without the line, or a fact without a status
(`bad-rests-on`).

### Options are decisions, never requests for facts

Use what the run knows (the outline, the PRD, the code, the contracts) to
turn an unknown into the outcomes it could have, each a decision with its
impact. An option never asks the person to supply something ("tell me who
checked", "name who will check and by when"): it states the decision and what
it changes, and the person chooses.

An assumption question (`kind: assumption`) offers the assumption's closes,
each with its impact; the meta block names them (`closes: A=confirmed,
B=refuted, C=accepted-risk`), and `prayog ask` writes and checks them
(`not-a-close`). A question that closes several assumptions together records
each one's own close with the answer (`item-closes: ASM-11=confirmed,
ASM-01=open`, and `evidence:` one per assumption the same way;
`grouped-close`): an item left `open` waits in the decision packet like any
other. "Keep it open" is never the owner's answer: a live PRD carries no
open assumption (`assumption-open-at-gate`); `open` is only the close of an answer that waits in the
decision packet: the owner saying they will bring the answer (`answered-by: owner`, `brought-by`, § Who answers),
or an acting answer, until the owner brings it at `/resolve-decisions`. The meta also names the ASM's
`evidence`; an answer that closes it **confirmed or refuted** names who checked it and the source in
`checked-by:` (`unchecked-close`) — deciding without a check is overridden; a **checkable fact** (`evidence: none`) is asked of whoever can
check it (`asked-to:` the ASM's `confirm_by.who`), with both confirmed and
refuted among the options (`no-confirm-option`, `unrouted-check`) and never an accepted-risk option
(`checkable-accepted`): the answer is checked or brought by the PM, never accepted unchecked. Accepted-risk is
only for a bet real use settles (`confirm_by.stage: release`, `shown_false_by`). The shape, filled from **this**
item's PRD (the ASM, the REQs and journeys that rest on it, its default if
false):

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | Confirmed: {what the evidence shows, and where it was seen} | {what stays as written} | {the cost of relying on it} |
| **B** | Refuted: {what is true instead} | {what this removes} | {what changes: the REQs, MSGs or CAP that are reshaped} |
| **C** | Accepted risk: go on without the check | No delay | {the worst case if it is false, and for whom}; named in the callouts |

**Recommendation:** {letter} — {why: the worst case for the actor weighed
against what checking first would delay}.

## Targets

Every question clears a named unknown. Its meta `targets:` names the ids it
clears, comma separated: an assumption (`ASM-*`, an entry of a lane paper's
register), an open question (`OPQ-*`), a decision (`PDC-*`, `SLD-*`, `SDC-*`), or
a rubric row (`R8`, `D3`). Each is defined in the item's papers in this repo
(`untargeted`, `bad-target`). A question asks only what it targets: an id named
in its words but not in `targets:` is not asked, and an answer settles only
its targets — mentioned is not settled. An assumption question that closes
several assumptions targets each, and records each one's close (`item-closes`).
A packet entry keeps its question's targets; a review entry is targeted by its
`from`; an intake question (`triage`) makes the item and has none.

## Context gaps

For a kind that brings its context at triage (contract `artifacts.intake.context_kinds`), a question the
intake's context would have answered, had the PM supplied it, carries `context-gap: <part>` in its meta —
`<part>` one of the contract's `context_parts` (objective, actors, facts, policies, glossary). The paper
that asks the round counts its tagged questions per round (`context_gaps: {"<round>": n}`); an objective
that serves no stated programme objective (`serves.programme: "not stated"`) is the gap `objective`. A gap
is a warning, never a stop: the gate that ends the PM lane lists the facts to supply next time, with their
sources, among its callouts, and every gate's summary carries the context line. Only a bad shape is refused
(`bad-context-gap`): an unknown part, a tag with no round, a tag on a kind that brings no context, counts
that differ from the tags, or a tag on a question whose rests-on already cites the intake's context; and a
cited context line the intake does not hold (`bad-intake-cite`).

## Who answers

The question's `kind` names its owner role (`decision_kinds`). An `ask: always`
kind is the owner's decision — the lane that asks never settles it alone. The
owner answers it in person, or, when agents run the lane's rounds for the
owner, whoever is acting answers it **provisionally**: the work goes on, and
the lane's judge puts every such answer to the owner in its **decision
packet** before the gate (contract `decision_packet`; the gate refuses until
the owner resolved it). A routine, non-blocking question may be answered by
whoever is acting, or under an answer policy the owner recorded for the
programme (for example: take the skill's recommendation); a policy never
answers a `blocks: true` question or an `ask: always` decision
(`unrecorded-policy`). The answer is recorded with the question, and
`answered-by` says who answered:

| `answered-by` | Who |
|---|---|
| `owner` | the kind's owner in person (a person of the owning team) |
| `acting` | whoever is doing the step for the owner, a person or an agent — a routine question, or an owner's decision answered provisionally (the decision packet puts it to the owner) |
| `policy` | an answer policy the owner recorded — routine, non-blocking questions only; never a `blocks: true` question or an `ask: always` owner decision (`unrecorded-policy`) |
| `<role>` | the role a fact was asked of (`asked-to`), answering it: an `assumption` question closed `confirmed` or `refuted` with `checked-by:` — a fact, not a choice, so it never waits in the decision packet (`references/decision-packet.md`); any other answer by a role is refused (`role-answered-choice`) |

**Who the reply comes from.** Record `owner` when the owner replied. A reply
that says it answers for the owner — a line `Answered by: acting` (an agent
or a colleague standing in) or `Answered by: policy` — is recorded as that.
Never record `owner` for an answer the reply says someone else gave.

**An answer the owner brings.** When the owner replies that the answer is an
outside party's (legal, operations, a vendor, a council) and they will bring
it, record their working answer with `answered-by: owner` and
`brought-by: <party>, by <when>` in the meta. The question is answered for the
round, and it waits in the decision packet (`references/decision-packet.md`)
until the owner records the party's answer at `/resolve-decisions`. It is never
asked again in a later round (§ Asking 7).

**Escalations are answered by their owner in person, never by a policy or by
whoever is acting.** An escalation is every kind marked `escalation: true` in
the contract's `decision_kinds`, and **the loop's escalation question** — the one its judge asks when the
loop would go round again at its cap (`escalation.md`), whatever kind its record names: a loop at its cap
waits for its owner, so a review that keeps failing can never run on unattended. Its kind is the loop's own
(`loop.kind`, an escalation kind of that lane). The cap is the loop's `max-rounds` (contract
`steps.<judge>.loop`) plus the rounds the owner granted (`extend`), its rounds counted as the judge counts
them (within the stage for a staged judge). A routine question asked in the cap round or in a granted round
stays routine; a question past the cap has no round to belong to and is an escalation. `prayog lint questions`, `prayog ask` and
the judges' `check_escalation` refuse an escalation answered any other way
(`policy-answered-escalation`) or labelled with a routine kind on a capped
loop (`bad-escalation-kind`).

When an agent stops on an escalation it posts the full body as a comment on
the pull request or ticket and mentions the team of the kind's `mention`
decider (the handle governance binds to it), writes the stop record, and
ends with a `Next:` line. The owner answers there; the answer is recorded
with `prayog ask record` (`answered-by: owner`) and committed; the agent re-reads
the record and resumes (fix-and-resume).

### Mid-build escalation kinds (build lane)

| Kind | Owner | Mentions | What it does |
|---|---|---|---|
| `spec-change` | tech-lead | design-decider | the signed spec is wrong or incomplete: the spec lane reopens (`/write-spec` revise → review → spec gate; a later step's upstream check refuses the merged spec `stale-upstream` once it changes); the build does not patch around it |
| `blocked` | tech-lead | design-decider | the task cannot go on until something else lands: `blocks` names the dependency (an item, a task, a pull request or a repo), not true / false (`unnamed-dependency`) |
| `reclassify` | product-manager | intent-decider | the item is another kind than triage recorded (a "bug" that is a feature): the owner moves it, and the walk continues on the new kind's path |

A build-lane question is recorded in the task record of the task that raised
it (`docs/spec/{id}/tasks/{task}.md`, same persisted shape). An unanswered
escalation or blocking question holds the wave: `prayog lint closeout` and the
integrate gate refuse `open-escalation` until it is answered.

## Fields to persist

| Field | Rule |
|---|---|
| question | the one-line question |
| scenario | the **When** line |
| example | the **Example to paste** paragraph |
| options | A/B/C, each with text, pros, cons |
| recommendation | option id **and why** (not the letter alone) |
| answer | the PM's words, or the chosen option's full text; empty until answered |
| answered-by | `owner`, `acting`, `policy`, or the checking role for a fact (§ Who answers); `owner` for every escalation |
| targets | the ids the question clears (§ Targets) |
| context-gap | the context part that would have answered it, for a kind that brings its context (§ Context gaps) |
| blocks | `true` / `false`; a `blocked` question names its dependency here instead |
| applies-to | the candidate `n` (or `n`s) the question is about, where the skill has candidates (readiness) |
| kind | the decision kind the question settles (`decision_kinds`; one per question), named when it is asked — a kind the asker's lane may ask (`bad-kind`). Who may answer: see § Who answers |
