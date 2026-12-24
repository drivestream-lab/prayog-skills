# Prayog from scratch

`4.0.0-scratch.1`. A delivery harness built from first principles: skills for the steps that
need judgement, paper formats that state what a good paper has, and one command that checks
everything a script can check. People and agents use it the same way.

This is the first slice. It covers one paper, the PRD, end to end.

| Part | Where | What it is |
|---|---|---|
| Formats | `formats/*.toml` | The one place a paper's attributes are written: brief, PRD, review |
| Command | `prayog/`, `bin/prayog` | One checker for every paper. Python's built-in library only |
| Skills | `skills/` | `write-requirements` and `review-paper` |
| Tests | `tests/` | Every finding code has a planted fault that triggers it |
| Planted faults | `evals/prd/` | A clean brief, PRD and review, and 37 cases that each break one attribute |
| rc.9.2 | `legacy/` | Everything from `v3.0.0-rc.9.2`, unchanged, for reference. Not shipped |

## The command

```
bin/prayog check <paper.md>         every finding; exit 0 pass, 1 findings, 2 refused
bin/prayog checklist prd            what the reviewer judges   (--all adds what the command checks)
bin/prayog path prd <item id>       where a paper lives
bin/prayog codes                    every finding code
```

A check that cannot read its input refuses with exit 2. It never passes by default.

## How a paper is written

A paper is Markdown with a TOML header between `+++` lines. The command reads only fixed shapes:
`## Section`, `### ID title`, `- **Field:** value` and plain bullets. It never interprets wording.
See `evals/prd/base/items/INIT-LIB-001/` for a brief, a PRD and a review.

## Three kinds of rule

| Kind | Example | Checked by |
|---|---|---|
| guarantee | the header names the author | the command |
| mechanical | each requirement traces to an expectation in the brief | the command |
| judgement | each example can be tested | the reviewer |

Each attribute is one entry in its format file. Adding one needs no code, as long as one of the
ten rule types in `prayog/checker.py` can express it. Anything else is a judgement.

## Tests

```
python3 -m unittest discover -s tests -t .
```

The tests prove the command's side. They do not run an agent. To measure `review-paper`, plant a
case, give the copy to a reviewer, and score its review:

```
python3 evals/plant.py evals/prd/cases/prd-missing-party.toml /tmp/run1
# run review-paper on /tmp/run1/items/INIT-LIB-001/prd.md; never show it the case file
python3 evals/score.py evals/prd/cases/prd-missing-party.toml /tmp/run1/items/INIT-LIB-001/prd-review.md
```

There are 8 judgement cases and 1 clean case. Repeat each several times, because results vary.

## Not in this release

The other 12 skills, the board, tools over MCP, the runner, the item record, run records and the
version upgrade. `gh` may be used while building this harness. No skill may call it, and a test
enforces that.
