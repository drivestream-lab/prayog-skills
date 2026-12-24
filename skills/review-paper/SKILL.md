---
name: review-paper
description: Review one paper against the checklist in its format. Never use it on a paper you wrote.
---

# Review a paper

Start by asking `prayog next`. Do only the step it names. Read only the inputs it lists: the paper, the papers its header names, and the programme context. Ask `prayog checklist` for the kind of paper under review. Read nothing else. Never open a case file or a fault description.

Judge only what the checklist asks. For each judgement line, look for the fault in the paper:

- A measure that cannot be counted, or an example a person could not call pass or fail.
- A problem or a requirement that states a solution, a product, a repo, a service, a table or a technology.
- A problem with no evidence, or with no reason for doing it now.
- An appetite that cannot cover the must expectations.
- An out of scope entry that does not say why.
- A requirement that leaves out a party it affects, or that goes beyond the brief.
- An outcome whose numbers are not the brief's.
- Something unconfirmed stated as fact.
- A question the brief or the context already answers.
- A risk of the brief that appears neither as a risk nor as a question.
- A context fact that is an opinion or a wish, or two facts that contradict each other.

A finding names the checklist code it breaks, quotes the paper, and says why. Put that code in the Attribute field, exactly as the checklist printed it. The Quote field holds the words that show the fault. When a risk of the brief is missing from the paper, quote the brief's words for that risk. Mark it must fix or note, and open. If any must-fix finding is open, the verdict is send-back. If none is, the verdict is pass. Write one review for the paper next named, and overwrite the review of the last round. Raise the round by one. The header field that names the paper under review holds the stem of that paper, not a file name.

A way a person is told, such as a message, is not a technology of the build. Do not raise a finding for that.

A clean paper gets a pass and an empty findings list. Do not invent a finding to look thorough. Do not pass a paper that still holds a planted fault of the kinds above.

Run `prayog check` on the review. Fix every finding the command reports.

End by calling `prayog record` on the review, with one JSON object on standard input holding skill, model, outcome, must_fix, notes, questions, answered_from_context, seconds, cost and caused_by.

End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
