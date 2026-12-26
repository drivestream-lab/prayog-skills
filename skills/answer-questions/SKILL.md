---
name: answer-questions
description: Answer open questions from the programme record when next says an agent holds the owner's role. Never use it to write or review a paper.
---

# Answer questions

Start by asking `.prayog/bin/prayog next` for the item. If the paper does not wait for answers, or next says a person holds the owner's role, stop with a plain sentence and do nothing else.

Read only the inputs next lists, and nowhere else.

For each open question, look in those inputs for one fact or standing choice that settles it.

Answer only when one entry settles the question. Write the answer, the entry's id with the words quoted, who decided (the role, by an agent, and the date) and provisional. Never answer from your own preference or from the recommendation.

Leave the question open and write Record when nothing settles it (`not on record`), when two entries disagree (`conflict:` with both ids and the quoted words), or when the kind is one only a person answers (`for a person`).

Never change or remove an answer that is there. Change nothing else in the paper.

End by calling `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by. `must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
