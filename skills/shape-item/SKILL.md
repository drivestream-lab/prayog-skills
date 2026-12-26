---
name: shape-item
description: Turn a raw intake into a brief. Use when next names this skill. Never use it to write a later paper.
---

# Shape an item

Start by asking `.prayog/bin/prayog next` for the item. Do only the step it names. Read only the inputs it lists.

If the inputs include a review of this paper and a must-fix finding is still open, fix the paper from those findings. Set Status to fixed on each finding you dealt with, and change nothing else in the review.

If the inputs include a review whose verdict is pass, change only the status to approved, run `.prayog/bin/prayog check`, and call `.prayog/bin/prayog record`.

Every item is full until a later release says otherwise. Do not judge size.

Ask `.prayog/bin/prayog checklist` with `--all` for the kind of paper next named. Write the paper so that every line of that list can pass.

Write a brief that answers six things:

- The problem: the job to be done, for whom, how often and at what cost, with the source of that evidence, and why now. State the job, not a product, a screen or a tool.
- Expectations: what must be true afterwards. Each has a measure a person could count, and is marked must or may flex.
- Appetite: how much time the sponsor says this is worth, and a cost if they named one. The appetite must fit the must expectations. A new service in two weeks does not fit.
- Limits: what the work must not break. A limit that can be counted names what is counted and the level as the sponsor gave it, so under 8 stays under 8.
- Risks: what is already uncertain. Each is a fact a person can check now, code only the programme can show, or a bet only real use settles. A bet names the measure that would show it false.
- Out of scope: what will not be done, and why.

When the intake and the context do not give a target, a reason or a source, ask for it. Never write one in. A word such as most, fewer or quickly is not a target. Ask for the number, even when the word seems clear. Never cite the intake as its own evidence. Do not ask a person what the intake or the programme context already answers. If a policy answer is still missing, write it as a question with an owner, a kind, two to four options, a weighing and a recommendation. Write each option letter in brackets. If every option costs the same, write a proposed rule and not a question. Do not offer an option that breaks a limit. Ask every such question together, before drafting the rest.

When next says a person holds the owner's role and the person is in the session, ask one question at a time, with the weighing and the recommendation. Write the reply as given, with source owner and status confirmed, then carry on. If nobody replies, leave the questions in the paper and end with needs-input. When the paper holds provisional answers and the person is in the session, show them together and set each to confirmed or replace it, on the person's word only. A draft that is waiting for answers need not pass check. Do not hand over a brief that still has no source.

Never decide an answer. Never change or remove an answer that is there, except to record the owner's reply or to confirm a provisional answer on the person's word. When the answers are in, keep each answer, use it, and write the brief.

When the paper is written, run `.prayog/bin/prayog check` on it. Fix every finding the command reports. Hand over only when check passes. Set the status to in-review in the same change.

End by calling `.prayog/bin/prayog record` on the paper, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by. `must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
