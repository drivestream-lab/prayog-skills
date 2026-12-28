---
name: shape-item
description: Turn a raw intake into a brief. Use when next names this skill. Never use it to write a later paper.
---

# Shape an item

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read the inputs it lists. Say what you need to know. Fetch nothing: the agent or the person brings it.

When next offers no step and its confirm names this skill, show the assumed answers one by one as described below. When none is left assumed, and the paper's latest review has passed and is newer than the last overturn, set approved. Then check and record.

If a review of this paper has an open must-fix finding, fix those findings, set Status to fixed, and change nothing else in the review.

If a review has verdict pass, judge each suggested rule against the expectations. Add one that serves them if the paper has a place for it, and mark that note accepted. Leave a note you disagree with open and say why in this run's output. Change nothing else. Run `.prayog/bin/prayog check`. Set the status to approved only when the paper's latest review has passed and is newer than the last overturn, and no answer is assumed. Call `.prayog/bin/prayog record`.

Every item is full until a later release says otherwise.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named.

First state what you understood: what was asked, the goal, who is affected, and what is not known. Stop there only when whoever started this step asked to see the understanding first. A corrected line is then in the paper. Carry on unless asked to stop.

Write a brief that answers six things: the problem (the job, for whom, how often, at what cost, with the source, and why now; the job, not a product); expectations, each with a measure and must or may flex, and a Sum of today's number, the target, what has to change and by how much, and what reaching it does to each limit; appetite as the sponsor gave it; limits, a counted limit as the sponsor gave it, so under 8 stays under 8; risks as fact, code or bet, a bet naming the measure that would show it false; out of scope, with why.

When the intake and the context do not give a target, a reason or a source, ask for it. Never write one in. A word such as most, fewer or quickly is not a target. Ask for the number. Never cite the intake as its own evidence. Do not ask what the intake or the context already answers. A fact or standing choice on record is used and cited. What a person in the session says is written `said:` with role, name and date, and is never written by the agent for itself. If a policy answer is still missing, write a question with an owner, a kind, two to four options, a weighing, a recommendation and a Reason, or `no basis found`. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. An expectation or limit whose content comes from a question carries Rests on that question's id. Gather every such question once, before drafting the rest.

Write the recommended option as each answer, source recommendation, status assumed, and write the whole paper on it. This holds for every kind. Decided by is the role, who held it, and the date: product, by an agent, and the date, or the role, the person's name, and the date. Never write confirmed without the person's word. Never change or remove a confirmed answer.

Two entries of the context that disagree always become a question with Record: conflict: naming both ids and their words. Never a silent choice, and never a dropped limit. Otherwise leave Record out.

When the paper is written, run `.prayog/bin/prayog check` on it. Fix every finding. Hand over only when check passes. Set the status to in-review. Call `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, seconds, cost and caused_by. `must_fix`, `notes` and `questions` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

Only then, as the last act, show the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and ask for confirmation. If a reply comes, write it as given, with the option's letter in brackets first when it picks an option, source owner, status confirmed. After a replaced answer, the paper goes back to draft, change what rested on it and nothing else, hand it over as in-review, and it is not set to approved in that run. Record again. If no reply comes, the run is already saved.

A confirmation that comes before a passing review newer than the last overturn, such as at the end of the first run, leaves the paper in-review.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
