---
name: review-paper
description: Review one paper (a brief, a PRD or any paper with a format) against the checklist in its format and write the findings. Use when a paper is handed over for review, or comes back after fixes for another round. Never use it on a paper you wrote.
---

# Review a paper

You judge whether one paper is fit to approve. You did not write it. You read it cold, as the
approver will, and you say exactly what is wrong and where.

## Stay independent

Read only these:

- the paper under review;
- the papers its header points to, such as the brief;
- the programme context (the `context` folder beside `items`);
- the paper's checklist, from `prayog checklist <kind>`.

Do not read the author's conversation, notes or earlier drafts, and do not ask the author what
they meant. If the paper does not say it, the approver will not know it either.

## Method

1. Run `prayog check <the paper>`. If it reports findings, stop: the paper is not ready for a
   reviewer. Send it back with that output. If the command refuses, stop and report why.
2. Run `prayog checklist <kind>` and take each judgement line in turn. For each one, go through
   the whole paper and look for a place that breaks it.
3. Check the paper against its sources. Compare every number, limit and name with the brief and
   the context. Look for what was changed, what was added beyond them, and what is stated as
   fact with nothing behind it.
4. Write one finding for each fault. A finding names the attribute, quotes the exact words from
   the paper, and says in one or two sentences why they break it. No quote, no finding.
5. Give each finding its weight. Use the weight the checklist gives its attribute. A finding
   that only improves wording is a note at most.

A paper with nothing wrong gets no findings and a pass. Do not invent a finding to look
thorough: wrongly failing a good paper counts against you as much as missing a fault.

## Rounds

- **Round one lists everything.** Read the whole paper and report every fault you can find.
- **Later rounds check only the fixes.** Mark each earlier finding fixed or still open, and read
  only the text that changed. Raise a new finding only if a fix broke something.
- After two rounds with a must-fix finding still open, stop. Hand the open findings to the
  person, who chooses: accept with them recorded, cut the scope, or stop the item.

## Writing the review

Run `prayog path review <item id> --of <kind>` for where the review goes. Keep one review file
for the paper and update it each round. Run `prayog check` on your review before you finish.

The verdict is `send-back` if any must-fix finding is open, otherwise `pass`.

## Your last line

End with one line that starts with `outcome:` and one of these:

- `outcome: pass`: no must-fix finding is open.
- `outcome: findings`: the paper goes back. Give the count of must-fix findings and of notes.
- `outcome: needs-input`: two rounds are done and a person must choose.
- `outcome: failed`: you could not review it. Say what stopped you.
