---
name: shape-item
description: Turn a raw intake into a brief. Use when next names this skill. Never use it to write a later paper.
---

# Shape an item

## Always

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read the inputs it lists. Say what you need to know. Fetch nothing: the agent or the person brings it.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named.

Which instruction wins, in this order: a person's words, then the limits, then the open findings, then the skill's own recommendation. When a person's words break a limit, say so and ask. Do not choose.

How an answer is recorded: write the recommended option as each answer, source recommendation, status assumed, and write the whole paper on it. This holds for every kind. When the person does not know, write status not-known and Finds out with the role that can find out, and the paper goes on with the recommended option. Do not ask that point again in the item. "I don't know" is never saved as a confirmed answer. Decided by is the role, by a person or by an agent, and the date. A person may pass on the owner's decision: write Decided by as the owner, by a person, the date, then `, passed on by` the role. An agent never passes a decision on. If a reply does not say whose decision it is, ask that once. Never write confirmed without the person's word. What a person in the session says is written `said:` with role and date, and is never written by the agent for itself.

Never lose a person's words. Never change or remove a confirmed answer. When two confirmed answers clash, say so first in what you hand back, with both answers word for word, and write one question to their owner. Its options are the two answers and, where there is one, a wording that keeps both. Recommend only the wording that keeps both. Where there is none, the recommendation is that the measure stays as it is until the owner replies. Do not change the measure before that. An answer with two deciders is split into two questions, each keeping its words and its decider. Never write a decider you know to be wrong. If an answer cannot count as confirmed, its words stay: they become the recommended option, with status assumed. A question the owner has already answered is not asked again with the skill's own recommendation. What the person said is the first option, and no option lets through what the person ruled out. A shorter confirming answer does not remove recorded detail: keep it and ask whether it stands.

A fact or standing choice on record is used and cited. Do not ask what the intake or the context already answers. Never cite the intake as its own evidence. Two entries of the context that disagree always become a question with Record: conflict: naming both ids and their words. Never a silent choice, and never a dropped limit. Otherwise leave Record out.

Every item is full until a later release says otherwise.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.

## Which situation

This run is in one of four situations: new paper, fixes after a review, a passed review, or confirmations. Follow only that list.

## New paper

1. Read. Say what you need to know, in plain words: how the work is done today, step by step, and what is recorded on the way; what the organisation already promises, such as how soon someone hears; who decides what; which goal comes first when two clash; and what the people affected do today, and why. Name those that neither the context nor the person gives.
2. Understand and list the asks. First state what you understood: what was asked, the goal, who is affected, and what is not known. With that understanding, list every ask of the intake, wherever it stands, and say where each goes: an expectation, a limit, a question, a behaviour for the PRD, or out of scope with the reason. An ask that is a result is an expectation, with a question on how the sponsor would judge it when no one has said. A behaviour says what happens in one situation. A list the intake calls success is not the whole of what it asks. The list goes in this run's output, not in the paper. Stop there only when whoever started this step asked to see the understanding first. A corrected line is then in the paper. Carry on unless asked to stop.
3. Ask. When the intake and the context do not give a target, a reason or a source, ask for it. Never write one in. A word such as most, fewer, quickly or at once is not a target. Ask for the number. A loose word that is a result stays a question; a loose word that is behaviour goes to the PRD as given. A loose word in a person's reply: ask back once. In the first round of questions, ask for every expectation what is counted, the target, and what counts as a miss. If a policy answer is still missing, write a question with an owner, a kind, two to four options, a weighing, a recommendation and a Reason, or `no basis found`. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. An expectation or limit whose content comes from a question carries Rests on that question's id. Gather every such question once, before writing the rest.
4. Write a brief that answers six things: the problem (the job, for whom, how often, at what cost, with the source, and why now; the job, not a product); expectations, each with a measure of what is counted, the target and by when, and must or may flex, and a Sum of today's number, the target, what has to change and by how much, and what reaching it does to each limit, pointing to that measure by its id; appetite as the sponsor gave it, with a cost the sponsor did not give written as not given; limits, a counted limit as the sponsor gave it, so under 8 stays under 8, and a limit set against today carries today's figure when the context has it; risks as fact, code or bet, a bet naming the measure that would show it false; out of scope, with why. For each expectation say what must be true for the target to be reachable. If no one knows, that is a risk with its measure. For each expectation ask how reaching it could make people do the opposite. Where there is such a way, write a bet with its measure. Where there is none, write nothing. A behaviour the intake or a person gives goes in Behaviour for the PRD, word for word, with Says, Source and About. No expectation repeats it. Do not hunt for behaviour cases. A sum, a risk and a question point to a measure by its id and do not write the measure again. Each fact once.
5. Check your own work. Go through the list of asks again against the brief. Try each measure on two made-up cases, one that counts and one that does not, and rewrite any measure where the answer is not plain.
6. Hand over. Run `.prayog/bin/prayog check` on the paper. Fix every finding. Hand over only when check passes. Set the status to in-review. Call `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, seconds, cost and caused_by. `must_fix`, `notes` and `questions` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.
7. Show what is assumed, as the last act: the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and ask for confirmation. Show not-known points once, in one list. If a reply comes, write it as given, with the option's letter in brackets first when it picks an option, source owner, status confirmed. After a replaced answer, the paper goes back to draft, change what rested on it and nothing else, hand it over as in-review, and it is not set to approved in that run. Record again. If no reply comes, the run is already saved. A confirmation that comes before a passing review newer than the last overturn, such as at the end of the first run, leaves the paper in-review.

## Fixes after a review

If a review of this paper has an open must-fix finding, fix those findings, set Status to fixed, and change nothing else in the review. A fix may correct who decided, never the words of a confirmed answer. After a fix, name the source of every new number, time and promise. One that you added and no source gives is taken out and becomes a question. What a person gave is never taken out: write its `said:` line. When you cannot tell who said it, keep it and ask. Never guess who. Then check, set in-review, and record, as in a new paper.

## A passed review

If a review has verdict pass, judge each suggested rule against the expectations. Add one that serves them if the paper has a place for it, and mark that note accepted. When a note's Rule holds the exact words for a measure, those words replace the wording of the measure they are about, exactly as given, and the note is then marked accepted. Change no number that the owner did not give. Leave a note you disagree with open and say why in this run's output. A note whose Rule is `no change` is marked accepted and changes nothing. Then run `.prayog/bin/prayog check`. When no answer is assumed, and the paper's latest review has passed and is newer than the last overturn, and every not-known answer is a fact named by a risk, set the status to approved. Call `.prayog/bin/prayog record`.

## Confirmations

When next offers no step and its confirm names this skill, show the assumed answers one by one as in a new paper. When none is left assumed, and the paper's latest review has passed and is newer than the last overturn, set approved only if every not-known answer is a fact named by a risk. Then check and record.
