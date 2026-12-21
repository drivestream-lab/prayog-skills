---
name: write-prd-red
description: >-
  Write PRD candidate 2 at docs/prd/{id}/2.md from a red-team attack on candidate 1: the
  stronger shape for the same job, or, when there is none, candidate 2 as its manifest
  alone with the reasons. Revise candidate 2 when its judge sends it back. Use once
  candidate 1 is handover yes; run-readiness judges candidate 2 alone.
disable-model-invocation: true
---

# Write PRD (red)

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Attack candidate 1 and write what the attack finds: the strongest other shape for the **same job**, as
candidate 2 — or the record that there is no stronger shape. You are candidate 2's only author: you draft
it and you revise it in its own loop; `/write-prd` never touches it, and you never touch candidate 1.
`/run-readiness` judges candidate 2 alone; only `/evaluate-prd` compares the two.

The attack is the curated community skill `strategy-red-team` (contract `lanes.pm.support`), run in a fresh
context on candidate 1. Its findings are claims, not facts: a claim counts only once you have checked it
against the brief and candidate 1's own text. Never invent a weaker rival to have one.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Upstream (contract `steps.write-prd-red.consumes`) | Mandatory |
|---|---|
| candidate 1 (`docs/prd/{id}/1.md`), handover yes | yes |
| the outline (`docs/outline/{id}.md`) and the brief (`prayog-skills/references/sources.md` § The brief) | no |

## Sequence

### Draft

1. Run `strategy-red-team` on `docs/prd/{id}/1.md` in a fresh context (a new chat or a sub-agent given
   only that file).
2. Check every claim it makes against the brief and candidate 1; drop a claim the text answers.
3. When a finding would reopen a decision candidate 1 carries from the PM, ask the PM before you act on
   it, as `prayog-skills/references/question-message.md` § Asking defines, and record it with
   `python3 prayog-skills/bin/prayog ask record docs/readiness/{id}/questions.md`.
4. Write `docs/prd/{id}/2.md` to the PRD schema (`skills/write-prd/references/prd-schema.md`): the
   stronger shape for the same job, its manifest carrying the `red_team` block — `verdict: rival`,
   `attacks: [{claim, attack}]` (each load-bearing claim of candidate 1 and the attack on its steelman)
   and `why` (the cost of candidate 1 this shape removes) — handoff outcome `pass`.
   When no shape is stronger, write candidate 2 as its stamp and manifest alone (`candidate`, `red_team`
   with `verdict: no-rival`, the attacks and why each holds, `handoff`, `read`, `sources`), no body — handoff
   outcome `no-rival`.
5. **The same job: carry what candidate 1 settled.** Every closed assumption keeps its status and every
   readiness decision its `q`; reopen only what this shape changes (`reopens`, in the schema;
   `uncarried-answer`, `bad-reopen`). After a return, candidate 2 carries candidate 1's `returned`
   (`superseded-candidate`).

### Revise

When `/run-readiness` sends candidate 2 back, fold its findings and the answers that apply to candidate 2
into `docs/prd/{id}/2.md`, in place.

Validate with `python3 prayog-skills/bin/prayog check write-prd-red {id}`, then end the run as
`prayog-skills/references/next-step.md` § End defines.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-prd-red |
| skill-version | 3.0.0-rc.9.2 |
| kind | initiative |
| repo | `owner/name` of the meta repo |
| role | the lane's role from the contract (`lanes.pm.personas`) |
| lane | pm (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/prd/{id}/2.md` (and the question log, for a question you asked).
2. The same job as candidate 1; never a weaker rival to have one.
3. Every claim checked against the brief before it counts.
