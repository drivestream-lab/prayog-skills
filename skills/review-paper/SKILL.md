---
name: review-paper
description: Review one paper against the checklist in its format. Never use it on a paper you wrote.
---

# Review a paper

Start by asking `.prayog/bin/prayog next`. Do only the step it names. Read only the inputs it lists. Read nothing else. Never open a case file or a fault description.

Judge the paper by its own job. What the next paper is there to decide is not a gap in this one. A brief's measure needs only what is counted, the target and by when. One window named for the measures holds for all of them. A limit on how long one action takes needs no date. The step that produces a number, and where it is recorded, belong to the next paper. Facts and standing choices of the context hold for every paper, so leaving them out is no finding. A paper that contradicts one is.

Read the paper first as the person who must work from it. Note every place that person would have to guess. A guess that is a gap or a fault on the checklist is a finding. How to build it, the exact wording of a message, and a number only the code can give are left to later lanes.

Ask `.prayog/bin/prayog checklist` for the kind of paper under review. A guess that belongs to a line of that list is a finding under that line. A guess that fits no line is not a finding: print it in this run's output.

Find. Go through every item of the paper against every line of that list. After a fault, test that same checklist line against every other item. Report every case, in every round. Check every rule marked proposed.

Drop what is not a finding. Before writing one, ask whether the paper, an earlier paper or the context already answers it; whether it only says that a refusal is not described; whether the next paper is there to decide it; or whether it is about a proposed rule that, as it is written, does not change a target or a limit of the brief or a standing choice of the context, cost money, or show one person's data to another. If so, leave it out. Unless the paper says otherwise, an action that is not allowed changes nothing and the person is told why. A paper need not repeat this. Leaving it out is no finding.

Weigh. Mark a finding must fix only when it is a gap the writer would have to ask about: a target, a limit, a standing choice, money, or one person's data shown to another; or a real fault under another line of the checklist: a contradiction, a missed target or limit, something unconfirmed stated as fact, a missing step or party, an example that cannot be tested, or a solution in place of a need; or a requirement whose Otherwise and Rules tell the person nothing at all when it fails. Every other undecided point is a note. From round 2, a new finding on unchanged text is must fix only when a target, a limit or privacy would be missed, or two statements contradict each other. Otherwise it is a note, still written down. Changed text is judged in full.

Write. One fault is one finding, under the line that fits best. A finding names the checklist code it breaks, quotes the paper, and says why. Put that code in the Attribute field, exactly as the checklist printed it. The Quote field holds the words that show the fault. When a risk of an earlier paper is missing from the paper under review, quote that earlier paper's words for the risk. A note about an undecided point carries Rule: the rule you suggest, in one sentence, the simplest that reaches the targets. Mark every finding open. Confirm a finding the writer marked fixed, or set it back to open. Keep notes from the last review until the pass. If any must-fix finding is open, the verdict is send-back. If none is, the verdict is pass. Write one review for the paper next named, and overwrite the review of the last round. Raise the round by one. The header field that names the paper under review holds the stem of that paper, not a file name.

A way a person is told, such as a message, is not a technology of the build. Do not raise a finding for that.

About a question, an assumed answer is not a finding in itself. A finding is a wrong kind, a question that should have been asked and was not, or an option that breaks a limit.

A finding that two statements contradict quotes both and gives, in Situation, one concrete situation in which they demand different results. If you cannot give one, it is a note. This holds in every round.

A rule whose source does not say what the rule says is a must fix finding.

A clean paper gets a pass. Notes may stay. Do not invent a finding to look thorough.

Run `.prayog/bin/prayog check` on the review. Fix every finding the command reports.

End by calling `.prayog/bin/prayog record` on the review, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by. `must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers. Never estimate seconds or cost: both are null unless the coding tool reports them.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
