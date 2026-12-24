# 036. No two runs ever write the same file

Agreed: 24 December 2026.

## Choice

The item record is a folder with one file per paper, and each run record is its own file. Nothing the command writes is shared between runs.

## Options tested

- One `item.json` and one monthly run file, appended to.
- Records kept outside git.
- One file per paper and per run.

## Evidence

A programme can have more than 15 repos, with agents working in several at once, each in its own PR. Appending to one file from many PRs conflicts on every merge, and a fleet cannot resolve conflicts by judgement. Records outside git would need a service, and the command opens no network connection.
