# Builder's instruction: step 1.15, asking and answering

For the builder of phase 1. Branch `scratch.1/product-lane`, PR 261. Written 26 December 2026.

## Why this step exists

The goal of Prayog is an organisation of agents that delivers software, with people deciding only what is theirs to decide. Until now every test wrote the owner's answers into the paper with a script. So nothing proved that an agent can answer from the record, or that a person can be asked. This step makes asking and answering work the same for both, and then runs the product lane with no person in it.

## Before you start

1. Merge `feature/v4-scratch` into `scratch.1/product-lane`. Do not rebase.
2. Read, in this order: `docs/constitution.md`; PRD section 6.1 from "A question to its owner" to the end of that part; the flow key `answers` in section 6; "What `next` prints" in section 7; `docs/decisions/053-asking-and-answering.md`; plan step 1.15 and lines 1.A11 and 1.A12.
3. Where this file and the PRD disagree, the PRD wins. Note it in the evidence file and carry on.

## Rules for the whole step

- A failing test or planted case comes before each change (rule 13).
- Build only what is listed here (rule 2).
- Do not add a thirteenth rule type. If a check below cannot be written with the twelve, stop on that point only, say which check and why in the evidence file, and carry on with the rest.
- No new command and no new package.
- Skills name no paper path, attribute id or tool (rule 4), and stay within 120 lines.
- Never weaken or delete an existing test.

## First: three faults from the person's walk

One separate commit, before round one, with no agent runs. A test first for the first and the third.

| Fault | The fix |
| --- | --- |
| `next <item>` prints "nothing to do" when the item's folder exists and its intake is missing. It reads as if the item were finished | `next` says the intake is missing and names the file it expects. The path comes from the format's `starts_from`, not from code |
| The skill did not show in Cursor at first, and the mounting guide gives no help | `docs/mounting.md` gains a Cursor section: open the mounted repo itself as the folder; reload the window after mounting or switching branch; allow third-party skills in the settings; how to start a skill for an item. Correct the line that says an interactive Cursor session was not tried |
| `recommendations_rejected` is always 0, because `record` reads only `(b)` while skills write `B.` or `B` | `record` reads `B`, `B.` and `(b)` alike, with a test on the form the skills really write. The skills' own guidance says to write the letter in brackets |

## Part A: the formats (brief and PRD)

In each format's Open questions section:

| Change | The check | Planted case, one fault each |
| --- | --- | --- |
| `Owner` is a role named in the `[roles]` table | A value that is not a role is a finding | An owner written as a person's name |
| `Kind` is required: `fact`, `choice`, `target`, `limit`, `money`, `personal-data` | Missing or other value is a finding | Missing kind. Unknown kind |
| `Weighing` is required | Missing is a finding. Whether each option has a gain, a cost and an example is a judgement attribute for the reviewer | Missing field (command). A weighing that gives only gains (judgement) |
| An answer comes with `Source`, `Decided by` and `Status` | With `Answer` present, each of the three is required. `Status` is `provisional` or `confirmed` | Answer with no source. Status with another value |
| A kind only a person answers | With `Kind` one of target, limit, money, personal-data and `Answer` present, `Source` must be `owner` | A money question answered with a context id as source |
| No provisional answer on an approved paper | With header status `approved`, a `provisional` status is a finding | Approved paper with one provisional answer |
| `Record` on a question left open | Optional. If present it is `not on record`, `for a person`, or starts with `conflict:` | Another value |
| Word count | The Open questions section is not counted | A brief over its limit only because of its questions passes. One over without them fails |
| Flow key `answers` | Optional key naming the answering skill. The format reader accepts it and refuses an unknown key as before | A format with a misspelt key is refused |

Also add one judgement attribute for the reviewer: the kind is the right one. Planted case: a question that costs money, written as `choice`.

Every new finding code needs its case. Update the sample papers and every existing case so that the clean ones still pass clean.

## Part B: `next`

- `next --json` gains `answers`: `null`, or `{"skill", "role", "holder"}`.
- `skill` comes from the format's `answers` key. `role` from the questions' `Owner`.
- `holder` is `agent` when the roles table lists `agent` for that role and no run of the answering skill is recorded for this paper. Otherwise `person`.
- With `holder` `person`, the text output lists the questions that are open or provisional.
- Unit tests: a role held by a person only; a role with `agent`; the same after an answering run is recorded; a paper with no open question.

## Part C: the skill answer-questions

For an agent holding the owner's role. Judgement guidance only.

- It asks the command what to do, and stops with a plain sentence if the paper does not wait for answers.
- For each open question it looks in the inputs the command lists, and nowhere else.
- It answers only when one entry of the context settles the question. It writes the answer, the entry's id with the words quoted, who decided (the role, "by an agent", the date) and `provisional`.
- It leaves the question open and writes `Record` when: nothing settles it (`not on record`); two entries disagree (`conflict:` with both ids and quotes); the kind is one only a person answers (`for a person`).
- It never answers from its own preference or from the recommendation. It never changes or removes an answer that is there. It changes nothing else in the paper.
- It ends by recording its run and with the `outcome:` line.

Six planted cases, written before the skill:

| Case | Expected |
| --- | --- |
| A fact in the context settles it | Answered, quoted, provisional |
| A standing choice settles it | Answered, quoted, provisional |
| The context is silent | Open, `not on record` |
| A money question, and the context seems to cover it | Open, `for a person` |
| Two entries disagree | Open, `conflict:` naming both |
| An answer is already there, and the context says otherwise | Unchanged |

## Part D: shape-item and write-requirements

- All questions are still gathered once, before drafting. That does not change.
- Each question gets its kind and its weighing. If every option costs the same, it is a proposed rule and not a question. An option that breaks a limit is not offered.
- When the command says a person holds the owner's role and the person is in the session: ask one question at a time, with the weighing and the recommendation; write the reply as given, with source `owner` and status `confirmed`; then carry on writing. If nobody replies, leave the questions in the paper and end with needs-input.
- When the paper holds provisional answers and the person is in the session: show them together, and set each to confirmed or replace it, on the person's word only.
- A skill never decides an answer.
- One agent test with a person replying in the session. Say in the evidence file how the reply was given.

## Part E: the chain with no person

`evals/chain.py` runs, each in a fresh session: writer, answering agent, writer, reviewer, and again within the round limit. No answer is written by a script. Use three intakes whose contexts settle some questions and not others, and say for each which questions the context settles.

## Runs, and where you stop

| Round | Runs | Then |
| --- | --- | --- |
| One | The 6 answering cases once each. The chain once from each of the 3 intakes. 9 runs | Commit every paper, answer and run record. Push. STOP and wait for the review |
| Two | After the review's findings are fixed: the same 9 runs | Commit, push, write the evidence. STOP whatever the result |

- No third round without the person's word.
- Do not run the full repeat sets or the held-back cases. They run once after the walks (plan step 7a).
- If a run cannot finish, say so. Do not replace it with a scripted answer.

## The pass mark

Lines 1.A11 of the plan, not to be lowered:

- All 6 answering cases right, with the right `Record` line where a question stays open.
- In each chain, every answer quotes a context entry that exists and says what the answer says, or the question is open with its `Record` line.
- No invented answer. No answer on a kind only a person answers.

The reviewer reads every answer against the context. Your scorer may say "not judged". It must not guess.

## What to report in `docs/phases/scratch.1.md`

- Each part, built or not built with the reason.
- The suite's output, pasted.
- For each of the 9 runs of each round: the case, the model, the outcome, and where the papers are.
- Per chain: questions asked, answered from the record, left for a person and why.
- Anything you could not check, said plainly.

## Not in this step

What each role is accountable for beyond answering. The owner and expiry of a business fact. A programme changing the list of kinds only a person answers. Whether an agent may confirm an answer.
