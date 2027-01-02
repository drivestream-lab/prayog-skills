# 072. Seven guarantees, five places, sixteen situations

Settled 31 December 2026, by the person. The person asked for a builder requirement that starts from first principles and is greenfield, "so that we do not carry the dead code and weights", read the requirement on a card, and gave the order of work: a walk with the current skills; the builder's pull request updated "for the revamp that we discussed so that builder can build in parallel"; then the next walk with this refactoring. The change of constitution rules 13 to 15 was part of what the person read. Proposed by the thread that planned the split of the large command files, checked by the design lead against decisions 048 to 071 and by the reviewer of the build.

## Why

1. The cases are many and still leave gaps. 127 cases test the skills, the run list names 43 of them, and the skill that writes the requirements paper has none. Nobody can say why a given case is there or when there are enough.
2. The commands know the course of a paper only case by case. `next` has 1,868 lines. Of the 31 repairs between step 1.23 and the evening of 30 December, 22 touched `next` or `record`. Each repair added a special case, and each walk found another.
3. Every later lane would pay for both again.

## Choice

1. Everything that stays names one of seven guarantees: nothing is lost and nothing is made up; only the owner decides targets, limits, money and personal data; the goal can be reached; the next role can go on without guessing; it is clear what is in and what is out; nothing unchecked is used; the work comes to an end. What names none goes.
2. The course of a paper is one table of five places: make, check, settle, approve, done. The place is worked out from the run records and the text each time and stored nowhere. An event with no line in the table is refused.
3. `record` keeps its refusals in one table, each once, each for a guarantee: the owner's word, the reason for a change, the settlement, the tables, and what cannot be trusted.
4. `next` prints three lists: the step, what waits for an owner, and the approver's list.
5. A case tests one situation, a way a lane can break a guarantee. There are sixteen, listed in one file, and a test works out from that file and the formats which cases must exist. The product lane has 45.
6. The form of a paper is tested through the kinds of rule of the checker, not by a case for each line.
7. Names: a case is `<step>-<paper>-<situation>`, a test file is named after a command or file and its subject, never after a walk, a step or a date.
8. A later lane adds formats, skills and a line in the list of situations, and changes nothing in the commands. A made-up lane in the tests proves it.

## What this overturns

- **The command no longer proves a changed text harmless** (decisions 067, 069, 071). The exact repair with `Replace` and `With`, the note's rule copied word for word and the question taken word for word from an ask all go. A changed text gets the short check, always. One thing stays, as a definition and not as a proof: the text of a paper is what it says without its own status and without the status, the source and the decider of its answers, so an owner who confirms what the paper assumed changes nothing.
- **The writer's extra turn after a passing check goes** (decision 051). Notes stay on the approver's list. The list has force: once the approver has signed, a rule that a note suggests holds like a proposed rule of the paper, and the next role works from the paper and the list.
- **An ask no longer holds the next paper** (decision 065). A question with no answer at all holds at make. An ask or a question on a target, a limit, money, personal data or a confirmed answer holds the approval, and so do an assumed answer that belongs to another role and a `not-known` answer. All of them let the next paper start.
- **Constitution rules 13, 14 and 15.** A test goes only when its replacement is there and has been seen to fail on the same kind of fault. A planted case for each situation of a built lane, in place of one for each attribute. Of the 46 judgement lines of the formats, 29 will have no case of their own. A change that adds a way a guarantee can break adds a situation or a case, in place of a case with every change of a skill or a format.

## What the design lead checked, and what changed by it

The table and the guards were read against decisions 048 to 071 for a rule they would lose. Eleven points were raised and all were settled before this draft:

- An answer that is only assumed and belongs to another role still holds the approval. The first table would have approved a paper on a choice its owner never confirmed.
- "A word the paper cannot do without" became "a question with no answer at all", which a script can read (rule 5).
- Reviews are counted from the first handing over, or from the last pass, to the next pass, and the number stays the setting of EX-03.
- The definition of the text, above.
- The force of the approver's list, above.
- Guards that were missing: a settlement while a must fix has no `Settled`, a settlement not yet on record, a removed item, a moved or missing review, and a heavy point set by a reviewer's suggested rule.
- Everything `next` printed has a place in one of the three lists.
- A target nobody can judge is the situation `undecided`. The sound requirements paper holds something out of scope that a journey meets, so that a review that forces a rule there is a false alarm.

Not taken: a guard on the identity behind every run. The command cannot know who acts, and EX-05 checks the roles table alone, so the guard stays with settling, as it is today.

Added by the reviewer of the build, and taken: an ask that holds the approval stays in the review until its owner answers and only then enters the paper; an ask is known to hold the approval by its kind or by the place it quotes; after a pass or a settlement no change is recorded whose only reason is a point on the approver's list; and the pass mark of a run is fixed before the run.

Added after the agent walk on the build before the rebuild, which ran while the builder did the cases: the kind of an ask decides whether it holds the approval, not the place it quotes; every open ask waits under its owner in `next`, also one that holds nothing; `not-known` holds until the owner has answered, also when a settlement made it so; after a pass an owner's answer is a reason for a change only when it answers something that waited for that owner, or goes against the paper; and when nothing holds the approval `next` names the writing skill for the one act of setting the status, which the approver's signature makes true (AP-01). In that walk seven asks touched a target or a limit and none was a decision on it; an ask stood on the approver's list while `next` said there was nothing to do; and both papers passed with nobody having the turn to set the status. Asks that hold nothing get one turn together after a pass, with one check of the change, and after it such an ask starts no other; without this, ten small asks would mean ten turns and ten checks of a passed paper. By the proposing thread's account; the design lead did not read the walk's papers.

Corrected on 2 January 2027, after the first push of the commands was sent back, because the text of this decision and of the PRD was wrong or too short in three places. The reason a changed item must name depends on where the paper is: none before any review; a finding of the last look or a question before a pass; an order after a settlement, but only until the next recorded review, because the first wording had no end and stopped the lane when a closing check found a must fix; and after a pass an owner's answer, which for a target, a limit, money or personal data is the only reason. The reason stands in `against` of a tried row, beside what the item was tried against, and the rows of one run name it together, because one order or finding often changes several items. A settlement may name a new question, which the writer then adds. And a question that becomes confirmed drops the fields used for choosing without that being a change of the text, while its answer, and the options of an assumed or not-known question, are text.

Changed on 2 January 2027, by the person's word ("Okay, go ahead. Let's do that. Do a builder push."): an agent settles a paper once before its first recorded pass and once after it. Before, it was once for the life of the paper. Why: in the second walk on the rebuilt commands the brief passed, was mended when the requirements writer tried real cases, and two checks each found something new. The agent's one settlement had been used before the pass, so the lane stopped for a person over two small dated points. It still comes to an end (guarantee 7): two times at most, anything more is a person's, and a later pass gives the agent no further time.

## What is lost, said openly

Twelve skill cases of today are guarded by no case of the new list, among them: a brief that does not say why now or how often; a weighing that gives only gains; a requirement that names one party too few; a requirement that only restates a limit. Their format lines stay and the skills still say them. No planted case shows any longer that an agent catches them. Repetition and filler has no case either, and rule 20 stays as it is, because one fact in two places is how contradictions start.

## Evidence

The numbers under "Why" were counted at commit 67aa3c0c by the proposing thread. The design lead did not count them again. The loop that the proofs were built against is described in decision 071. That two walks of new items passed both papers and came to rest is in the reports of those walks.

## How it is built

In the person's order. An agent walk of the product lane runs on today's build while the builder does step 1.26, the cases and names. What that walk finds goes into step 1.27, the two commands, written new and compared once with the old tests before those go. Two pushes, so that a broken command can be told from a broken test. The builder runs no agents. The reviewer runs the 45 cases once each after 1.26, and after 1.27 replays the last two walks and runs the cases again. Then the next agent walk, with the new commands, and the person's own walk.

## Not known

Whether sixteen situations are the right sixteen: they come from the walks of one lane on a few made-up items. Whether the table holds for the solution lane, where a paper rests on more than one earlier paper. Whether an approver reads a long list.
