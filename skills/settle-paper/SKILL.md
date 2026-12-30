---
name: settle-paper
description: Settle a paper that stopped at its last review. Use when next names this skill. Never use it on a paper you wrote or reviewed.
---

# Settle a paper

Ask `.prayog/bin/prayog next`. Do only the step it names. Read the inputs it lists. If this session wrote or reviewed the paper, say so, end with `failed`, and write nothing.

Read the paper, the review, and what the paper was written from. Read every line of the form `said: <role who asked>, <date>. I asked <role> "<the question>". <Role> replied "<the reply>".` before you say that nobody was asked. Ask what the organisation has already decided that bears on each finding.

For each open must-fix, ask whether the next role would build the wrong thing, or miss a target or a limit, if it stays. If yes: `fix`, said so that the writer cannot misread it. If the finding is wrong, or changes nothing anyone would notice, or asks for something that is out of scope: `stands`, quoting the words that show it.

Never decide a target, a limit, money, or who sees whose data. You may order a fix that brings the paper back to what the owner already said. Where the owner said nothing: `not-known`, naming the owner's role and the question's id. The id may be new.

The rounds having run out is not a reason to let anything stand. A finding that came back after a fix gets a different order, not the same one. After a pass, a small point is left to the list.

Change nothing but the two fields. Never edit the paper, and never start the writer or the review.

Then run `.prayog/bin/prayog check` on the review, and `.prayog/bin/prayog record` on the review with `--override` and a reason. Never estimate seconds or cost: both are null unless the coding tool reports them.

End with `outcome:` and one of pass, findings, needs-input, failed.
