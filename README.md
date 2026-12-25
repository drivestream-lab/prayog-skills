# Prayog

Prayog is a delivery harness: formats for the papers a programme writes, one command that decides what a script can decide, and skills that hold the judgement.

A ten minute try, from this repo:

1. `python3 -m prayog checklist brief --all`
2. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md`

Mounting a programme is in `docs/mounting.md`. What a programme must have that files cannot provide is in `docs/programme-needs.md`.

## Documents

| Document | Answers | Where |
| --- | --- | --- |
| Engineering PRD | What to build: requirements with ids, file shapes, commands, mounting, structure | `docs/engineering-prd.md` |
| Build plan | In what order, in which phase, and how each phase is proved | `docs/build-plan.md` |
| Constitution | The rules that hold in every phase | `docs/constitution.md` |
| Decisions | Why each choice was made, with the options tested and the evidence | `docs/decisions/` |

## Build phase

One phase per session. The whole instruction is:

> Build phase N of `docs/build-plan.md`. Follow `docs/constitution.md`. Your target is the phase's acceptance table. Stop when your lines of it are met, write the evidence file, and open the PR. Do not start phase N+1.
