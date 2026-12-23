---
name: evaluate-prd
description: >-
  Compare the PRD candidates readiness passed, blind and row by row (E1–E5), recommend one,
  ask the PM the promote question and record the comparison and the PM's answer
  (promote_decision) at docs/readiness/{id}/evaluation.md. Never edits a candidate. Use
  when a step's Next line names it.
disable-model-invocation: true
---

# Evaluate PRD

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Each candidate was judged alone; you are the only step that compares them. Score the candidates against
each other on the E rows, recommend one with your reasons, and ask the PM the promote question. **The PM's
answer promotes, never your recommendation**: it is recorded as `promote_decision`. A candidate 2 that is
the red team's no-rival record is closed: there is one candidate, nothing to compare, and the PM is still
asked.

You write the evaluation and the promote question only. You **never edit a candidate** — a candidate
that is not ready to compare is refused and goes back to its author — and you never write the live PRD.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.evaluate-prd.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd-candidate` (`docs/prd/{id}/{n}.md`): the candidates | yes | this lane's branch |
| `readiness-report` (`docs/readiness/{id}/report.md`): each candidate's own judgement | yes | this lane's branch |
| `outline` (`docs/outline/{id}.md`): the job and the success measure the rows compare against | no | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

### Read scope

Read only the inputs above and the question log `docs/readiness/{id}/questions.md`; the manifest's `read`
lists every file read (`borrowed-answer`).

## Blind

Compare in **another context than any candidate's author**, as `prayog-skills/references/judge-context.md`
defines: a new chat, or a sub-agent given only the files. Score from the files alone — never from a chat
that drafted, attacked or judged a candidate — and quote what each row rests on.

## Rows

One row per E id (registry `ids.checks.E`, `prayog-skills/references/ids.md`), each naming the better
candidate (`better: n`) or `even`, with the reason quoted from the candidates and the readiness report:

| Row | Compares |
|---|---|
| E1 job | which meets the objective (`prayog-skills/references/objective.md`) more fully: its outcome, measure and first release; a candidate that breaks a `must_hold` line is no rival — every row names the other |
| E2 cost | which needs less to build for the same job (capabilities, states, surfaces) |
| E3 risk | which rests on fewer or better-evidenced kill assumptions |
| E4 reversal | which is cheaper to undo or change once built |
| E5 readiness | which readiness found readier (fewer accepted rows, fewer open questions) |

With one candidate (a no-rival candidate 2) there are no rows (`missing-row`).

## Sequence

1. **Refuse what is not ready to compare.** A candidate readiness did not pass (`unready-candidate`), or
   one with an answered question that applies to it and is not folded into it (`stale-candidate`), goes
   back to its author; you do not edit it. After a return, compare only this pass's candidates
   (`superseded-evaluation`).
2. **Score every E row** (§ Rows), blind (§ Blind).
3. **Recommend** one candidate, with why (`recommend {n, why}`).
4. **Ask the PM the promote question** (decision kind `promote`) — which candidate to promote, your
   recommendation first and why — as `prayog-skills/references/question-message.md` § Asking and § Targets define,
   and record it with `python3 prayog-skills/bin/prayog ask record docs/readiness/{id}/questions.md`.
5. **Write `docs/readiness/{id}/evaluation.md`**: a `## comparison` and a `## recommendation` section and
   the manifest (`prayog lint evaluate`'s docstring). With the PM's answer, `promote_decision` is
   `{q, chosen_n, why}` — `why` in the PM's words — and the handoff outcome is `pass`; until the PM
   answers it is `null` and the outcome is `needs-input` (`promote-unasked`). After a return, the
   evaluation carries candidate 1's `returned`.

Validate with `python3 prayog-skills/bin/prayog check evaluate-prd {id}`, then end the run as
`prayog-skills/references/next-step.md` § End defines.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | evaluate-prd |
| skill-version | 3.0.0-rc.9.3 |
| kind | initiative |
| repo | `owner/name` of the meta repo |
| role | the lane's role from the contract (`lanes.pm.personas`) |
| lane | pm (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/readiness/{id}/evaluation.md` (and the question log, for the promote question). Never
   edit a candidate.
2. Never promote on your recommendation: only the PM's answer is `promote_decision`.
3. Compare blind, from the files; never a candidate that is not ready.
4. `prayog check evaluate-prd` passes before you stop: `bad-candidates`, `unready-candidate`,
   `stale-candidate`, `missing-row`, `superseded-evaluation`, `promote-unasked`, `bad-stamp-lane`,
   `bad-handoff`, `borrowed-answer`.
