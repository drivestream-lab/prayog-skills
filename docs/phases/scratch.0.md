# scratch.0 evidence

Phase 0 makes the repo ready for a builder. It is not a release and gets no tag.

## Agreement

The person agreed to the PRD and the build plan on 24 December 2026 in the project chat: the eight commands and the arm's length rules, mounting as plain files, the constitution, phase 0 first, and who runs the phase 1 trial on peela. A review of the documents followed the same day, and its fixes are part of this phase's PR.

## Built

| Step | State |
| --- | --- |
| 0.1 Readers and the general checker, with tests | Done. Carried from branch `claude/project-thread-xk7sdb` after reading each file against the PRD. No change |
| 0.2 Formats and planted cases. Context as a folder | Done. Three formats, 37 cases. The test base's context moved to `evals/prd/base/context/library.md` |
| 0.3 Command with `check` and `checklist` only | Done. `path` and `codes` not carried. `cli.py` now only reads arguments. The checklist logic is in `prayog/checklist.py` |
| 0.4 Two skills and the skill tests | Done. Added tests: no paper path, no server or installer name |
| 0.5 Constitution tests | Done. `tests/test_command.py`: built-in library only, no network module imported, command list, and the three door files |
| 0.6 Test workflow, VERSION, README, licence | Done. `VERSION` is 4.0.0-scratch.0. The licence is MIT, the file the repo already had, unchanged |
| 0.7 Decision files | Done. 17 files in `docs/decisions/` |

## Tests

T1 and T2: `python3 -m unittest discover -s tests -t .`

```
Ran 30 tests in 0.151s

OK
```

The 37 planted cases run inside that suite: each command-checked case gives exactly its own code, each judgement case and the clean case give none.

`bin/prayog check evals/prd/base/items/INIT-LIB-001/prd.md` prints `pass: no findings from the command's checks`.

## Not run

- T3. No agent has run either skill. This is phase 1, steps 1.6 and 1.7.
- The Agent Skills validator. Phase 1, step 1.4.
- The GitHub Actions workflow result for this branch was not read.
- "A new session of Cursor and of Claude Code each shows the constitution loaded" was not tried in either tool. The file locations were checked against the tools' documentation only.
- The network test is a check that no module imports a network library. The suite was not run on a machine with the network off.

## Exit

| Exit line | State |
| --- | --- |
| The suite passes | Met |
| `prayog` accepts only `check` and `checklist` | Met |
| Every file on the branch is named by the PRD's project structure | Met, with one addition: `prayog/checklist.py`, one module per command as the constitution asks |
| A new session of each tool shows the constitution loaded | Not tried. For the person to confirm on first use |
| No behaviour added beyond the trial slice | Met |

## Questions

1. Both skills now say "run `prayog next`" for where their paper goes, and `next` does not exist until phase 1 step 1.2. Options: (a) build a first form of `next` in phase 1 that reads only the papers in the repo, (b) keep `path` until phase 2. Recommendation and what the plan now says: (a), because a second route to a path is what the eight-command rule forbids.

## Learned

- Command: the trial slice had `path` as a command and the PRD folds it into `next`, which was planned for phase 2. Skills need the path in phase 1. The PRD and the plan now bring a first form of `next` into phase 1.
- Format: nothing new.
- Skill: nothing new. Neither skill has been run.
- Context: nothing new.
