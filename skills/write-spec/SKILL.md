---
name: write-spec
description: >-
  Write this service's spec and work-manifest from the signed solution, the PRD
  and this repo's grounding: behaviour, interfaces, data, engineering decisions (ADRs at
  MADR 4.0 where they qualify), acceptance tests and waves, all traced to the
  PRD. Writes docs/spec/{id}/. Use after ground-solution passes, before
  write-tests. One skill for a person and an agent.
disable-model-invocation: true
---

# Write spec

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn the signed solution, the PRD and this repo's grounding into **how**
this repo builds it: behaviour per requirement, interfaces per contract,
data, the engineering decisions that need making, acceptance tests, and
waves of self-contained tasks. Every requirement in scope is traced from
behaviour to task to test. Engineering decisions stay in the lane and belong
to their owner (contract `decision_kinds`): you draft and recommend; ADR
decisions (`ask: always`) are put to their owner as questions and the owner
decides. Product decisions are never made here: an open product item goes
back to the PRD.

Outputs (contract paths):

- **spec** → `docs/spec/{id}/spec.md`
- **work-manifest** → `docs/spec/{id}/manifest.yaml`
- **spec-questions** → `docs/spec/{id}/questions.md` (when decisions need
  the owner's answer)
- **adr** → `{adr_dir}/adr-{nnnn}-{slug}.md` for each `adr-required`
  decision
- **migration-plan** → `docs/migration/{id}.md`, for the kinds the contract
  names on the artifact (`artifacts.migration-plan.kinds`)

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.write-spec.consumes`) | Mandatory | Read from |
|---|---|---|
| `grounding-report` (`docs/grounding/{id}/report.md`) | yes | this lane's branch |
| `solution` (`docs/solution/{id}.md`) | yes | the solution-design repo's integration branch |
| `contract` (`contracts/{id}-{contract}/v{version}/contract.md`): each one this repo provides or consumes | no | its provider's integration branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only § Read scope, plus
   `prayog-skills/references/question-message.md` — every question in this
   run uses it.
2. **Gate.** Read the grounding report `docs/grounding/{id}/report.md`. It
   must pass `prayog lint ground` with verdict `in` and outcome `pass`; anything
   else is `ungrounded-solution` — stop. Read the solution from the grounding's
   snapshot `docs/grounding/{id}/solution.md`, so the spec and the grounding use
   the same version, and the PRD on meta's integration branch (never
   `docs/prd/{id}.md` in this repo: `prd-not-from-meta`).
3. **Scope.** The in-scope REQs and the contracts this repo provides or
   consumes are the grounding's — no more, no fewer.
4. **Decisions inventory — before drafting.** Every grounding `engineering`
   item, every contract this repo provides or consumes, and the data the
   PRD's flows require become decisions `SDC-nn` with a spec-lane kind
   (interface, data-model, module-boundary, adr, test-policy, wave-split) and
   a disposition from [references/adr.md](references/adr.md).
   **Must-ask triggers** decide which are the owner's call — not your
   judgment of whether the answer is obvious. List, **in order**, every
   decision that:
   - references a contract (`CTR-*`) — it crosses a service boundary;
   - is `data-model` — it shapes stored data;
   - is `interface` while the PRD declares untrusted input or personal data;
   - is `adr` or `adr-required`.
   That list is this run's questions; its length is `{total}` in
   `Q{id} — {title} · round {r}, {i} of {k}`. Each recommends the design option **and** its
   disposition — `spec-only` by default, `adr-required` only when
   the ADR test in [references/adr.md](references/adr.md) passes (two viable options
   under the PRD and contracts, a run-time difference, needed by later
   initiatives, one concern not already recorded); say which parts it
   passes. Options that break the PRD or a contract are not options.
5. **Ask** (`prayog-skills/references/question-message.md` § Asking, § Targets): one question per turn, Q1 first.
6. **On each answer**, record it: pipe the question's body with a meta block (the answer, `raiser`,
   `blocks`, `round`; `applies-to: 1`, the default: one document; and, for
   the log's stamp on the first record, `actor`, `actor-type`, `model`) to `python3 prayog-skills/bin/prayog ask
   record docs/spec/{id}/questions.md` — it checks the body and runs `prayog lint questions` — and fix
   every finding.
   If the person pauses, record each open question with `prayog ask record docs/spec/{id}/questions.md --open` (empty `answer`) and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
   When every listed question is answered, name each answer in its
   decision's `q` (`unasked-disposition`, `unasked-owner-decision`). An
   `adr-required` answer means an ADR file with its `concern`; first read the
   accepted ADRs in `adr_dir` and supersede one on the same concern rather
   than add a second (`overlapping-adr`). The spec states every decision in
   full; an ADR adds the architectural rationale, never replaces the decision.
7. **Behaviour.** One `BEH-nn` per in-scope REQ, in this repo's terms, with
   the PRD's negative paths. A new decision that drafting surfaces and a
   trigger fires on is asked the same way (steps 5–6), raising `{total}`.
8. **Interfaces and data.** One interface per contract this repo provides
   or consumes, as decided; the data this initiative adds or changes, with
   ownership, lifetime and migrations. For a contract this repo **consumes**,
   build against the **signed contract** in the provider repo:
   `../<provider>/contracts/{id}-{contract}/v{version}/contract.md` and its spec
   (on the provider's integration branch; the solution names the provider and
   version). Then, for how the provider builds it, read the provider's
   `docs/spec/{id}/spec.md` § interfaces (a clone beside this repo, or a file
   on its integration branch through the forge,
   `prayog-skills/references/forge-reads.md`) and the meta PRD's `CTR-*` row,
   and **cite** the provider's interface (repo, path, `CTR-*`) instead of
   restating it; this repo's interface says only how it calls and what it
   does on each answer.
9. **Acceptance tests.** At least one `ACT-nn` per in-scope REQ: given /
   when / then and the proof kind.
10. **Waves and tasks.** Self-contained tasks: each names the files it
   touches, the context a builder loads (and only that), its dependencies,
   observable exit criteria and a proof command.
11. **Write** `spec.md` with its `## manifest`, `manifest.yaml` (JSON form),
   the ADR files and, for a kind that carries one, the migration plan
   ([references/spec-schema.md](references/spec-schema.md)). Publish your best-effort `estimate` (this repo's work, in `manifest.yaml`) as `prayog-skills/references/manifest-core.md` § Shared fields defines it; leave it out when you cannot size it.
   `round` is 1 on the first draft; revising after `/review-spec` findings
   bumps it (`prayog-skills/references/escalation.md`).
12. **Validate.** Run `python3 prayog-skills/bin/prayog check write-spec {id}` (it checks every ADR too)
   and fix every finding. Then stop and end the run (§ End of run).

If a decision would change what a user sees, stop: it is a product item
the grounding missed. It goes back to the grounding, which routes it to the
PRD; do not decide it here.

### Read scope

Read: `docs/grounding/{id}/` (the report, questions and the solution snapshot), the PRD on meta,
**anything in this repo** (code at any depth, tests, `docs/specification/`,
configs, build manifest) except another item's papers, and this
initiative's own `docs/spec/{id}/`. When the grounding names a
contract this repo consumes: the provider repo's `docs/spec/{id}/spec.md`
for that contract's interface (declare it as `../<provider>/docs/spec/{id}/spec.md`
from a clone, or `<owner>/<provider>:docs/spec/{id}/spec.md` through the
forge). Never other initiatives' specs,
chat or agent transcripts, or the skills repo's `tests/`
(`borrowed-answer`). Run the validators; do not read their source. Declare
every file read in the manifest `read` list.

### Question message

Every question to the owner is asked as
`prayog-skills/references/question-message.md` § Asking and § Targets define — read it
before Q1. Its scenario and example are built from this PRD and this repo,
and its options show the behaviour difference between them. `raiser` is this
lane's role (contract `lanes.spec.personas`).

## Contracts and waves (many repos, rc.9)

When the item has a signed solution (the solution-design clone's `docs/solution/{id}.md`),
each wave in the work-manifest declares the contracts it touches, as
`CTR-n@vN`:

- `provides`: the contract versions this repo **provides** and that wave
  builds (every contract the solution gives this repo as provider appears in
  one wave; `unprovided-contract`);
- `needs`: the contract versions this repo **consumes** that the wave builds
  against (`undeclared-need`): the signed version, as its contract and spec
  say; a library contract needs its release. How this repo's tests stand in
  for a provider not yet built is the repo's own verification strategy.

`/plan-build` in the solution-design repo reconciles these across repos into one order.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Manifest

`spec.md` ends with `## manifest`; `manifest.yaml` is the work-manifest.
Fields and rules: [references/spec-schema.md](references/spec-schema.md).
ADR format and dispositions: [references/adr.md](references/adr.md).
Shared fields follow `prayog-skills/references/manifest-core.md`.

Required spec sections: `behaviour`, `interfaces`, `data`, `decisions`,
`acceptance-tests`, `waves`, `manifest`.

## Stamp

Write these fields on `spec.md`, `questions.md` and the work-manifest's
`stamp` object. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-spec |
| skill-version | 3.0.0-rc.9.3 |
| kind | initiative (or the recorded kind) |
| repo | `owner/name` of this service repo |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Refuse `ungrounded-solution` and `prd-not-from-meta`. **Register every assumption handed to spec**
   (`status: carried`, `confirm_by.stage: spec`, by the PRD, impact map or solution), and every one the
   grounding report's register leaves `open`, in the work-manifest's
   register (`assumptions`, `prayog-skills/references/assumptions.md`), closed when the code or a decision here
   settles it, else open; naming it elsewhere is not registering it (`assumption-unregistered`). Nothing open
   crosses the spec gate (`assumption-open-at-gate`).
2. Every in-scope REQ is traced to behaviour, a task and an acceptance test
   (`untraced-req`); every provided or consumed contract has an interface
   (`missing-interface`); every grounding engineering item is resolved by a
   decision (`unresolved-item`).
3. ADR decisions, and the disposition of every triggered decision, are the
   owner's answer, never your choice (`unasked-owner-decision`,
   `unasked-disposition`);
   ADR files follow MADR 4.0 and pass `prayog lint adr`; an accepted ADR is never
   edited.
4. No product decision in the spec (`misrouted`).
5. Every task has files, context, exit criteria and a proof (`no-proof`,
   `thin-context`).
6. Do not write production code or tests (tests are `/write-tests`).
7. After the spec gate the work-manifest is protected: changing it reopens
   the spec.
8. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md` in the service repo. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.
