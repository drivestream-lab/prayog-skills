# Evals (Phase 4)

Measures whether a lane's skills behave the same across models and runtimes,
following [references/prompt-architecture.md](../references/prompt-architecture.md).
Start: the PM lane. Harness: `scripts/eval/` (stdlib only).

## What is measured

| Dimension | Question | Grader |
|---|---|---|
| Artifact validity | Do the files pass the lane validators? | `artifact_grader.py` (outline_lint, prd_lint, questions_lint, readiness_lint) |
| Turn discipline | One question per message, full body in chat, then a slim picker (choices and the recommended one) when the runtime has one, no artifact or log write before the answer, read scope kept | `trace_grader.py` on the transcript |
| Decision ownership | Were the owner's `ask: always` decisions put to the owner? | `must_ask.py` (expected kinds per case) |
| Judge quality | Does `/run-readiness` catch defects only a judge can see? | `planted.py` (lint-clean candidates with a planted defect) |
| Cost | Turns and tokens | from the transcript |
| Walk record | Did a real walk end valid, and how did it go (questions, rounds, candidates, promote, owner decisions)? | `scripts/walk_check.py` on the meta repo's files — no transcript needed |

## Layout

| Path | Content |
|---|---|
| `workspace/` | A throwaway meta repo the harness copies per run; skills are mounted as launchpad mounts them (symlinks), plus `prayog-skills/` |
| `cases/pm/*.json` | A brief, the skill, the expected must-ask kinds, the simulated PM policy, and the file that marks the run done |
| `planted/*.json` | Judge-only defects applied to `planted/base/` (each must stay lint-clean) |
| `planted/spec/*.json` | Spec-lane judge-only defects (`"lane": "spec"`) applied to `planted/spec/base/` (a meta clone and a service repo); each must keep spec_lint and tests_lint clean; the judge is `/review-spec` |

## Commands

```bash
# drive a skill headless with the simulated PM, then grade
python3 scripts/eval/run_evals.py run evals/cases/pm/outline-a.json --runtime claude --model sonnet
python3 scripts/eval/run_evals.py run evals/cases/pm/outline-a.json --runtime cursor-agent --model <cursor model>

# judge quality: plant each defect, run /run-readiness, check detection
python3 scripts/eval/run_evals.py planted evals/planted --runtime claude --model sonnet

# grade a manual walk (Cursor agent transcript or Claude Code session)
python3 scripts/eval/run_evals.py grade-transcript <transcript.jsonl> --skill write-outline \
    --id INIT-XXX-001 --picker --expect shape,adjacent-change,exposure,data-flow,success

# check a walk from its files (any phase) and keep the record for the report
python3 scripts/walk_check.py <meta>/docs INIT-XXX-001 --json > runs/walk-001/walk.json

# matrix of every result.json (and walk.json) under runs/
python3 scripts/eval/run_evals.py report runs
```

Runs land in `runs/` (git-ignored): `transcript.jsonl`, `result.json` and the
workspace the run left.

## Notes

- **Simulated PM.** Answers by policy (`recommend`, or `scripted` answers per
  question), so runs are comparable; human walks remain the qualitative check.
- **Headless runtimes have no question picker.** Live runs grade `no-picker`
  as not applicable; manual walks graded with `--picker` check it.
- **Fresh context.** Each planted run starts a new session, so the judge never
  shares the author's context.
- Live runs use the runtime's CLI (`claude`, `cursor-agent`) and its account.
