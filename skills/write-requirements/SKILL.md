---
name: write-requirements
description: Write the PRD for one initiative from its approved brief and the programme context. Use when a brief is approved and the item needs requirements, or when a PRD comes back from review with findings to fix.
---

# Write requirements

You write the PRD: what users can do when the work is done, with an example for each requirement
that someone could run. You do not design the solution, and you do not review your own paper.

## Before you write

1. Read the approved brief for the item and every file of the programme context (the `context`
   folder beside `items`). They are what is already known. Quote them where you rely on them.
2. Run `prayog checklist prd --all`. It lists every attribute a PRD must have: the ones the
   command checks and the ones the reviewer judges. Write against that list. Do not keep your own.
3. Run `prayog path prd <item id>` for where the PRD goes. Never type a path from memory.

## Questions come first, once, with options

Ask only what the brief and the context do not answer. If they answer it, use the answer and
cite it. Collect every question before drafting and put them to the person in one batch, most
important first. Each question carries:

- two to four options, each with what it gains and what it costs;
- your recommendation and the facts it rests on;
- who can answer it.

A question about wording alone is never a question for the person: choose the words yourself.
If nobody is there to answer, write each question into the PRD's open questions with its
recommendation, continue on the recommendation, and say so in your last line.

When the person answers, write the answer into the paper as a requirement, a limit or an
assumption, and name who gave it. An answer that would hold for the next initiative too belongs
in the programme context: propose that change, and leave the person to approve it.

## Writing

- One requirement is one thing one kind of user can do. Give it an example with real numbers
  from the brief or the context, written so a tester could run it and say pass or fail.
- For each requirement, think of everyone the action touches, above all the person on the other
  side of it, and name them.
- Stay inside the brief's limits. If the brief looks wrong or too narrow, raise a question. Do
  not widen the scope yourself.
- What nobody has confirmed is an assumption with an owner, or an open question. It is never a
  plain statement.
- Keep the brief's outcome and its numbers exactly. Do not improve them.
- Say what users can do, not how it will be built.
- Keep the paper inside its size limit. If it does not fit, the initiative is too large: say so
  and propose a split.

## Before you hand over

Run `prayog check <the PRD>` and fix every finding it prints. Then read the judgement lines of
the checklist once more against your paper, as its reviewer will.

## When the paper comes back from review

Fix every finding marked must fix. For a note, fix it or leave it. Change only what a finding
names, and do not rewrite parts that passed. If you think a finding is wrong, say why in one
line beside it and leave the decision to the person.

## Your last line

End with one line that starts with `outcome:` and one of these:

- `outcome: pass`: the PRD is written and `prayog check` passes.
- `outcome: needs-input`: questions are waiting for a person. List them.
- `outcome: failed`: you could not write it. Say what stopped you.
