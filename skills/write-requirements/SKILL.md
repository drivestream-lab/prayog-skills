---
name: write-requirements
description: Write the requirements paper from an approved brief. Use when next names this skill. Never use it on a paper you are reviewing.
---

# Write requirements

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read only the inputs it lists.

If the inputs include a review of this paper and a must-fix finding is still open, fix the paper from those findings. Set Status to fixed on each finding you dealt with, and change nothing else in the review.

If the inputs include a review whose verdict is pass, change only the status to approved, run `.prayog/bin/prayog check`, and call `.prayog/bin/prayog record`.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named.

If a question only a person can answer is still open, write a draft that holds the header and the open questions, and stop. Each question has an owner, two to four options and a recommendation. Ask every question together. Do not ask what the brief or the programme context already answers. A wording question is never put to a person. A draft need not pass check. End with needs-input.

Never write, change or remove an Answer. It belongs to the question's owner.

When the answers are in, write the full paper:

- The outcome and its measure are the brief's, with the same numbers.
- Each requirement says who can do what, with an example a person could run and call pass or fail.
- Each requirement names every party it affects, including the one on the other side of the action.
- Before handing over, compare the affected parties of all requirements that act on the same thing. If one names a party, the others that take or free that same thing name it too.
- Each requirement traces to an expectation of the brief.
- No requirement goes beyond the scope and limits the brief set.
- State what users can do, not how it is built: no repos, services, tables or technologies.
- Nothing unconfirmed is stated as fact. What nobody has confirmed is a risk or an open question.
- Every risk of the brief appears as a risk or a question.

When the paper is complete, run `.prayog/bin/prayog check` on it. Fix every finding. Hand over only when check passes. Set the status to in-review.

If a person's answer holds beyond this item, propose it as a change to the programme context.

End by calling `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by. `must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
