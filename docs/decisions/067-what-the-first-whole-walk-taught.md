# 067. What the first whole walk after the two trials taught

Settled 29 December 2026. One whole walk was run on the harness of step 1.22, with agents in every role. It ended at the brief: two reviews sent it back, with 4 and then 1 must-fix findings, and no requirements paper was written. The person saw the gaps sorted by where each is mended and said to pass the instruction to the builder. Proposed by the reviewer, checked by the design lead.

## What held

By the reviewer's account step 1.22 works in most places. The first review found 4 must-fix findings where the walk of the same item before found 19. The design lead did not read the walk's papers.

## Choice

1. A new or changed limit, behaviour, requirement or rule is tried by its writer on a concrete case and read against the answers it touches, and `record` demands the row.
2. A reviewer may write the exact words of a repair when the recorded answers settle it. When the writer puts in exactly those words and nothing else changed, the paper passes without another review.
3. A confirmed question keeps its answer, in full words, and not its options and weighing. `record` keeps those.
4. "Open, and the owner agreed to go on" is the status `agreed-open`, with what holds meanwhile and when it is looked at again. It is never saved as confirmed.
5. The brief holds only what the sponsor judges by. The product role's own rules, and questions that cannot change an expectation, a limit or whether to do the work, are one line each with the status `later`, and the requirements paper must carry them.
6. `next` says first which answers are missing, then the step, then what holds approval and who approves.
7. `check` counts the whole file, and its questions apart.
8. Nothing is written for the reviewer outside the paper.

## What this changes in earlier decisions

- Point 2 changes when a paper passes (decision 043 and EX-03): a pass may now follow a writer's run that the command has proven to be the reviewer's words and nothing else.
- Point 3 takes back the line of decision 065 that a question asked with options keeps them.
- Point 4 replaces the line of decisions 065 and 066 that the owner's yes to go on is a confirmed answer.
- Point 5 narrows the behaviour section of decision 060 to behaviour that was given, and takes the "detail inside a set target" of decisions 060 and 062 out of the brief's questions: it is a `later` item.

## Evidence

- Point 1: four of the five must-fix findings were a new rule or example that went against an answer already confirmed. The ids it touched were named beside it, and nobody had tried it on a case.
- Point 2: in three runs (the walk before, the trial of the requirements skill, this walk) one small fault brought in by a fix stopped the paper at its last review.
- Point 3: the brief grew from about 8,500 to about 16,000 words in four versions. Questions were 65% of it, and 28 of the 31 questions that held options were already confirmed.
- Point 4: sixteen open decisions were marked confirmed, `next` did not list them, and the reviewer did not notice. The builder had built what decisions 065 and 066 asked for.
- Point 5: 46 of 69 questions could not change what the sponsor judges by, and 22 of 32 behaviours were the product role's own rules. Two of the five must-fix findings were about such rules.
- Point 6: `next` named the review while an answer on personal data was only assumed, and the product role could not find out who approves.
- Point 7: `check` printed 5,637 words for a file of about 16,000.

## Why this way

- Point 1 is data for `record` and not a line in a skill, for the reason of decision 066: a step that only asks for output was skipped six times. The command can see which items changed, so it can demand a row for exactly those. It cannot see whether the trial is honest, and that stays the reviewer's.
- Point 2 does not lower the bar. The fault is repaired, and the proof that nothing else changed is a checksum, which is stronger than a second reading. The reviewer may not write into what an owner owns: an expectation, a limit, the appetite, a confirmed answer, a given behaviour, or a question on a target, a limit, money or personal data. The design lead added the confirmed answer and the given behaviour to the reviewer's list, because `record` would refuse those words as a lost answer and the paper would be stuck, and added a way to say that words are taken out, because the most frequent repair so far was to remove a sentence nobody had asked for.
- Point 3 keeps the options on a question that is `agreed-open`, `not-known` or `assumed`. Its decision is still ahead, and whoever takes it needs them in the paper. This was the design lead's choice between that and moving them to the run record too, which would leave nobody able to bring them back.
- Point 4 keeps the conditions of decisions 065 and 066: a person's yes on a target, a limit, money or personal data, something the next role can build from meanwhile, and a brief that still holds what the sponsor can judge by.
- Point 5 needs no judgement to check, because each behaviour names its source and each question its owner. A question the writing role owns can only be `later` in the brief: if its answer changed what the sponsor judges by, its owner would not be the writing role.

## What was not done

- No planted case is added. Two judgement cases take the place of two script cases, whose faults are tested word for word by unit tests. Rule 13 asks for a planted case for every attribute, and the person asked that the cases do not grow for now. The builder's evidence file names, for every new rule of a format, the test that triggers it.
- No word limit returns (rule 20). Points 3 and 5 take out what does not belong, and the count is printed.
- The requirements paper gets no rule of its own on what it may ask. Nothing has shown the need.

## Not known

Whether the brief now comes to rest. No requirements paper has been written from a walked brief since the rewrite. The numbers are from one walk on one item with one model.
