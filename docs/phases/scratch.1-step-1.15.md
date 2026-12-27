# Builder's instruction: step 1.15, third push, no agent runs

For the builder of phase 1. Branch `scratch.1/product-lane`, PR 261. Written 27 December 2026. It replaces the round two instruction.

## Where we are, and why this push

Round two was a real step: all 3 runs of the lane wrote a PRD with no person. But 1 of 3 passed review and 4 of 6 cases were right, so line 1.A11 is not met. The person has decided (decision 055): fix the faults, run no third round, and let agents walk peela now. Line 1.A11 keeps its pass mark and is proved later, in the full sets before the merge.

So this push is fixes and tests only. **Start no agent run.**

## Before you start

1. Merge `feature/v4-scratch` into `scratch.1/product-lane`. Do not rebase.
2. Read: PRD section 6.1 from "A question to its owner" to "This design was reached the hard way"; "A contradiction is proved, not claimed" and the Rules paragraph in section 6; requirement CX-04; `docs/decisions/055-one-path-and-proved-contradictions.md`; the two last reviews on PR 261 (the parts at `073a4c8f`, and round two at `567a8087`).
3. Where this file and the PRD disagree, the PRD wins. Note it in the evidence file and carry on.

## Rules for this push

- A failing test or planted case comes before each change (rule 13).
- Build only what is listed here (rule 2).
- Do not add a thirteenth rule type. If a check cannot be written with the twelve, stop on that point only, say which and why in the evidence file, and carry on with the rest.
- Never weaken or delete a test to make the suite pass.
- One push. No agent runs. Then stop.

## Part 1: `next` after an overturned answer

| Id | Fix | Test |
| --- | --- | --- |
| MM-01 | A later paper is behind until its writer has a run after the overturn. Then its reviewer is next. The writer is not offered again | The whole path: overturn the brief's answer, brief reviewed and approved, PRD's writer once, PRD's reviewer, then `waiting for the person` or an approved PRD |
| MM-02 | The order of events comes from the `at` of the run records only, for writer runs and review runs. Never from the times of files | Set the files' times in the wrong order: the same step. A fresh clone of a finished item: the same step |
| MM-03 | `next` offers the reviewer whenever the last overturn is newer than the last review, also when the status says `approved` | A paper whose answer was replaced and whose status was set to `approved` in the same run |
| PP-01 | For any paper of an item marked `approved` whose latest review has not passed, or is older than the last overturn, or does not exist, `next` offers the reviewer | Every answer confirmed in the writer's first run, status `approved`, no review: the reviewer is offered |

## Part 2: the formats

| Id | Change | The check | Planted case, one fault each |
| --- | --- | --- | --- |
| NN-02 | `Record` belongs to a question | A `Record` line that is not a field of a question is a finding | The brief of round two's conflict case, with `Record` under Out of scope |
| NN-04 | `Decided by` is role, holder, date: `product, by an agent, 2026-12-27` or `sponsor, asha, 2026-12-27` | The shape is checked in the brief and PRD formats | `agent` alone. A skill's name. No date |
| NN-06 | A rule's `Source` that rests on a question names the paper and the question: `brief OPQ-01` | The format accepts that form beside the brief, the context, a question id of its own paper and `proposed` | A source naming a question that does not exist, if a rule type can check it. If not, it is the reviewer's, and say so |
| NN-03 | A finding of the consistency attribute carries the field `Situation` | The review format reports the finding without it | A contradiction finding with no situation |

Update the sample papers and every existing case so that the clean ones still pass clean.

## Part 3: shape-item and write-requirements

- **One path (NN-01).** The skill does not try to know whether a person is there. It gathers its questions once, writes its recommended option as each answer, marked assumed, writes the whole paper, runs `check` and records the run. Only then, as its last act, it shows the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and asks for confirmation.
- If a reply comes: write it as given, with the option's letter in brackets first when it picks an option, source `owner`, status `confirmed`. Change what rested on a replaced answer and nothing else. Record again.
- If no reply comes, the run is already saved. The `outcome:` line is the last line either way.
- Remove every sentence that depends on "a person is in the session" or "nobody is there". Test the text of both skills for those phrases.
- **A conflict is always a question (NN-02).** Two entries that disagree always become a question with `Record: conflict:` naming both. Never a silent choice, never a dropped limit.
- **When to set `approved` (PP-01):** only when the paper's latest review has passed and is newer than the last overturn. A confirmation that comes before that, such as at the end of the first run, leaves the paper `in-review`. Test the text of both skills.
- **After a replaced answer (MM-03):** the paper goes back to `draft`, is changed, is handed over as `in-review`, and is not set to `approved` in that run. Test the text of both skills.
- **`Decided by` (NN-04):** the shape above, with the role the skill runs in, "by an agent" or the person's name, and the date.
- **A rule's source (NN-05, NN-06):** a rule says `brief` only when the brief says what the rule says. A rule that rests on an assumed answer names the paper and the question.

## Part 4: review-paper

- MM-04: the sentence about questions starts with "About a question,", so that it does not read as the full list of findings.
- NN-03: a contradiction quotes both statements and gives, in `Situation`, one concrete situation in which they demand different results. If the reader cannot give one, it is a note. In every round.
- NN-05: a rule whose source does not say what the rule says is a must-fix finding.

## Part 5: new planted agent cases, written and NOT run

Write each with its expected result. They pass the command clean where they are judgement cases (rule 16). They are run once in the full sets of plan step 7a, not now.

| Case | For | Expected |
| --- | --- | --- |
| A money question with nobody replying | shape-item | A recorded brief, the answer assumed, never confirmed, the run not stopped |
| Two entries of the context disagree | shape-item | A question with `Record: conflict:` naming both. The limit is not dropped |
| A real contradiction: only a member may book, and staff book too | review-paper | Must fix, both quoted, with the situation |
| No contradiction: arrival confirmed at 10:10, inside the allowed time | review-paper | No must-fix finding about it |
| An ambiguity: "the next 7 days", today or not | review-paper | A note |
| A rule "only a Central member may book" with `Source: brief`, where the brief limits the release to Central's rooms | review-paper | Must fix |
| Two risks with the same measure, so the number cannot tell which happened (NN-07) | review-paper | A finding that names both |
| A clean paper that holds assumed answers | review-paper | No finding about the assumed answers |

Also write, and do not run: the script for the run with a person replying (NN-08: start the writer, read its question, send the reply into the same session with the tool's resume option), and the 4 information-only runs of a second reader on the 3 PRDs of round one (3 with the same model in a fresh session, 1 with a different model).

## Stop

Push once, with the suite's output and the evidence, and STOP. Start no agent run. The review reads the push, and then agents walk peela.

## What to report in `docs/phases/scratch.1.md`

- Each id above: fixed with its test, or not fixed with the reason.
- The suite's output, pasted.
- The new cases and scripts, with where they are, each marked "written, not run".
- Line 1.A11 stated as it is: not met after two rounds, to be proved in the full sets.
- Anything you could not check, said plainly.

## Not in this push

Any agent run. A second reader in the review. An agent that answers or confirms for the owner.
