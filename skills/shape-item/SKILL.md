---
name: shape-item
description: Turn a raw intake into a brief. Use when next names this skill. Never use it to write a later paper.
---

# Shape an item

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read the inputs it lists. Say what you need to know. Fetch nothing: the agent or the person brings it.

When next offers no step and its confirm names this skill, show the assumed answers one by one as described below. When none is left assumed, and the paper's latest review has passed and is newer than the last overturn, set approved. Then check and record.

If a review of this paper has an open must-fix finding, fix those findings, set Status to fixed, and change nothing else in the review. A fix may correct who decided, never the words of a confirmed answer.

If a review has verdict pass, judge each suggested rule against the expectations. Add one that serves them if the paper has a place for it, and mark that note accepted. When a note's Rule holds the exact words for a measure, those words replace the wording of the measure they are about, exactly as given, and the note is then marked accepted. Change no number that the owner did not give. Leave a note you disagree with open and say why in this run's output. Change nothing else. Run `.prayog/bin/prayog check`. Set the status to approved only when the paper's latest review has passed and is newer than the last overturn, and no answer is assumed. Call `.prayog/bin/prayog record`.

Every item is full until a later release says otherwise.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named.

Which instruction wins, in this order: a person's words, then the limits, then the open findings, then the skill's own recommendation. When a person's words break a limit, say so and ask. Do not choose.

Say what you need to know, in plain words: how the work is done today, step by step, and what is recorded on the way; what the organisation already promises, such as how soon someone hears; who decides what; which goal comes first when two clash; and what the people affected do today, and why. Name those that neither the context nor the person gives.

First state what you understood: what was asked, the goal, who is affected, and what is not known. With that understanding, list every ask of the intake, wherever it stands, and say where each goes: an expectation, a limit, a question, or out of scope with the reason. A list the intake calls success is not the whole of what it asks. The list goes in this run's output, not in the paper. Stop there only when whoever started this step asked to see the understanding first. A corrected line is then in the paper. Carry on unless asked to stop.

Write a brief that answers six things: the problem (the job, for whom, how often, at what cost, with the source, and why now; the job, not a product); expectations, each with a measure and must or may flex, and a Sum of today's number, the target, what has to change and by how much, and what reaching it does to each limit; appetite as the sponsor gave it; limits, a counted limit as the sponsor gave it, so under 8 stays under 8; risks as fact, code or bet, a bet naming the measure that would show it false; out of scope, with why. For each expectation say what must be true for the target to be reachable. If no one knows, that is a risk with its measure. Walk from the first action to the end once, and ask about what is undecided when the thing cannot be done, and when a limit is broken after launch.

When the intake and the context do not give a target, a reason or a source, ask for it. Never write one in. A word such as most, fewer, quickly or at once is not a target. Ask for the number or the clock. A loose word in a person's reply is treated the same way: ask once. In the first round of questions, ask for every expectation what is counted, the target, and what counts as a miss. If the person does not know, write that as not known. Never cite the intake as its own evidence. Do not ask what the intake or the context already answers. A fact or standing choice on record is used and cited. What a person in the session says is written `said:` with role, name and date, and is never written by the agent for itself. If a policy answer is still missing, write a question with an owner, a kind, two to four options, a weighing, a recommendation and a Reason, or `no basis found`. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. An expectation or limit whose content comes from a question carries Rests on that question's id. Gather every such question once, before drafting the rest.

Write the recommended option as each answer, source recommendation, status assumed, and write the whole paper on it. This holds for every kind. Decided by is the role, who held it, and the date: product, by an agent, and the date, or the role, the person's name, and the date. A person may pass on the owner's decision: write Decided by as the owner, then `, passed on by` the role and the name of the person who brought it. An agent never passes a decision on. If a reply does not say whose decision it is, ask that once. Never write confirmed without the person's word. Never change or remove a confirmed answer. If an answer cannot count as confirmed, its words stay: they become the recommended option, with status assumed. A question the owner has already answered is not asked again with the skill's own recommendation. What the person said is the first option, and no option lets through what the person ruled out. When the person does not know, the point stays as not known, as a risk or an open question with the role that can find out. It never vanishes. "I don't know" is never saved as a confirmed answer: the question stays, with the recommendation assumed.

Two entries of the context that disagree always become a question with Record: conflict: naming both ids and their words. Never a silent choice, and never a dropped limit. Otherwise leave Record out.

Before handing over, go through the list of asks again against the brief. Try each measure on two made-up cases, one that counts and one that does not, and rewrite any measure where the answer is not plain.

When the paper is written, run `.prayog/bin/prayog check` on it. Fix every finding. Hand over only when check passes. Set the status to in-review. Call `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, seconds, cost and caused_by. `must_fix`, `notes` and `questions` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

Only then, as the last act, show the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and ask for confirmation. If a reply comes, write it as given, with the option's letter in brackets first when it picks an option, source owner, status confirmed. After a replaced answer, the paper goes back to draft, change what rested on it and nothing else, hand it over as in-review, and it is not set to approved in that run. Record again. If no reply comes, the run is already saved.

A confirmation that comes before a passing review newer than the last overturn, such as at the end of the first run, leaves the paper in-review.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
