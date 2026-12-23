---
name: write-prd-red
description: >-
  Red-team PRD candidate 1 and write candidate 2 at docs/prd/{id}/2.md: steelman each of
  candidate 1's load-bearing claims, attack that strongest form, and write the strongest
  rival shape for the same job — or, when no shape is stronger, the no-rival record that
  shows the attacks that failed. Revise candidate 2 when its judge sends it back. Use when
  a step's Next line names it.
disable-model-invocation: true
---

# Write PRD (red)

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Attack candidate 1 and write what the attack finds: the strongest other shape that meets the **same
objective** (`prayog-skills/references/objective.md`), as candidate 2 — or the record that there is no stronger shape. You are candidate 2's only author: you draft
it and you revise it in its own loop. You never touch candidate 1, the live PRD, a readiness paper or the
evaluation; you never judge a candidate and you never compare two.

The red team's record lives in **candidate 2's own manifest** (`red_team`,
`skills/write-prd/references/prd-schema.md`): the verdict, every attack and why the verdict follows. A
rival differs from candidate 1 **in shape**, never only in wording; a no-rival record **shows the attacks
that failed**.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.write-prd-red.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd-candidate` (`docs/prd/{id}/1.md`): candidate 1 as readiness passed it | yes | this lane's branch |
| `outline` (`docs/outline/{id}.md`) | no | this lane's branch |
| the brief (`prayog-skills/references/sources.md` § The brief) | context | the meta repo |
| the support skill `strategy-red-team` (contract `lanes.pm.support`), run on candidate 1 | the method | — |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

### Read scope

Read only the inputs above, the question log `docs/readiness/{id}/questions.md` (the answers candidate 1
settled), live `docs/prd/*.md` (to know what a shape would touch) and `.prayog/service-catalog*.yaml`. The manifest's `read` lists every file read (`borrowed-answer`).

## Sequence

### Draft

1. **Run the attack in another context.** Run `strategy-red-team` on `docs/prd/{id}/1.md` as
   `prayog-skills/references/judge-context.md` defines for the rival's author (a new chat or a sub-agent
   given only the files).
2. **Name each load-bearing claim by its id.** A claim is what candidate 1 rests on: its shape decision,
   a kill assumption, a requirement the job needs, an exposure or a data flow it accepts. Every attack
   names the claim it attacks by candidate 1's id (`PDC-01`, `ASM-02`, `REQ-03`; `unanchored-attack`).
3. **Steelman, then attack.** State each claim in its **strongest form** — the version candidate 1's
   author would defend, with the brief's and the outline's facts behind it — then attack that version,
   never a weaker one. A finding of `strategy-red-team` is a claim, not a fact: check it against the
   brief, the outline and candidate 1's own text, and drop one the text answers. **Never invent a
   weakness** candidate 1 does not have.
4. **Ask before you reopen.** A finding that would reopen a decision candidate 1 carries from the PM is
   asked of the PM first, as `prayog-skills/references/question-message.md` § Asking and § Targets define, and
   recorded with `python3 prayog-skills/bin/prayog ask record docs/readiness/{id}/questions.md`.
5. **Write candidate 2** at `docs/prd/{id}/2.md`:
   - **Rival** — an attack lands and a shape that meets the same objective exists: write it to the PRD
     schema, its manifest carrying candidate 1's `objective` word for word (`objective-changed`) and
     `red_team` with `verdict: rival`, the attacks and `why` (how its shape differs from candidate 1's; the
     cost of candidate 1 it removes, if any). A shape that breaks a `must_hold` line is no rival. Its shape differs — an item added, dropped or changed, or a
     shape decision of its own (`source_stage: write-prd-red`) — never only its words (`same-shape`).
     Handoff outcome `pass`.
   - **No rival** — every attack failed: candidate 2 is its stamp and manifest alone (`candidate`,
     `red_team` with `verdict: no-rival`, `handoff`, `read`, `sources`), no body. It shows at least the
     contract's number of attacks (`steps.write-prd-red.red-team.no-rival-min-attacks`), each with
     `holds`: why the claim held (`thin-no-rival`). Handoff outcome `no-rival`.
6. **The same job: carry what candidate 1 settled.** Every closed assumption keeps its status and every
   readiness decision its `q`; reopen only what this shape changes (`reopens`; `uncarried-answer`,
   `bad-reopen`). After a return, candidate 2 carries candidate 1's `returned` (`superseded-candidate`).

### Revise

When candidate 2's judge sends it back, fold its findings and the answers that apply to candidate 2 into
`docs/prd/{id}/2.md`, in place: the prose and the manifest together, never the manifest alone. The
`red_team` record stays as the attack wrote it.

Validate with `python3 prayog-skills/bin/prayog check write-prd-red {id}`, then end the run as
`prayog-skills/references/next-step.md` § End defines.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-prd-red |
| skill-version | 3.0.0-rc.9.3 |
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
2. The same objective as candidate 1; a rival keeps every `must_hold` line. Attack each claim's strongest form; never invent a weakness, never write
   a weaker rival to have one.
3. Every attack names candidate 1's claim by its id, and every claim is checked against the brief and the
   outline before it counts.
4. A rival differs in shape; a no-rival record shows the attacks that failed.
5. `prayog check write-prd-red` passes before you stop: `red-team-unattacked`, `unanchored-attack`,
   `same-shape`, `objective-changed`, `thin-no-rival`, `uncarried-answer`, `bad-reopen`, `superseded-candidate`,
   `bad-stamp-lane`, `bad-handoff`, `borrowed-answer`.
