---
name: evaluate-prd
description: >-
  Compare the PRD candidates readiness handed over, recommend one, and ask the PM which to
  promote; record the comparison and the PM's answer at docs/readiness/{id}/evaluation.md.
  Use once every candidate is handover yes or closed (a no-rival candidate 2).
disable-model-invocation: true
---

# Evaluate PRD

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Readiness judges each candidate alone; you are the only step that compares them. Score the candidates
against each other on the E rows the validator defines (`prayog/rules/papers/evaluate.py`), recommend one
with your reasons, and ask the PM the promote question. The PM's answer promotes, never your recommendation.
A candidate 2 that is the red team's no-rival record is closed: there is one candidate, nothing to compare,
and the PM is still asked.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Upstream (contract `steps.evaluate-prd.consumes`) | Mandatory |
|---|---|
| the candidates (`docs/prd/{id}/{n}.md`) | yes |
| the readiness report (`docs/readiness/{id}/report.md`), each candidate handover yes | yes |

## Sequence

1. Refuse a stale candidate: an answered question in `docs/readiness/{id}/questions.md` whose
   `applies-to` names a candidate that has no decision for it goes back to that candidate's author first.
2. With two candidates, score every E row: the better candidate (or `even`) and the reason, quoted from
   the candidates and the readiness report.
3. Recommend one candidate, with why.
4. Ask the PM which candidate to promote (decision kind `promote`), as
   `prayog-skills/references/question-message.md` § Asking defines, and record it with
   `python3 prayog-skills/bin/prayog ask record docs/readiness/{id}/questions.md`.
5. Write `docs/readiness/{id}/evaluation.md`: a `## comparison` and a `## recommendation` section, and the
   manifest the validator's docstring names. With the PM's answer, `promote_decision` is `{q, chosen_n, why}`
   in the PM's words and the handoff outcome is `pass`; until the PM answers it is `null` and the outcome
   is `needs-input`. After a return, the evaluation carries candidate 1's `returned`
   (`skills/write-prd/references/prd-schema.md`; `superseded-evaluation`).

Validate with `python3 prayog-skills/bin/prayog check evaluate-prd {id}`, then end the run as
`prayog-skills/references/next-step.md` § End defines.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | evaluate-prd |
| skill-version | 3.0.0-rc.9.2 |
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

1. Write only `docs/readiness/{id}/evaluation.md` (and the question log, for the promote question).
2. Never promote on your recommendation: only the PM's answer is `promote_decision`.
3. Never compare a stale candidate.
