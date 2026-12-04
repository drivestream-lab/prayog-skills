---
name: write-spec
description: >-
  Write this service's spec and work-manifest from the approved PRD and its
  grounding: behaviour, interfaces, data, engineering decisions (ADRs at
  MADR 4.0 where they qualify), acceptance tests and waves, all traced to the
  PRD. Writes docs/spec/{id}/. Use after ground-prd passes, before
  write-tests. One skill for a person and an agent.
disable-model-invocation: true
---

# Write spec

## Job

The tech lead turns the approved PRD and this repo's grounding into **how**
this repo builds it: behaviour per requirement, interfaces per contract,
data, the engineering decisions that need making, acceptance tests, and
waves of self-contained tasks. Every requirement in scope is traced from
behaviour to task to test. Engineering decisions stay in the lane and belong
to the **tech-lead** (`decision_kinds`): you draft and recommend; ADR
decisions (`ask: always`) are put to the tech lead as questions and the tech
lead decides, as product decisions are put to the PM. Product decisions are never
made here: an open product item goes back to the PM.

Outputs (contract paths):

- **spec** → `docs/spec/{id}/spec.md`
- **work-manifest** → `docs/spec/{id}/manifest.yaml`
- **spec-questions** → `docs/spec/{id}/questions.md` (when decisions need
  the tech lead's answer)
- **adr** → `{adr_dir}/adr-{nnnn}-{slug}.md` for each `adr-required`
  decision

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Gate.** Read the grounding report `docs/grounding/{id}/report.md`. It
   must pass `ground_lint.py` with verdict `in` and outcome `pass`; anything
   else is `ungrounded-prd` — stop. Read the PRD from the grounding's
   snapshot `docs/grounding/{id}/prd.md`, so the spec and the grounding use
   the same version (never `docs/prd/{id}.md` in this repo:
   `prd-not-from-meta`).
2. **Scope.** The in-scope REQs and the contracts this repo provides or
   consumes are the grounding's — no more, no fewer.
3. **Behaviour.** One `B-nn` per in-scope REQ, in this repo's terms, with
   the PRD's negative paths.
4. **Interfaces and data.** One interface per contract this repo provides
   or consumes; the data this initiative adds or changes, with ownership,
   lifetime and migrations.
5. **Decisions.** Every grounding `engineering` item and every choice steps
   3–4 forced becomes a decision `SD-nn` with a spec-lane kind (interface,
   data-model, module-boundary, adr, test-policy, wave-split) and a
   disposition from [references/adr.md](references/adr.md).
   **Must-ask triggers** decide which dispositions are the tech lead's call —
   not your judgment of whether the answer is obvious. Ask the **tech lead**
   (recommendation `adr-required` or the lighter disposition, with pros and
   cons and the behaviour difference) when the decision:
   - references a contract (`CTR-*`) — it crosses a service boundary;
   - is `data-model` — it shapes stored data;
   - is `interface` while the PRD declares untrusted input or personal data;
   - is `adr` or `adr-required`.
   Being asked does not make it an ADR. The question recommends the design
   option **and** its disposition: `tdd-only` by default, `adr-required` only
   when the ADR test in [references/adr.md](references/adr.md) passes (two
   viable options under the PRD and contracts, a run-time difference, needed
   by later initiatives, one concern not already recorded) — say which parts
   it passes. Options that break the PRD or a contract are not options.
   Ask (`question-message.md` § Asking): **Q1 only** in this turn — full
   body as chat text, then the picker, then end the turn. **On each
   answer:** recap it in one sentence, then ask the next question **with the
   full body again** and end the turn (`short-question`); one per turn;
   clerk each answer
   into `docs/spec/{id}/questions.md` and name it in the decision's `q`
   before writing the spec (`unasked-disposition`, `unasked-owner-decision`).
   An `adr-required` answer means an ADR file with its `concern`; first read
   the accepted ADRs in `adr_dir` and supersede one on the same concern
   rather than add a second (`overlapping-adr`). The spec states every
   decision in full; an ADR adds the architectural rationale, never replaces
   the decision.
6. **Acceptance tests.** At least one `AT-nn` per in-scope REQ: given /
   when / then and the proof kind.
7. **Waves and tasks.** Self-contained tasks: each names the files it
   touches, the context a builder loads (and only that), its dependencies,
   observable exit criteria and a proof command.
8. **Write** `spec.md` with its `## manifest`, `manifest.yaml` (JSON form)
   and the ADR files ([references/spec-schema.md](references/spec-schema.md)).
9. **Validate.** Run `python3 prayog-skills/scripts/spec_lint.py
   docs/spec/{id}/spec.md` (it runs `adr_lint.py` on every ADR) and fix
   every finding. Then stop and end the run (§ End of run).

If a decision would change what a user sees, stop: it is a product item
the grounding missed. Re-run `/ground-prd`, which routes it to the PM; do
not decide it here.

### Read scope

Read only: `docs/grounding/{id}/` (the report, questions and the PRD snapshot), this
repo's `source_roots`, tests, `docs/specification/` (as-built and ADRs),
`.harness/profile.yaml`, `AGENTS.md`, `README.md`, its build manifest, and
this initiative's own `docs/spec/{id}/`. Never other initiatives' specs,
chat or agent transcripts, or the skills repo's `tests/`
(`borrowed-answer`). Run the validators; do not read their source. Declare
every file read in the manifest `read` list.

### Question message

Use `prayog-skills/references/question-message.md` for **every** question
to the tech lead — read it before Q1: full body in chat (the decision, a
scenario and an example built from this PRD and this repo, options with
pros and cons and the behaviour difference between them, recommendation
and why), then the runtime's question tool, then end the turn. Q2 and every later question
carry the same full body as Q1 (table with pros and cons, example,
recommendation and why); a shorter follow-up is a failed run
(`short-question`). If your runtime has a question tool, call it for every
question after the chat body so the person can pick (`no-picker`); it never
replaces the body. `raiser` is `tech-lead`.

## End of run

Follow `prayog-skills/references/next-step.md`: one line saying what this
run produced, then the `Next:` (and any `Also:` / `Notes:`) lines that
`spec_lint.py` printed after `PASS`, **verbatim**. Never improvise the next step.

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
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | `owner/name` of this service repo |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Refuse `ungrounded-prd` and `prd-not-from-meta`.
2. Every in-scope REQ is traced to behaviour, a task and an acceptance test
   (`untraced-req`); every provided or consumed contract has an interface
   (`missing-interface`); every grounding engineering item is resolved by a
   decision (`unresolved-item`).
3. ADR decisions, and the disposition of every triggered decision, are the
   tech lead's answer, never your choice (`unasked-owner-decision`,
   `unasked-disposition`);
   ADR files follow MADR 4.0 and pass `adr_lint.py`; an accepted ADR is never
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

## Enforcement profiles

Works in both `mandate` and `github`. Spec, manifest and ADRs are repo files.
