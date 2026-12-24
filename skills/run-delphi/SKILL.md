---
name: run-delphi
description: >-
  Run a multi-expert Delphi review of PRD candidate 1 before /run-readiness.
  Recruits domain, technology and business experts (a specialist only when the
  domain needs one), each a separate agent that researches independently and
  walks each key blocker (identical solution in the domain, practicality,
  feasibility). Assessments are shared, a discussion round follows, and a round
  report scores the key blockers solved by consensus. Accepted above 80%;
  otherwise repeated, at most 3 rounds, then escalated. After each round the
  open questions go to the PM one per turn. Writes docs/delphi/{id}/ and revises
  candidate 1 in place with provenance. Never closes a PM-authority item.
disable-model-invocation: true
---

# Run Delphi

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Settle, with evidence, the domain-convention, technology, security, compliance and
operations blockers of PRD candidate 1 **before** `/run-readiness` spends the PM's
readiness rounds on them, and put what the panel cannot settle to the PM.

The panel advises; it never decides for the PM. Kill assumptions, the problem's
evidence, scope appetite and the kill line stay the PM's
([references/protocol.md](references/protocol.md) § PM-authority fence).
`/run-readiness` stays the independent judge of the revised candidate.

**Lane and role.** pm lane; the lane's role from the contract (`lanes.pm.personas`); act author of the Delphi record.

## Placement

After `write-prd@candidate-1` and before `run-readiness@candidate-1`
(`workflow.yaml`).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start. On a re-run, read
`docs/delphi/{id}/` first and continue at the first unfinished round or the first
unanswered PM question, its number unchanged. When the promoted PRD returned as candidate 1 (`returned` on
`docs/prd/{id}/1.md`), the earlier pass's Delphi papers count for nothing: run the panel again
and record candidate 1's `returned` in each new round report's manifest.

## Inputs

| Input (contract `steps.run-delphi.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd-candidate` (`docs/prd/{id}/1.md`): candidate 1 as `/write-prd` wrote it | yes | this lane's branch |
| `outline` (`docs/outline/{id}.md`): settled outline decisions, assumptions and appetite | no | this lane's branch |
| `intake` (`docs/intake/{id}.md`): the PM's ask and context | no | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog claim` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

### Read scope

The inputs above, `docs/delphi/{id}.md`, `docs/delphi/{id}/**` and
`docs/prd/{id}/*.md`.

## Artifacts

| Artifact | Path |
|---|---|
| summary | `docs/delphi/{id}.md` |
| PM question log | `docs/delphi/{id}/questions.md` |
| blocker register of round `n` | `docs/delphi/{id}/rounds/{n}/blockers.md` |
| one assessment per expert | `docs/delphi/{id}/rounds/{n}/expert-{role}-assessment.md` |
| discussion | `docs/delphi/{id}/rounds/{n}/discussion.md` |
| round report | `docs/delphi/{id}/rounds/{n}/report.md` |

`/run-delphi` revises `docs/prd/{id}/1.md` in place from the Delphi record. The
candidate keeps its `write-prd` stamp; the Delphi record is the provenance.

## Sequence

1. **Register.** Extract the key blockers and advisory items
   ([references/protocol.md](references/protocol.md) § Key blockers) into
   `docs/delphi/{id}/rounds/1/blockers.md`, marking PM-authority items.
2. **Recruit.** The domain, technology and business experts, plus a specialist
   only if the domain needs one ([references/experts.md](references/experts.md)).
3. **Round `n` (at most 3):**
   1. **Independent assessments.** Launch each expert as a separate agent with
      only the expert brief. Each researches web and data sources and writes its
      three-step solution walk to
      `docs/delphi/{id}/rounds/{n}/expert-{role}-assessment.md`. No expert sees
      another's assessment of this round before posting.
   2. **Share and discuss.** When every assessment is posted, share them all and
      run the discussion round into `docs/delphi/{id}/rounds/{n}/discussion.md`,
      one section per expert, on the disagreements, trade-offs and new
      sub-questions.
   3. **Score and report.** Give each key blocker its status, compute the solved
      percentage and the verdict (accepted above 80%, repeat, or escalated after
      round 3), and write `docs/delphi/{id}/rounds/{n}/report.md` with its manifest.
4. **Ask the PM.** After each round, put every item the round leaves for the PM
   to the PM, **one question per turn**, as
   `prayog-skills/references/question-message.md` § Asking and § Targets define
   (protocol § PM questions after each round). Record each answer with
   `python3 prayog-skills/bin/prayog ask record docs/delphi/{id}/questions.md`; a
   pause records the open questions with `prayog ask record … --open`.
5. **Repeat or stop.** On `repeat`, write the next round's `blockers.md` with
   what is still open and run the next round. Stop after an accepted round, or
   after round 3.
6. **Modify the PRD.** Update `docs/delphi/{id}.md` (summary), then revise
   `docs/prd/{id}/1.md` in place from the Delphi record: consensus
   outcomes and the PM's answers folded, each with `source_stage: delphi` (and
   the PM's `q` where the PM answered), open items left open for
   `/run-readiness` (protocol § PRD changes and provenance).
7. **Validate** with `python3 prayog-skills/bin/prayog check run-delphi {id}` and
   `python3 prayog-skills/bin/prayog lint prd docs/prd/{id}/1.md`, fix every
   finding, then end the run as `prayog-skills/references/next-step.md` § End
   defines.

## Outcome

| When | Outcome |
|---|---|
| the last round is accepted or escalated, every PM question after each round is answered, and candidate 1 is revised | `pass` |
| a PM question is open, or a round ended in `repeat` and the next has not run | `needs-input` |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-delphi |
| skill-version | 3.0.0-rc.10 |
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

1. Write only under `docs/delphi/{id}`, `docs/delphi/{id}.md` and the revised `docs/prd/{id}/1.md`.
2. Each expert is a separate agent and works independently before sharing.
3. Real sources only: every web claim carries a URL retrieved in the run. Never invent a URL, a competitor feature, a statute or a benchmark.
4. Never close a PM-authority item: a kill assumption, the problem's evidence, scope appetite, the kill line.
5. Acceptance is strictly above 80% of key blockers solved by consensus; at most 3 rounds; escalate after round 3.
6. Every question to the PM uses the full question-message body, one per turn.
7. `prayog check run-delphi` passes before the step hands on.
