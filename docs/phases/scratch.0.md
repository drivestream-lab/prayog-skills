# scratch.0 evidence

## Agreement

The person agreed the PRD and the build plan on 24 December 2026. The builder copied this line from the phase 0 "Needs from the person" note.

## Built

- PF-01: done except the phase 1 part. `prayog checklist prd --all` lists every PRD attribute. The skill test waits for phase 1.
- PF-02: done. A judgement that names a rule is refused when the format is loaded.
- PF-03: done. A paper with no header makes `check` exit 2.
- PF-04: done. A PRD of 2,600 words fails with PRD-M11. The planted case pads 2,600 words onto the clean base.
- PF-05: done except the phase 1 part. The path is in `formats/prd.toml`. A test fails if the command contains a paper path. The `next` example and the skill test wait for phase 1.
- PF-06: done. Each eval base keeps one item folder.
- PF-07: done. A paper with format 7 is refused.
- CM-01: done. The checker applies the twelve rule types of the PRD. A new attribute of an existing type needs no code change.
- CM-02: done. A missing author and an unknown expectation report PRD-G01, PRD-M05 and PRD-M06 in one run.
- CM-03: done. Pass is 0, findings 1, refused 2. A missing file gives 2.
- CM-04: done. The suite ran on Python 3.15.3 with no packages installed.
- CM-05: done. Every attribute has a planted case. `tests/codes.py` lists the codes. Removing a case would fail `test_each_attribute_has_a_planted_case`.
- CM-07: done. `tests/test_command.py` fails if a command module imports a network module from the list in that test.
- MS-01: done. Every judgement case passes the command clean.

No skill was carried. `path` and `codes` were not carried. `codes` is `tests/codes.py`.

### Carry against the PRD

Each carried file was read against the PRD first.

Formats and cases changed as follows:

- Split the trial's single `evals/prd/` tree into `evals/brief/`, `evals/prd/` and `evals/review/`, matching the PRD structure of one clean base per paper.
- Moved the trial `context.md` into `context/programme.md` in each base.
- Added `status` to the review header and to REV-G01, because PF-03 requires every paper header to name its status. Added REV-G04 for the three allowed status values.
- Added PRD-M12 (`field-count`) and PRD-M13 (`field-when`), with cases `prd-question-one-option` and `prd-approved-question-unanswered`.
- Added cases `review-no-status` and `review-header-bad-status`.
- Left the trial skills, `path`, `codes`, `evals/score.py` and the trial `legacy/` tree uncarried.

## Tests

T1: `python3 -m unittest discover -s tests -t .`

```
..........................usage: prayog [-h] {check,checklist} ...
prayog: error: argument command: invalid choice: 'path' (choose from 'check', 'checklist')
....
----------------------------------------------------------------------
Ran 30 tests in 0.323s

OK
```

T2: 41 cases, 41 passing. 39 attributes, each with a planted case. Judgement cases and the clean base give no command finding. Command-checked cases give exactly their own code.

T3: not run. Phase 0 has no skill.

Also run:

- `./bin/prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `pass: no findings from the command's checks` and exited 0.
- `./bin/prayog check no-such.md` printed `refused: NO-FILE: cannot read no-such.md: No such file or directory` and exited 2.

## Not run

- T3, because phase 0 carries no skill.
- T4, because phase 0 has no walk on peela.
- Held-back cases, which belong to phase 1 (MS-05).
- The Agent Skills validator, because there is no skill.

## Exit

- 0.A1: met. Suite output is under Tests.
- 0.A2: met. 39 attributes, 41 cases, T2 passing.
- 0.A3: met. `tests/test_command.py`.
- 0.A4: for the reviewer. File list below.
- 0.A5: for the reviewer. Carry list is under Built.
- 0.A6: not met yet. The person opens Cursor and Claude Code.
- 0.A7: for the person. Requirement lines are under Built.
- 0.A8: for the reviewer.
- 0.A9: for the reviewer, after the review.

### File list

```
.cursor/rules/constitution.mdc
.github/workflows/test.yml
.gitignore
AGENTS.md
CLAUDE.md
LICENSE
README.md
VERSION
bin/prayog
docs/build-plan.md
docs/constitution.md
docs/decisions/ (001 to 032, and README.md)
docs/engineering-prd.md
docs/phases/scratch.0.md
evals/brief/base/context/programme.md
evals/brief/base/items/INIT-LIB-001/brief.md
evals/brief/cases/ (8 cases)
evals/plant.py
evals/prd/base/context/programme.md
evals/prd/base/items/INIT-LIB-001/brief.md
evals/prd/base/items/INIT-LIB-001/prd-review.md
evals/prd/base/items/INIT-LIB-001/prd.md
evals/prd/cases/ (23 cases)
evals/review/base/context/programme.md
evals/review/base/items/INIT-LIB-001/prd-review.md
evals/review/cases/ (10 cases)
formats/brief.toml
formats/prd.toml
formats/review.toml
prayog/__init__.py
prayog/__main__.py
prayog/checker.py
prayog/checklist.py
prayog/cli.py
prayog/formats.py
prayog/paper.py
tests/__init__.py
tests/codes.py
tests/test_checker.py
tests/test_command.py
```

`.gitignore`, `prayog/__init__.py`, `prayog/__main__.py` and `tests/__init__.py` are on the branch and are not named as files in the PRD project structure. `.gitignore` was already on `feature/v4-scratch`. The three package files are how `bin/prayog` starts `python3 -m prayog` and how the tests import `tests.codes`.

## Questions

1. Should `.gitignore`, `prayog/__init__.py`, `prayog/__main__.py` and `tests/__init__.py` be named in the PRD project structure, or should 0.A4 treat them as allowed package and ignore files?
   - (a) Name them in the PRD structure.
   - (b) Leave 0.A4 as "named by the structure", and record these four as accepted extras.
   - Recommendation: (a), because 0.A4 is a file-list check and an unnamed file will keep coming back.

## Learned

- command: refusal codes need a home. Decision 032 lists the ones phase 0 uses.
- format: the trial review header had no status. PF-03 applies to every paper, including a review.
- command: the trial broken-header test replaced a line with itself, so it never refused. The carried test now writes invalid TOML.
