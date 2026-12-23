---
name: write-solution-red
description: >-
  Red-team solution candidate 1 and write candidate 2 at docs/solution/{id}/2.md:
  steelman each of candidate 1's load-bearing design decisions, attack that
  strongest form, and write the strongest rival design for the same PRD — one
  that differs in shape (other repos, other interfaces or contracts, another
  data owner) — or, when no design is stronger, the no-rival record that shows
  the attacks that failed. Revise candidate 2 when its judge sends it back. Use
  when a step's Next line names it.
disable-model-invocation: true
---

# Write solution (red)

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Attack candidate 1 and write what the attack finds: the strongest other design that meets the **same PRD**,
as candidate 2 — or the record that there is no stronger design. You are candidate 2's only author: you draft
it and you revise it in its own loop. You never touch candidate 1, the promoted solution, the review or the
evaluation; you never judge a candidate and you never compare two.

The red team's record lives in **candidate 2's own manifest** (`red_team`,
`skills/write-solution/references/solution-schema.md`): the verdict, every attack and why the verdict
follows. A rival differs from candidate 1 **in shape** — the repos it touches, its interfaces and contracts,
or who owns which data, compared by structure — never only in wording or rollout; a no-rival record **shows
the attacks that failed**.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.write-solution-red.consumes`) | Mandatory | Read from |
|---|---|---|
| `solution-candidate` (`docs/solution/{id}/1.md`): candidate 1 as its judge passed it | yes | this lane's branch |
| `prd` (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |
| `impact` (`docs/impact/{id}.md`): the superset both candidates share | yes | this lane's branch |
| the support skill `strategy-red-team` (contract `lanes.solution.support`), run on candidate 1 | the method | — |
| the code of the impacted repos, where an attack rests on it | context | `prayog-skills/references/code-access.md` |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

### Read scope

Read only the inputs above, the question log `docs/solution/{id}-questions.md` (the answers candidate 1
settled) and the service catalog. Declare every file read in `read` (`prayog-skills/references/code-access.md`
§ Read scope; `borrowed-answer`).

## Sequence

### Draft

1. **Run the attack in another context.** Run `strategy-red-team` on `docs/solution/{id}/1.md` in another
   context than candidate 1's author, as `prayog-skills/references/judge-context.md` defines (a new chat or a
   sub-agent given only the files).
2. **Name each load-bearing decision by its id.** A load-bearing decision is what candidate 1 rests on: a
   decision (`SLD-nn`) or a contract (`CTR-nn`) — the repos it touches, an interface, a provider, who owns a
   piece of data. Every attack names the decision it attacks by candidate 1's id (`unanchored-attack`).
3. **Steelman, then attack.** State each decision in its **strongest form** — the version candidate 1's
   author would defend, with the PRD's requirements and the code behind it — then attack that version, never a
   weaker one. A finding of `strategy-red-team` is a claim, not a fact: check it against the PRD, the impact
   map and the code, and drop one they answer. **Never invent a weakness** candidate 1 does not have.
4. **Ask before you reopen.** A finding that would reopen an answer candidate 1 carries from its owner is
   asked of the owner first, as `prayog-skills/references/question-message.md` § Asking and § Targets define, and recorded
   with `python3 prayog-skills/bin/prayog ask record docs/solution/{id}-questions.md` (`applies-to: 2`).
5. **Write candidate 2** at `docs/solution/{id}/2.md`:
   - **Rival** — an attack lands and a design that meets the same PRD and its objective
     (`prayog-skills/references/objective.md`) exists: write it to the solution schema, its manifest carrying
     `candidate: 2` and `red_team` with `verdict: rival`, the attacks and `why` (how its shape differs from
     candidate 1's; the cost of candidate 1 it removes, if any). A design that breaks a `must_hold` line of the
     PRD's objective is no rival. Its shape differs — other repos (it may touch
     fewer than the impact map; the map is the superset), another interface or contract, another data owner
     (`data`) — never only its words or its rollout (`same-shape`). Handoff outcome `pass`.
   - **No rival** — every attack failed: candidate 2 is its stamp and manifest alone (`item`, `candidate`,
     `red_team` with `verdict: no-rival`, `handoff`, `read`, `sources`), no body. It shows at least the
     contract's number of attacks (`steps.write-solution-red.red-team.no-rival-min-attacks`), each with
     `holds`: why the decision held (`thin-no-rival`). Handoff outcome `no-rival`.
6. **The same PRD: carry what candidate 1 settled.** Every answered question that applies to candidate 2
   is folded (`folded`). After a return, candidate 2 carries candidate 1's `returned`
   (`superseded-candidate`).

### Revise

When candidate 2's judge sends it back, fold its findings and the answers that apply to candidate 2 into
`docs/solution/{id}/2.md`, in place: the prose and the manifest together, never the manifest alone. The
`red_team` record stays as the attack wrote it.

Validate with `python3 prayog-skills/bin/prayog check write-solution-red {id}`, then end the run as
`prayog-skills/references/next-step.md` § End defines.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-solution-red |
| skill-version | 3.0.0-rc.9.3 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | the lane's role from the contract (`lanes.solution.personas`) |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/solution/{id}/2.md` (and the question log, for a question you asked).
2. The same PRD as candidate 1. Attack each decision's strongest form; never invent a weakness, never write a
   weaker rival to have one.
3. Every attack names candidate 1's decision by its id, and is checked against the PRD, the map and the code
   before it counts.
4. A rival differs in shape; a no-rival record shows the attacks that failed.
5. `prayog check write-solution-red` passes before you stop: `red-team-unattacked`, `unanchored-attack`,
   `same-shape`, `thin-no-rival`, `superseded-candidate`, `not-impacted`, `bad-stamp-lane`, `bad-handoff`,
   `borrowed-answer`.
