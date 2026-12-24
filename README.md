# prayog-skills v4, from scratch

A software delivery harness: paper formats, one `prayog` command, skills and
planted-fault tests, for people and agents delivering a programme of many repos.

This branch, `feature/v4-scratch`, started empty on purpose. The previous line
stays at the tag `v3.0.0-rc.9.2`.

## Documentation

The documents below are the source. A change to any of them is a pull request.

| Document | For |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | The whole system on one page: layers, where truth lives, who writes what, how a lane is added, people and agents as one organisation |
| [docs/constitution.md](docs/constitution.md) | The rules that hold while building. Coding tools load it on every session |
| [docs/engineering-prd.md](docs/engineering-prd.md) | What to build: requirements, file shapes, commands, mounting, structure |
| [docs/build-plan.md](docs/build-plan.md) | The phases, the steps in each, and the tests that prove a phase is finished |
| `docs/phases/` | The evidence file and the review file of each finished phase. The folder appears with phase 0 |
| [docs/decisions/](docs/decisions/README.md) | Why each design decision was made |

## Building a phase

Give a coding agent this instruction, one phase per session:

> Build phase N of `docs/build-plan.md`. Follow `docs/constitution.md`. Your
> target is the phase's acceptance table. Stop when your lines of it are met,
> write the evidence file, and open the PR. Do not start phase N+1.

A phase is then reviewed by a second agent, walked on a real programme by a
person, merged and tagged. Phases 1 to 5 are one lane of delivery each.

Phase 0 holds the paper reader, the format reader, the general checker, `check`, `checklist`, and the brief, PRD and review formats.
