# prayog-skills v4, from scratch

A software delivery harness: paper formats, one `prayog` command, skills and
planted-fault tests, for people and agents delivering a programme of many repos.

This branch, `feature/v4-scratch`, started empty on purpose. The previous line
stays at the tag `v3.0.0-rc.9.2`.

## Documentation

The documents below are the source. A change to any of them is a pull request.

| Document | For |
| --- | --- |
| [docs/constitution.md](docs/constitution.md) | The rules that hold while building. Coding tools load it on every session |
| [docs/engineering-prd.md](docs/engineering-prd.md) | What to build: requirements, file shapes, commands, mounting, structure |
| [docs/build-plan.md](docs/build-plan.md) | The phases, the steps in each, and the tests that prove a phase is finished |
| [docs/phases/](docs/phases/) | The evidence file of each finished phase |
| [docs/decisions/](docs/decisions/README.md) | Why each design decision was made |

## Building a phase

Give a coding agent this instruction, one phase per session:

> Build phase N of `docs/build-plan.md`. Follow `docs/constitution.md`. Stop at
> the phase's exit and write its evidence file. Do not start phase N+1.

## Try what exists

Needs Python 3.11 or newer and nothing else.

```
python3 -m unittest discover -s tests -t .
bin/prayog check evals/prd/base/items/INIT-LIB-001/prd.md
bin/prayog checklist prd
```
