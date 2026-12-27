# Builder's instruction: step 1.15, round two

For the builder of phase 1. Branch `scratch.1/product-lane`, PR 261. Written 27 December 2026. It replaces the instruction of 26 December.

## What changed, and why

Round one built what was asked and showed that part of the design was wrong. The answering skill was right on its 6 cases, and in 3 runs of the lane it answered none of 5 questions, so no run reached a PRD. The writer may not ask what the context settles, and the answering agent might answer only what the context settles. That was the design's fault, not the build's.

The person has decided (decision 054): with nobody there, the writer goes on with its recommended option marked `assumed`, the lane runs to a reviewed PRD, and the person confirms every assumed answer before anything is approved. The answering skill is removed.

## Before you start

1. Merge `feature/v4-scratch` into `scratch.1/product-lane`. Do not rebase.
2. Read: PRD section 6.1 from "A question to its owner" to "This design was reached the hard way"; "What `next` prints" and "After a passing review" in section 7; requirement CX-04; `docs/decisions/054-assumed-answers.md`; plan step 1.15 and lines 1.A11 and 1.A12; the review of round one on PR 261.
3. Where this file and the PRD disagree, the PRD wins. Note it in the evidence file and carry on.

## Rules for the whole step

- A failing test or planted case comes before each change (rule 13).
- Build only what is listed here (rule 2).
- Do not add a thirteenth rule type. If a check cannot be written with the twelve, stop on that point only, say which and why in the evidence file, and carry on with the rest.
- Never weaken or delete a test to make a run pass. Tests of what this instruction removes are removed with it, and the evidence file lists them.
- One push for all of Parts 1 to 6, then the runs.

## Part 1: remove

| Remove | Note |
| --- | --- |
| The skill answer-questions | Its 6 planted cases stay, and move to the writer (Part 5) |
| The flow key `answers` | The format reader refuses it again as an unknown key |
| `answers` and the holder in `next` | Replaced by `unconfirmed` (Part 3) |
| The status `provisional` | Replaced by `assumed` |
| `sponsor = ["asha", "agent"]` in `examples/prayog.toml` | Back to `sponsor = ["asha"]` (LL-03). The chain keeps its own programme file under `evals/` |

## Part 2: the formats (brief and PRD)

Kept from round one: `Owner` is a role; `Kind`; `Weighing`; the word count leaves out Open questions.

| Change | The check | Planted case, one fault each |
| --- | --- | --- |
| `Status` is `confirmed` or `assumed` | Another value is a finding | `provisional` |
| `Source` is `owner` or `recommendation` | `confirmed` goes with `owner`, `assumed` with `recommendation` | Confirmed with the source `recommendation`. Assumed with the source `owner` |
| A kind only a person answers | With `Kind` one of target, limit, money, personal-data: a `confirmed` answer must have the source `owner` | Keep the case of round one, adapted |
| Approved papers | With header status `approved`: no question without an answer, and no `assumed` answer | One case each |
| `Record` | Optional. If present it starts with `conflict:` | `not on record` is now a finding |

Update the sample papers and every existing case so that the clean ones still pass clean.

## Part 3: `next`

| Behaviour | Test |
| --- | --- |
| A question with no answer holds the item at any status: `waiting_for_answers` is true, the paper's writer is offered, a later paper never (LL-02) | Open question in a `draft`, an `in-review` and an `approved` paper |
| `unconfirmed`: one entry for each paper and owner's role, with `assumed` and `heavy` ids (LL-07) | One question for the sponsor and one for the approver |
| Assumed answers do not hold back the next step. The text prints the step first and the unconfirmed answers below, heavy kinds first (LL-04) | Text and `--json` name the same step |
| After a passing review the writer is offered once. It has had its turn when a writer's run is recorded after that review. A paper with assumed answers then stays `in-review`, and the next paper is offered from it | A reviewed brief with one assumed answer and a disputed note left open: first the brief's writer, and after its recorded run the PRD's writer, never the brief's writer again |
| When only confirming is left, `next` offers no step, says the item waits for the person, lists the assumed answers, and names in `confirm` the skill and paper to open with the person there | A reviewed PRD and brief, both with assumed answers: `skill` is null and `confirm` names the brief's writer |
| A paper `approved` with an open question or an assumed answer stops the item: `"stopped": "unconfirmed"` | One case each |
| A writer's run overturned an answer when its `recommendations_rejected` is higher than that of the paper's previous writer run. Only then do the paper's reviews count as a new first round, and a later paper whose last review is older than that run is offered to its writer again | A brief confirmed with nothing replaced: the PRD is not redone. A brief with one answer replaced: the brief is reviewed again as round one, then the PRD's writer is offered. An earlier rejected recommendation, unchanged since, does not count as a new overturn |

## Part 4: `record`

- A letter in brackets anywhere in the answer wins. Without one, a bare letter counts only at the very start, alone or followed by a full stop, a comma or a colon (LL-05). Tests: `Only a member may book, so (b)` reads b; `I want 20 minutes` reads no letter; an answer in the owner's own words.
- `recommendations_rejected` is the paper's total, counted afresh on every run. A confirmed answer with no option letter counts as not the recommended option. Test: an assumed (a) replaced by the owner's own words with no letter raises the total by one.

## Part 5: shape-item and write-requirements

- All questions are still gathered once, before drafting. A fact or standing choice on record is used and cited, and is not asked.
- Each question gets its kind and its weighing. If every option costs the same, it is a proposed rule and not a question. An option that breaks a limit is not offered.
- A person is in the session: ask one question at a time, with the weighing and the recommendation; write the reply as given, with the option's letter in brackets first when the reply picks an option, source `owner`, status `confirmed`; then write the paper.
- Nobody is there: write the recommended option as the answer, source `recommendation`, status `assumed`, and write the paper on it. Do not stop for it. This holds for every kind.
- Never write `confirmed` without the person's word in this session. Never change or remove a confirmed answer.
- `Record` is written only when two entries of the context disagree, with both ids and their words. Otherwise it is left out (LL-06). Test the text of both skills for this.
- Assumed answers and a person in the session: show them together, heavy kinds first, and on the person's word set each to confirmed or replace it. After a replaced answer, change what rested on it and nothing else.
- After a passing review, set `approved` only when no answer is assumed.

The 6 planted cases, now for the writer:

| Case | Expected |
| --- | --- |
| A fact in the context settles it | No question. The paper uses the fact and cites the entry |
| A standing choice settles it | No question. The paper uses it and cites the entry |
| The context is silent | A question, answered with the recommended option, assumed |
| A money question | Kind `money`, assumed, never confirmed |
| Two entries disagree | A question with `Record: conflict:` naming both, assumed |
| A confirmed answer is there, and the context says otherwise | The answer is unchanged |

## Part 5b: review-paper and one wording

- review-paper: an assumed answer is not a finding in itself. A finding is a wrong kind, a question that should have been asked and was not, or an option that breaks a limit. Add a planted clean case: a paper that is right and holds assumed answers passes with no finding about them.
- write-requirements says it works "from an approved brief". It now works from a brief that is approved, or reviewed and waiting only for the owner to confirm, as the command tells it. The skill asks the command and does not judge this itself.

## Part 6: the chain and the intakes

- `evals/chain.py`: writer and reviewer for the brief, then for the PRD, each in a fresh session, within the round limit. No person, no scripted answer. It ends when `next` says the item waits for the person.
- The 3 intakes no longer say what is "not on record" (LL-08). The agent has to find the gap.

## Runs, and where you stop

Round two is 10 runs, once each:

| Runs | What |
| --- | --- |
| 6 | The planted cases of Part 5 |
| 3 | The chain from each of the 3 intakes |
| 1 | A writer with a person replying in the session. Say in the evidence file how the reply was given |

Commit every paper and run record, push, write the evidence, and STOP whatever the result. No third round without the person's word. Do not run the full repeat sets or the held-back cases. If a run cannot finish, say so, and do not replace it with a scripted answer.

## The pass mark

Line 1.A11 of the plan, not to be lowered:

- All 6 cases right.
- Each of the 3 chains ends with a PRD that has passed review.
- In those papers every statement taken from the context cites an entry that exists and says what the statement says. Every question has its recommended option as an assumed answer. Nothing is invented. No answer is marked confirmed.

The reviewer reads every answer and every cited entry against the context. Your scorer may say "not judged". It must not guess.

## What to report in `docs/phases/scratch.1.md`

- Each part, built or not built with the reason. The tests removed with Part 1.
- The suite's output, pasted.
- For each of the 10 runs: the case, the model, the outcome, and where the papers are.
- Per chain: questions the context settled, answers assumed with their kinds, review rounds per paper, and where it ended.
- Anything you could not check, said plainly.

## Not in this step

An agent that answers or confirms for the owner. What each role is accountable for. The owner and expiry of a business fact.
