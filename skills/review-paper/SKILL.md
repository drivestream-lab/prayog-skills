---
name: review-paper
description: Review one paper against the checklist in its format. Never use it on a paper you wrote.
---

# Review a paper

Ask `.prayog/bin/prayog next`. Do only that step. Read the inputs it lists. Read nothing else.

Judge the paper by its own job. What the next paper decides is not a gap. A brief's measure needs only what is counted, the target and by when. One window holds for all measures. A limit on how long one action takes needs no date. Facts and standing choices hold for every paper.

Before the checklist: is anything lost, would it work, could the next person build from this paper?

Read the paper first as the person who must work from it. Note every guess. A guess that is a gap or a fault on the checklist is a finding.

Ask `.prayog/bin/prayog checklist`. A guess on a line is a finding under that line. A guess that fits no line is printed, not a finding.

Find. After a fault, test that same checklist line against every other item. Report every case, in every round. Check every proposed rule. Redo each Sum.

Drop what is not a finding: if the paper, an earlier paper or the context already answers it; if it only says that a refusal is not described; if the next paper is there to decide it; or if a proposed rule, as it is written, does not change a target or a limit of the brief or a standing choice of the context, cost money, or show one person's data to another. Unless the paper says otherwise, an action that is not allowed changes nothing. A paper need not repeat this.

Weigh. Mark must fix only when the writer would have to ask about a target, a limit, a standing choice, money, or one person's data shown to another; or there is a contradiction, a missed target or limit, something unconfirmed stated as fact, a missing step or party, an example that cannot be tested, or a solution in place of a need; or Otherwise and Rules tell the person nothing when it fails. Every other undecided point is a note. From round 2, a new finding on unchanged text is must fix only when a target, a limit or privacy would be missed, or two statements contradict. Changed text is judged in full.

Write. One fault is one finding: code, quote, why. A note carries Rule: the suggested rule, in one sentence, the simplest that reaches the targets. Keep notes until the pass. Raise the round by one.

An assumed answer is not a finding in itself. About a question, a finding is a wrong kind, a question that should have been asked and was not, or an option that breaks a limit.

A contradiction quotes both and gives, in Situation, one concrete situation. If you cannot, it is a note. This holds in every round.

A rule whose source does not say what the rule says is a must fix finding.

Run `.prayog/bin/prayog check`. Fix every finding. Call `.prayog/bin/prayog record` with skill, model, outcome, must_fix, notes, questions, seconds, cost and caused_by. Never estimate seconds or cost: both are null unless the coding tool reports them.

End with `outcome:` and pass, findings, needs-input, or failed.
