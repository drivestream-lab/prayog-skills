---
name: evaluate-solution
description: >-
  Compare the solution candidates their judge passed, blind and row by row
  (X1–X5), recommend one, ask the owner the promote question and record the
  comparison and the owner's answer (promote_decision) at
  docs/solution/{id}/evaluation.md. Never edits a candidate. Use when the next
  steps names it.
disable-model-invocation: true
---

# Evaluate solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Each candidate was judged alone; you are the only step that compares them. Score the candidates against
each other on the X rows, recommend one with your reasons, and ask the owner the promote question. **The
owner's answer promotes, never your recommendation**: it is recorded as `promote_decision`. A candidate 2
that is the red team's no-rival record is closed: there is one candidate, nothing to compare, and the owner
is still asked.

You write the evaluation and the promote question only. You **never edit a candidate** — a candidate that is
not ready to compare is refused and goes back to its author — and you never write the promoted solution.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.evaluate-solution.consumes`) | Mandatory | Read from |
|---|---|---|
| `solution-candidate` (`docs/solution/{id}/{n}.md`): the candidates | yes | this lane's branch |
| `solution-review` (`docs/solution/{id}-review.md`): each candidate's own judgement | yes | this lane's branch |
| `prd` (`docs/prd/{id}.md`): what the rows compare against | no | the meta repo's integration branch |
| `impact` (`docs/impact/{id}.md`): what the rows compare against | no | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

### Read scope

Read only the inputs above and the question log `docs/solution/{id}-questions.md`; the manifest's `read`
lists every file read (`borrowed-answer`).

## Blind

Compare in **another context than any candidate's author**, as `prayog-skills/references/judge-context.md`
defines: a new chat, or a sub-agent given only the files. Score from the files alone — never from a chat that
drafted, attacked or judged a candidate — and quote what each row rests on.

## Rows

One row per X id (registry `ids.checks.X`, `prayog-skills/references/ids.md`), each naming the better
candidate (`better: n`) or `even`, with the reason quoted from the candidates and the review:

| Row | Compares |
|---|---|
| X1 delivers the PRD | which lands every requirement of the PRD and its objective (`prayog-skills/references/objective.md`) more fully, with fewer of them resting on a question; a candidate that breaks a `must_hold` line is no rival — every row names the other |
| X2 cost | which touches fewer repos and contracts, and asks fewer consumers to change |
| X3 risk | which carries fewer or better-mitigated risks to a requirement (the review's risks) |
| X4 reversibility | which is cheaper to undo or change once built: fewer breaking versions, fewer one-way doors |
| X5 readiness | which its judge found readier: fewer accepted rows, fewer open questions and spikes |

With one candidate (a no-rival candidate 2) there are no rows (`missing-row`).

## Sequence

1. **Refuse what is not ready to compare.** A candidate its judge has not passed in this pass
   (`unready-candidate`), or one with an answered question that applies to it and is not folded into it
   (`stale-candidate`), goes back to its author; you do not edit it. After a return, compare only this
   pass's candidates (`superseded-evaluation`).
2. **Score every X row** (§ Rows), blind (§ Blind).
3. **Recommend** one candidate, with why (`recommend {n, why}`).
4. **Ask the owner the promote question** (decision kind `solution-choice`) — which candidate goes on, your
   recommendation first and why — as `prayog-skills/references/question-message.md` § Asking and § Targets define, and
   record it with `python3 prayog-skills/bin/prayog ask record docs/solution/{id}-questions.md`.
5. **Write `docs/solution/{id}/evaluation.md`**: a `## comparison` and a `## recommendation` section and the
   manifest (`prayog lint evaluate-solution`'s docstring). With the owner's answer, `promote_decision` is
   `{q, chosen_n, why}` — `why` in the owner's words — and the handoff outcome is `pass`; until the owner
   answers it is `null` and the outcome is `needs-input` (`promote-unasked`). After a return, the evaluation
   carries candidate 1's `returned`.

Validate with `python3 prayog-skills/bin/prayog check evaluate-solution {id}`, then end the run as
`prayog-skills/references/next-step.md` § End defines.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | evaluate-solution |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | the lane's role from the contract (`lanes.solution.personas`) |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/solution/{id}/evaluation.md` (and the question log, for the promote question). Never edit
   a candidate.
2. Never promote on your recommendation: only the owner's answer is `promote_decision`.
3. Compare blind, from the files; never a candidate that is not ready.
4. `prayog check evaluate-solution` passes before you stop: `bad-candidates`, `unready-candidate`,
   `stale-candidate`, `missing-row`, `superseded-evaluation`, `promote-unasked`, `bad-stamp-lane`,
   `bad-handoff`, `borrowed-answer`.
