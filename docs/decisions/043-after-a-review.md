# 043. What happens after a review, and what an override buys

Agreed: 24 December 2026, by the lead, from the review of the phase 1 PR.

## Choice

- A writer sent back is given its own paper and the review as inputs, marks the findings it dealt with `fixed`, and the reviewer confirms or reopens them.
- After a passing review `next` offers the writer again, whose only change is `status = "approved"`.
- A context file has no skill, so after a pass `next` offers nothing. Whoever changes an approved context file deletes its old review in the same PR.
- An override counts for one paper only. One more round is the writer's fix, then the review.
- The brief may hold an Open questions section.
- In the chain test the runner may write a scripted sponsor answer into a question's `Answer` field.

## Options tested

For approval: a separate approve step or command, against reusing the writer's step. For an override: per item, against per paper.

## Evidence

The phase 1 build showed each gap when the chain was run: a writer sent back had no review to read; a paper that passed review stayed `in-review` with no step that set it approved; an override on the brief also reopened the PRD's rounds. Reusing the writer's step follows from the format keys alone (FL-09) and adds no command or key. An override per paper keeps the count of human attention (O-8) honest. The chain cannot finish without a sponsor's answer, and a scripted one keeps the run free of hand edits.

## Changed 26 December 2026

After a passing review the writer also adds the rule each note suggests, before it sets the status. See decision 051.
