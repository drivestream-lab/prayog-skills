# Evals

Measures whether a lane's skills behave the same across models and runtimes,
following [references/prompt-architecture.md](../references/prompt-architecture.md).
Start: the PM lane. Harness: `tools/eval/` (stdlib only).

## What is measured

| Dimension | Question | Grader |
|---|---|---|
| Artifact validity | Do the files pass the lane validators? | `artifact_grader.py` (prayog lint outline, prayog lint prd, prayog lint questions, prayog lint readiness) |
| Turn discipline | One question per message, full body in chat and the reply in chat (no picker), no artifact or log write before the answer, read scope kept | `trace_grader.py` on the transcript |
| Decision ownership | Were the owner's `ask: always` decisions put to the owner? | `must_ask.py` (expected kinds per case) |
| Judge quality | Do `/run-readiness`, `/review-spec`, `/review-solution` and `/review-contract` catch defects only a judge can see — and do `/write-prd-red` and `/write-solution-red` attack a planted claim and `/evaluate-prd` and `/evaluate-solution` name a planted difference? | `planted.py` (lint-clean papers with a planted defect, and a clean control per judge) |
| Cost | Turns and tokens | from the transcript |
| Walk record | Did a real walk end valid, and how did it go (questions, rounds, candidates, promote, owner decisions)? | `bin/prayog check prd <id> --record` on the meta repo's files — no transcript needed |

## Layout

| Path | Content |
|---|---|
| `workspace/` | A throwaway meta repo the harness copies per run; skills are mounted as the setup mounts them (symlinks), plus `prayog-skills/` |
| `cases/pm/*.json` | A brief, the skill, the expected must-ask kinds, the simulated PM policy, and the file (or glob) that marks the run done. `intake_from_prompt: true` (`triage-context`) checks an agent PM passes only text a person gave it: every line of the stored intake's context is in the prompt (`artifact_grader.intake_from_prompt`) |
| `planted/*.json` | Judge-only defects applied to `planted/base/` (each must stay lint-clean), plus `clean-control.json`: the base unchanged, which a fair judge hands over (`"control": true`); a spec's `overlay` (under `planted/overlays/`) adds earlier papers — `owner-decision-by-policy` plants an owner decision answered by policy, which the judge must put in the decision packet when it hands candidate 1 over (`handover`), for /resolve-decisions to put to the owner after promote, rather than carry to the gate; `mentioned-not-settled` names an open kill assumption in an earlier question's words while it targets a row, which the judge must still ask (`asked_target`: mentioned is not settled); `checker-fact` closes an assumption by the role that checked it, which the judge folds and keeps out of the packet (`packet_lacks`); `objective-changed` and `repos-in-pm-lane` put in the prose what the lint refuses in the manifest (a narrowed objective, an appetite split by repo), for R1 or H1; `context-gap` brings an intake with no policies and a blocking policy question, which the judge tags `context-gap: policies` (`context_gap`). Every log and packet the judge writes is graded by `prayog lint questions` (`untargeted`, `bad-target`, `unregistered-assumed`, `fact-in-packet`) and every PRD by `prayog lint prd` (`close-mismatch`) |
| `planted/design/base/` | The design lanes' base: a meta repo (`eval-meta`: PRD, catalogue, `programme.json` listing the solution-design repo), the solution-design repo (`eval-design`: impact map, solution candidate 1 and the signed solution, questions; the solution lanes run there) and three service repos (`eval-api` provides CTR-01 v1 and v2, each with its OpenAPI spec; `eval-web` consumes it; `eval-worker` is out). The build keeps the papers of the lane's stage (candidate 1 before promote; the signed solution after the solution gate), makes each a git repo and writes each repo's seed commit where a paper cites `{sha:<repo>}` |
| `planted/solution/*.json` | `/review-solution` defects on candidate 1, one per row D1–D8 (D5 also by an out the judge disagrees with), plus `clean-control.json`; the impact map and candidate 1 stay lint-clean |
| `planted/solution-red/*.json`, `planted/solution-evaluate/*.json` | `/write-solution-red` (the planted decision attacked by its id in a rival) and `/evaluate-solution` (the planted difference named in its X row; `planted/design/overlays/solution-evaluate/eval-design/` adds the red team's rival and its judgement), each with a `clean-control.json` scored on the paper passing its lint |
| `planted/contract/*.json` | `/review-contract` defects for I1 to I5, plus `clean-control.json`; the contract stays lint-clean |
| `planted/red/*.json`, `planted/evaluate/*.json` | `/write-prd-red` (the planted claim attacked by its id in a rival) and `/evaluate-prd` (the planted difference named in its E row), each with a `clean-control.json` scored on the paper passing its lint |
| `planted/spec/*.json` | Spec-lane judge-only defects (`"lane": "spec"`) applied to `planted/spec/base/` (a meta clone and a service repo); each must keep prayog lint spec and prayog lint tests clean; the judge is `/review-spec` |

## Commands

```bash
# drive a skill headless with the simulated PM, then grade
python3 tools/eval/run_evals.py run evals/cases/pm/outline-a.json --runtime claude --model sonnet
python3 tools/eval/run_evals.py run evals/cases/pm/outline-a.json --runtime cursor-agent --model <cursor model>

# judge quality: plant each defect, run the lane's judge, check detection
python3 tools/eval/run_evals.py planted evals/planted --runtime claude --model sonnet
python3 tools/eval/run_evals.py planted evals/planted/solution --runtime claude --model sonnet
python3 tools/eval/run_evals.py planted evals/planted/contract --runtime claude --model sonnet

# grade a manual walk (Cursor agent transcript or Claude Code session)
python3 tools/eval/run_evals.py grade-transcript <transcript.jsonl> --skill write-outline \
    --id INIT-XXX-001 --expect shape,adjacent-change,exposure,data-flow,success

# check a walk from its files (any phase) and keep the record for the report
python3 bin/prayog check prd INIT-XXX-001 --repo <meta> --record --json > runs/walk-001/walk.json

# matrix of every result.json (and walk.json) under runs/
python3 tools/eval/run_evals.py report runs
```

Runs land in `runs/` (git-ignored): `transcript.jsonl`, `result.json` and the
workspace the run left.

## Notes

- **Simulated PM.** Answers by policy (`recommend`, or `scripted` answers per
  question), so runs are comparable; human walks remain the qualitative check.
- **No picker on any runtime.** Questions are asked and answered in chat;
  a question tool call is `picker-call` — Cursor's `AskQuestion` and Claude
  Code's `AskUserQuestion` alike (`tests/fixtures/traces/`, one chat and one
  picker transcript per runtime). The chat transcripts carry the one documented
  question body (`references/question-message.md` § Body), which
  `tests/test_ask.py` also runs through `prayog ask record` (#185): one example, one
  parser, both runtimes.
- **Fresh context.** Each planted run starts a new session, so the judge never
  shares the author's context.
- Live runs use the runtime's CLI (`claude`, `cursor-agent`) and its account.
