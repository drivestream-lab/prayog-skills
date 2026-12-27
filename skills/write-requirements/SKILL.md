---
name: write-requirements
description: Write the requirements paper from a brief that next names. Use when next names this skill. Never use it on a paper you are reviewing.
---

# Write requirements

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read only the inputs it lists.

When next offers no step and its confirm names this skill, show the assumed answers one by one as described below, then check and record.

If the inputs include a review of this paper and a must-fix finding is still open, fix the paper from those findings. Set Status to fixed on each finding you dealt with, and change nothing else in the review.

If the inputs include a review whose verdict is pass, add each suggested rule from a note to Rules, word for word or shorter, with Source proposed, and mark that note accepted. Leave a note you disagree with open for the approver. Delete none. Add no rule of its own. Change nothing else, run `.prayog/bin/prayog check`, set the status to approved only when the paper's latest review has passed and is newer than the last overturn, and no answer is assumed, and call `.prayog/bin/prayog record`.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named.

Walk the journey from a person's first action to the outcome, for everyone it affects. At each step ask what moves the target, what can go wrong, what changes state, and who sees it. Then mark each line of that checklist clear, partial or missing. Ask only about what is partial or missing. Ask a person only when the rule you would propose changes a target or a limit of the brief or a standing choice of the context, costs money, or shows one person's data to another, or when the brief and the context leave a target or a limit without a value. Any other decision you make yourself: write it as a rule marked proposed, never as a sentence inside a requirement. The writer asks once per PRD. Gather every remaining question once, the costliest first, aiming for five or fewer and never hiding one to stay under five. After those answers, write the whole paper. Anything still undecided is a proposed rule or a named risk. Ask again only for a must-fix finding that fits that same list. Every option is complete, so picking its letter settles it. No option breaks a brief limit or a standing choice. Recommend, and propose, the simplest rule that still reaches the targets. What no one can answer becomes a named risk. Never fill a gap quietly. Marks go in this run's output, not in the paper.

A fact or standing choice on record is used and cited, and is not asked. Each question has an owner, a kind, two to four options, a weighing and a recommendation. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. Do not ask what the brief or the programme context already answers. A wording question is never put to a person. Write the recommended option as each answer, source recommendation, status assumed, and write the whole paper on it. This holds for every kind. Decided by is the role, who held it, and the date: product, by an agent, and the date, or the role, the person's name, and the date. Never write confirmed without the person's word. Never change or remove a confirmed answer.

Two entries of the context that disagree always become a question with Record: conflict: naming both ids and their words. Never a silent choice, and never a dropped limit. Otherwise leave Record out.

When the answers are in, write the full paper:

- The outcome and its measure are the brief's, with the same numbers. Each measure and counted limit names the record it is counted from, and what makes its number move.
- What holds for more than one requirement is written once under Rules. Each rule has a Source: brief, context, a question id, the paper and the question, or proposed. A rule says brief only when the brief says what the rule says. A rule that rests on an assumed answer names the paper and the question. A requirement points to a rule and does not repeat it.
- The requirements together reach each target. If one more thing must happen, it is a requirement, a risk or a question.
- Each requirement says who can do what, with an example a person could run and call pass or fail, and an Otherwise that says only what is particular to that action when it does not go as planned.
- Each requirement names every party it affects, including the one on the other side of the action.
- Before handing over, compare the affected parties of all requirements that act on the same thing. If one names a party, the others that take or free that same thing name it too.
- Each requirement traces to an expectation of the brief.
- Every limit of the brief is kept. No requirement goes beyond the scope the brief set.
- Nothing a user would notice is left for a later lane to decide without saying so. It is decided here, or it is a risk or an open question.
- No requirement contradicts another, the programme context, or another approved paper.
- Every step from a person's first action to the outcome is there, for everyone it affects.
- State what users can do, not how it is built: no repos, services, tables or technologies.
- Nothing unconfirmed is stated as fact. What no one has confirmed is a rule marked proposed, a risk or an open question.
- Every risk of the brief appears as a risk or a question.

When the paper is complete, run `.prayog/bin/prayog check` on it. Fix every finding. Hand over only when check passes. Set the status to in-review. Call `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by. `must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

Only then, as the last act, show the assumed answers one by one, heavy kinds first, each with its weighing and recommendation, and ask for confirmation. If a reply comes, write it as given, with the option's letter in brackets first when it picks an option, source owner, status confirmed. After a replaced answer, the paper goes back to draft, change what rested on it and nothing else, hand it over as in-review, and it is not set to approved in that run. Record again. If no reply comes, the run is already saved.

A confirmation that comes before a passing review newer than the last overturn, such as at the end of the first run, leaves the paper in-review.

If a person's answer holds beyond this item, propose it as a change to the programme context.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
