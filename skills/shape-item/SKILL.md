---
name: shape-item
description: Turn a raw intake into a brief. Use when next names this skill. Never use it to write a later paper.
---

# Shape an item

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read only the inputs it lists.

When next offers no step and its confirm names this skill, show the assumed answers one by one as described below, then check and record.

If the inputs include a review of this paper and a must-fix finding is still open, fix the paper from those findings. Set Status to fixed on each finding you dealt with, and change nothing else in the review.

If the inputs include a review whose verdict is pass, add each suggested rule from a note if the paper has a place for it, mark that note accepted, and leave a note you disagree with open. Change nothing else. Run `.prayog/bin/prayog check`. Set the status to approved only when the paper's latest review has passed and is newer than the last overturn, and no answer is assumed. Call `.prayog/bin/prayog record`.

Every item is full until a later release says otherwise. Do not judge size.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named. Write the paper so that every line of that list can pass.

Write a brief that answers six things:

- The problem: the job to be done, for whom, how often and at what cost, with the source of that evidence, and why now. State the job, not a product, a screen or a tool.
- Expectations: what must be true afterwards. Each has a measure a person could count, and is marked must or may flex.
- Appetite: how much time the sponsor says this is worth, and a cost if they named one. The appetite must fit the must expectations. A new service in two weeks does not fit.
- Limits: what the work must not break. A limit that can be counted names what is counted and the level as the sponsor gave it, so under 8 stays under 8.
- Risks: what is already uncertain. Each is a fact a person can check now, code only the programme can show, or a bet only real use settles. A bet names the measure that would show it false.
- Out of scope: what will not be done, and why.

When the intake and the context do not give a target, a reason or a source, ask for it. Never write one in. A word such as most, fewer or quickly is not a target. Ask for the number, even when the word seems clear. Never cite the intake as its own evidence. Do not ask a person what the intake or the programme context already answers. A fact or standing choice on record is used and cited, and is not asked. If a policy answer is still missing, write it as a question with an owner, a kind, two to four options, a weighing and a recommendation. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. Gather every such question once, before drafting the rest.

Write the recommended option as each answer, source recommendation, status assumed, and write the whole paper on it. This holds for every kind. Decided by is the role, who held it, and the date: product, by an agent, and the date, or the role, the person's name, and the date. Never write confirmed without the person's word. Never change or remove a confirmed answer.

Two entries of the context that disagree always become a question with Record: conflict: naming both ids and their words. Never a silent choice, and never a dropped limit. Otherwise leave Record out.

When the paper is written, run `.prayog/bin/prayog check` on it. Fix every finding the command reports. Hand over only when check passes. Set the status to in-review in the same change. Call `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by. `must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

Only then, as the last act, show the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and ask for confirmation. If a reply comes, write it as given, with the option's letter in brackets first when it picks an option, source owner, status confirmed. After a replaced answer, the paper goes back to draft, change what rested on it and nothing else, hand it over as in-review, and it is not set to approved in that run. Record again. If no reply comes, the run is already saved.

A confirmation that comes before a passing review newer than the last overturn, such as at the end of the first run, leaves the paper in-review.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
