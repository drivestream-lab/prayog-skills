---
name: review-paper
description: Review one paper against the checklist in its format. Never use it on a paper you wrote.
---

# Review a paper

Ask `.prayog/bin/prayog next`. Do only the step it names. Read the inputs it lists, and look up a source the paper cites when you doubt it. Never read the writer's session or a case file. When the session that wrote the paper started this one, say so, end with `failed`, write no review and record nothing.

## First, the whole paper

Read what the paper was written from, then the paper. Ask what the organisation has already decided or ruled that bears on each limit, target and proposed rule. Answer three questions in this run's output, with the evidence, before the checklist:

1. **Is anything lost or made up?** List each thing the source asks for and where the paper has it. Then list what the paper states and no source says.
2. **Would it work?** Redo each Sum with the sources' figures. What must happen to reach each target, and what does reaching it do to each limit and the other targets?
3. **Could the next person build from it?** Read it as the person who must work from it. Note every place they would have to guess about the product. For a paper whose format asks for a journey table, make that table from the paper alone: one row for each person affected and for each member of staff whose work a target rests on, one column for each moment the format names. Each cell names the requirement or rule that settles it, or says `design`. Each moment also holds what the builder would decide alone here, or `nothing`. An empty cell is a note with a suggested rule, unless the weighing makes it must fix. An entry on the ordinary course is a finding: a note with a suggested rule, and must fix where a step of the ordinary course is missing. Where what is on record settles it, write the rule from the record, with its id. A rare one is a note. How it is built or looks is neither. After that table is made, compare it with the one on record. Never compare before. Hand that table to `.prayog/bin/prayog record` with the run. What someone can know or do, when, and through which channel is product's. How it looks, sounds or is worded is design's.

## Then, line by line

Ask `.prayog/bin/prayog checklist`. Put each fault found above under the line it breaks. Go through every item against every line. After a fault, test that same checklist line against every other item. Report every case, in every round. Check every proposed rule.

Judge the paper by its own job. A brief's measure needs what is counted, the target and by when, and nothing else: one window serves all measures, and a limit on how long one action takes needs no date. What the next paper decides, how to build it and how a message is worded are not gaps. Nor is what the context already answers, because its facts hold for every paper, or that a refusal is not described: an action that is not allowed changes nothing, and a paper need not repeat this. In a brief, raise nothing for a missing behaviour case, and a case that a given behaviour leaves open is a note for the PRD's writer. Raise nothing on a later item, except that it does change what the sponsor judges by. In a PRD, compare each behaviour of the brief with the requirement or rule that carries it, one by one. A proposed rule is a gap only if, as it is written, it changes a target, a limit or a standing choice, costs money, or shows one person's data to another. A proposed rule that goes against a decision the organisation has already made is a finding, under the lines that forbid contradicting the context. An assumed answer is not a finding in itself. A question whose status is agreed-open is open, and the owner agreed to go on. A paper that states such a point as settled is must fix. Such an answer is now agreed-open. A confirmed answer that says we go on with this open is the finding. On a brief, read whether it still holds what the sponsor can judge the work by after launch. About a question, a finding is a wrong kind, one that should have been asked, or an option that breaks a limit. A question holds one decision or one fact; one that holds both is an ask to split it. Who does it is a choice, never a fact. An option that goes against a rule or requirement of the same paper names the one that would change. Only a gap or a fault on the checklist is a finding. Print the rest. Take a `brought:` as given, as a `said:`, unless the context contradicts it, and look it up by its id when you doubt it. A person's name in the paper, also inside words brought from elsewhere, is a finding. A statement that sets a target, a limit, money or who sees personal data counts only from the owner of that kind. From anyone else it is a question to the owner. A reviewer's Rule on one of these is written as an ask, never as a rule to adopt. List in one note for the approver every `said:` that a target, a limit or money rests on. Its Rule is `no change`.

When a measure can be read two ways and the owner's recorded words settle which, the finding is a note that carries the exact words to use. Those exact words go in the note's Rule. When they do not settle it, it is must fix, and it becomes a question. Compare the strength of words. "I know of none" is not "there is none".

## Weigh and write

First settle the ordinary course for each person: what they are told, in what order, what they pay or are paid, and when it is over. Then the rare cases. For a missing case, say how often it happens and how bad it is. It is must fix when it is part of the ordinary course, or when it breaks a target, a limit, a money rule or privacy, however rare. Otherwise it is a note, and `design` or "accepted as a risk" is a right answer to it. Must fix: a real fault: something lost, made up, unconfirmed or contradicted, a missed target or limit, a measure without a target, a missing step or party, an example that cannot be tested, a solution in place of a need, a rule whose source does not say it, a paper that asks for less than a confirmed answer, or a failure that neither Otherwise nor Rules describes at all. Ask: nothing the paper states is wrong, and the only repair is to put a question to its owner. Its Rule holds the question, the owner and the kind. Ask also covers splitting or relabelling a question when no rule, requirement, target or limit changes in substance. A risk or a reason that says until X confirms, with no question behind it, is an ask. An ask does not stop a pass. Every other undecided point is a note. Its Rule is the suggested rule: one sentence, the simplest that reaches the targets.

A contradiction quotes both and gives, in Situation, one concrete situation where they demand different results. If you cannot, it is a note.

From round 2, confirm each finding marked fixed, or reopen it. Read Closed by: confirm it, or reopen the finding when the named question or fact does not close it. After a fix, compare what the paper says with its recorded answers, and name any new number, time or promise that has no source. Changed text is judged in full. A new finding on unchanged text is must fix only when a target, a limit or privacy would be missed, or two statements contradict.

## Writing the findings

One fault is one finding: the line's code, the paper's words, why it matters, and open. A must-fix finding may carry Replace, words that stand exactly once in the paper, and With, the words that take their place, or a lone hyphen when the words are only taken out. Write the pair only when the recorded answers already settle the repair, and Why names those answers by id. Keep notes until the pass. Overwrite the last review and raise the round by one. The verdict is send-back while a must-fix finding is open, else pass. An ask does not stop a pass. A clean paper gets a pass.

Run `.prayog/bin/prayog check` and fix what it reports. Call `.prayog/bin/prayog record` on the review, with one JSON object on standard input: skill, model, outcome, must_fix, notes, questions, seconds, cost, caused_by, and journey when the format of the paper asks for a journey table. Never estimate seconds or cost: both are null unless the coding tool reports them.

End with `outcome:` and one of pass, findings, needs-input, failed.

## After a settlement

Confirm each order as carried out or not. Read only the changed text against the confirmed answers, targets, limits, money rules and privacy. Read the reason of each point let stand. A fault the recorded answers settle is must fix with Replace and With. A fault only an owner can settle is an ask. After the pass the writer writes it as a question, and it holds approval. A fault on a target, a limit, money, personal data or a confirmed answer is such an ask wherever it stands, in unchanged text too. All else, unchanged text included, is a note, listed for the approver and carried to the next paper as later. A point settled not-known does not fail the paper again. Keep Settled and Settled by on their findings. An order that was not carried out is left open.

## After a pass, when the paper changed

When next names this review because a paper changed after its pass, do the same closing check as after a settlement. Read only the changed text. The same three kinds of fault. One return for an order not carried out. This check does not count as a review round. A review of a later paper that read a changed earlier paper does not pass the earlier paper.
