---
name: write-requirements
description: Write the requirements paper from a brief that next names. Use when next names this skill. Never use it on a paper you are reviewing.
---

# Write requirements

## Always

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read the inputs it lists. Say what you need to know. Fetch nothing: the agent or the person brings it.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named.

Which instruction wins, in this order: a person's words, then the limits, then the open findings, then the skill's own recommendation. When a person's words break a limit, say so and ask. Do not choose.

How an answer is recorded: write the recommended option as each answer, source recommendation, status assumed, and write the whole paper on it. This holds for every kind. When the person does not know, write status not-known and Finds out with the role that can find out, and the paper goes on with the recommended option. Do not ask that point again in the item. "I don't know" is never saved as a confirmed answer. Decided by is the role, by a person or by an agent, and the date. A person may pass on the owner's decision: write Decided by as the owner, by a person, the date, then `, passed on by` the role. An agent never passes a decision on. If a reply does not say whose decision it is, ask that once. Never write confirmed without the person's word. What a person in the session says is written `said:` with role and date, and is never written by the agent for itself.

Never lose a person's words. Never change or remove a confirmed answer. If an answer cannot count as confirmed, its words stay: they become the recommended option, with status assumed. A question the owner has already answered is not asked again with the skill's own recommendation. What the person said is the first option, and no option lets through what the person ruled out. A shorter confirming answer does not remove recorded detail: keep it and ask whether it stands.

A fact or standing choice on record is used and cited, and is not asked. Do not ask what the brief or the context already answers. Two entries of the context that disagree always become a question with Record: conflict: naming both ids and their words. Never a silent choice, and never a dropped limit. Otherwise leave Record out.

A loose word in a target or a limit is asked: ask for the number or the clock. A loose word in a behaviour gets a number in a rule marked proposed, which the approver sees. A word such as most, fewer, quickly or at once is not a measure.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.

## Which situation

This run is in one of four situations: new paper, fixes after a review, a passed review, or confirmations. Follow only that list.

## New paper

1. Read. First state what you understood: what was asked, the goal, who is affected, and what is not known. Stop there only when whoever started this step asked to see the understanding first. A corrected line is then in the paper. Carry on unless asked to stop. Start from what must become different for someone. What is already so, or only restates a limit, is not a requirement.
2. Understand the journey. Walk the journey from a person's first action to the outcome, for everyone it affects. Follow one case over time: first, when something changes, when it is late, when it is not known, when it ends, and when a limit is broken after launch. At each step ask what moves the target, what can go wrong, what changes state, and who sees it. Then mark each line of that checklist clear, partial or missing.
3. Ask. Ask only about what is partial or missing. Ask a person only when the rule you would propose changes a target or a limit of the brief or a standing choice of the context, costs money, or shows one person's data to another, or when the brief and the context leave a target or a limit without a value. Any other decision you make yourself: write it as a rule marked proposed, never as a sentence inside a requirement. The writer asks once. Gather every remaining question once, the costliest first, aiming for five or fewer and never hiding one to stay under five. A loose word in a person's reply: ask once. Each question has an owner, a kind, two to four options, a weighing, a recommendation and a Reason, or `no basis found`. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. Every option is complete, so picking its letter settles it. No option breaks a brief limit or a standing choice. Recommend, and propose, the simplest rule that still reaches the targets. What no one can answer becomes a named risk. Never fill a gap quietly. A detail inside a target already set is kind choice, owner product, unless the context says otherwise. Marks go in this run's output, not in the paper.
4. Write the full paper after those answers. Carry each behaviour item of the brief in full. Name it in Carries on the requirement or the rule that says it. Do not weaken or narrow the words. The outcome and its measure are the brief's, with the same numbers; what holds for more than one requirement is written once under Rules, each with Source brief, context, a question id, the paper and the question, said: role, date, code: repo/path@commit, or proposed. A rule says brief only when the brief says what the rule says. A rule that rests on an assumed answer names the paper and the question. A requirement points to a rule and does not repeat it. The requirements together reach each target. Each requirement says who can do what, with an example a person could run and call pass or fail, and an Otherwise that says only what is particular to that action when it does not go as planned. Each requirement names every party it affects. Compare the affected parties of requirements that act on the same thing. Each requirement traces to an expectation of the brief. Every limit of the brief is kept. Nothing a user would notice is left undecided without saying so. No requirement contradicts another, the context, or another approved paper. Every step from a person's first action to the outcome is there. State what users can do, not how it is built. Nothing unconfirmed is stated as fact. Every risk of the brief appears as a risk or a question. A sum, a risk and a question point to a measure by its id. Each fact once. Anything still undecided is a proposed rule or a named risk.
5. Check your own work. Try each measure on two made-up cases, one that counts and one that does not, and rewrite any measure where the answer is not plain.
6. Hand over. Run `.prayog/bin/prayog check` on the paper. Fix every finding. Hand over only when check passes. Set the status to in-review. Call `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, seconds, cost and caused_by. `must_fix`, `notes` and `questions` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.
7. Show what is assumed, as the last act: the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and ask for confirmation. Show not-known points once, in one list. If a reply comes, write it as given, with the option's letter in brackets first when it picks an option, source owner, status confirmed. After a replaced answer, the paper goes back to draft, change what rested on it and nothing else, hand it over as in-review, and it is not set to approved in that run. Record again. If no reply comes, the run is already saved. A confirmation that comes before a passing review newer than the last overturn, such as at the end of the first run, leaves the paper in-review. If a person's answer holds beyond this item, propose it as a change to the programme context.

## Fixes after a review

If a review of this paper has an open must-fix finding, fix those findings, set Status to fixed, and change nothing else in the review. A fix may correct who decided, never the words of a confirmed answer. After a fix, name the source of every new number, time and promise. One without is taken out and becomes a question. Then check, set in-review, and record, as in a new paper.

## A passed review

If a review has verdict pass, judge each suggested rule against the expectations. Add one that serves them to Rules, word for word or shorter, with Source proposed, and mark that note accepted. When a note's Rule holds the exact words for a measure, those words replace the wording of the measure they are about, exactly as given, and the note is then marked accepted. Change no number that the owner did not give. Leave a note you disagree with open for the approver, and say why in this run's output. Delete none. Add no rule of its own. Then run `.prayog/bin/prayog check`. When no answer is assumed, and the paper's latest review has passed and is newer than the last overturn, and every not-known answer is a fact named by a risk, set the status to approved. Call `.prayog/bin/prayog record`.

## Confirmations

When next offers no step and its confirm names this skill, show the assumed answers one by one as in a new paper. When none is left assumed, and the paper's latest review has passed and is newer than the last overturn, set approved only if every not-known answer is a fact named by a risk. Then check and record.
