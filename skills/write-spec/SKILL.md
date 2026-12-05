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

1. **Read** only § Read scope, plus
   `prayog-skills/references/question-message.md` — every question in this
   run uses it.
2. **Gate.** Read the grounding report `docs/grounding/{id}/report.md`. It
   must pass `ground_lint.py` with verdict `in` and outcome `pass`; anything
   else is `ungrounded-prd` — stop. Read the PRD from the grounding's
   snapshot `docs/grounding/{id}/prd.md`, so the spec and the grounding use
   the same version (never `docs/prd/{id}.md` in this repo:
   `prd-not-from-meta`).
3. **Scope.** The in-scope REQs and the contracts this repo provides or
   consumes are the grounding's — no more, no fewer.
4. **Decisions inventory — before drafting.** Every grounding `engineering`
   item, every contract this repo provides or consumes, and the data the
   PRD's flows require become decisions `SDC-nn` with a spec-lane kind
   (interface, data-model, module-boundary, adr, test-policy, wave-split) and
   a disposition from [references/adr.md](references/adr.md).
   **Must-ask triggers** decide which are the tech lead's call — not your
   judgment of whether the answer is obvious. List, **in order**, every
   decision that:
   - references a contract (`CTR-*`) — it crosses a service boundary;
   - is `data-model` — it shapes stored data;
   - is `interface` while the PRD declares untrusted input or personal data;
   - is `adr` or `adr-required`.
   That list is this run's questions; its length is `{total}` in
   `Q{n} of {total}`. Each recommends the design option **and** its
   disposition — `tdd-only` by default, `adr-required` only when
   the ADR test in [references/adr.md](references/adr.md) passes (two viable options
   under the PRD and contracts, a run-time difference, needed by later
   initiatives, one concern not already recorded); say which parts it
   passes. Options that break the PRD or a contract are not options.
5. **Ask Q1 only** (`question-message.md` § Asking): write the question
   as JSON and run `python3 prayog-skills/scripts/ask.py show docs/spec/{id}/questions.md <<'EOF' … EOF`; fix every finding it prints. Then,
   in one turn: (a) **write its chat body verbatim in your reply** as chat text
   (the person never sees tool output — a picker with no text before it is `body-not-shown`) — heading
   `Q{n} of {total} — {title}`, the table with every option's pros and cons,
   the example, the recommendation and why; (b) pass its **picker payload as
   is** to your runtime's question tool — the picker **stands on its own**:
   its prompt carries the recommendation and why, each option label its pros
   and cons (`thin-picker`, `no-picker`); (c) **End your turn**
   (`body-not-shown`). Never call a write tool in the same turn as a question.
6. **On each answer:** recap it in one sentence, run `python3 prayog-skills/scripts/ask.py record docs/spec/{id}/questions.md <<'EOF' … EOF`
   with the question and the answer (it writes the persisted shape and runs
   `questions_lint.py`) and fix every finding, then render the next
   question with `ask.py show` and ask it **with the full body again** — the
   same table, pros and cons, example, recommendation and why as Q1 — and
   its self-contained picker, then **End your turn**. Q2 and every later
   question carry the same full body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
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
   ownership, lifetime and migrations.
9. **Acceptance tests.** At least one `ACT-nn` per in-scope REQ: given /
   when / then and the proof kind.
10. **Waves and tasks.** Self-contained tasks: each names the files it
   touches, the context a builder loads (and only that), its dependencies,
   observable exit criteria and a proof command.
11. **Write** `spec.md` with its `## manifest`, `manifest.yaml` (JSON form)
   and the ADR files ([references/spec-schema.md](references/spec-schema.md)).
   `round` is 1 on the first draft; revising after `/review-spec` findings
   bumps it (`prayog-skills/references/escalation.md`).
12. **Validate.** Run `python3 prayog-skills/scripts/spec_lint.py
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
