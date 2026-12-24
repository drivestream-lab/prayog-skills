# 039. The format keys are a closed list, and `record` is told what only the skill knows

Agreed: 24 December 2026, awaiting the person's confirmation of `needs`, `blocks` and standard input.

## Choice

A format's flow keys are a closed list with stated defaults: `after`, `starts_from`, `skill`, `role`, `home`, `per`, `keeps`, `needs`, `blocks`. `needs` lists the capabilities a step needs and `blocks` says whether a paper written about another can send it back. `record` reads the fields only a skill can know as one JSON object on standard input. `next`, `check` and `checklist` each have a stated JSON output.

## Options tested

- Add keys lane by lane as each needs one.
- Named options on `record` for each field.
- A file the skill writes for `record` to read.
- A closed list now, and standard input.

## Evidence

An outside review of the documents on 24 December 2026 showed that the solution lane could not be added without `next` knowing, by name, which skill wants the code graph and that a challenge does not block. That would break the requirement that a lane changes no command. Named options would add ten options to a command whose options the PRD lists one by one, and a file written by the skill would make a skill the writer of a record.
