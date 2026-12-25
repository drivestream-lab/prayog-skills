# 047. The command counts findings and questions

Agreed: 25 December 2026, by the lead, from the review of the phase 1 PR.

## Choice

`record` counts `must_fix`, `notes` and `questions` from the review and the paper. A skill does not supply them. On a writer's run `must_fix` and `notes` are null. It lands in phase 1: `record` ignores the values the three skills still send, and the skills' own line is shortened the next time each skill changes.

## Options tested

- Leave the counts to the skill.
- Count in the command, and change the skills now.
- Count in the command, ignore what is sent, change the skills later.

## Evidence

For one waiting draft, writer runs recorded `must_fix` as 0 in some runs and 6 in others. Constitution rule 5 says the command decides what a script can decide, and these are counts of items in files. `recommendations_rejected` is already counted this way. Changing the skills' text now would mean repeating their agent tests for no gain in what the record holds, so the third option is taken. Wrong counts cannot wait for a later phase, because outcome O-2 and O-8 and the 14-question baseline of the peela walk are read from these fields.
