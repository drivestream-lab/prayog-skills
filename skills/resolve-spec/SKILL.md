---
name: resolve-spec
description: >-
  The spec lane's last clearing point, before its gate: the owner closes, in
  person, everything still open across the item that this repo's spec rests
  on — every open assumption of a register, every open spike, every
  unanswered question (defaults too) and every `[assumed]` fact — and reviews
  the spec. The skill records each answer and the review; it decides nothing
  for the owner. Use when a step's Next line names it.
disable-model-invocation: true
---

# Resolve spec

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

The spec gate lets nothing open cross it (`prayog-skills/references/assumptions.md` § The lifecycle): no
assumption open in any register of the item's signed papers or of this repo's work-manifest, no spike open, no
question of a log the gate drops without an answer. This skill drives each to closed. **Its user is the owner**
(the owner of the packet's decision kinds), deciding in person; every answer recorded here is the owner's
(`answered-by: owner`).

The lane's **decision packet** (`docs/spec/{id}/decisions.md`, the spec gate's `packet`) holds what is put to
the owner, in the shape and order `prayog-skills/references/decision-packet.md` defines. In one sitting:

- **Every open entry of the packet** is answered or overridden.
- **The review** of the spec (§ Review the spec): what the sweep finds open, one entry each.
- **Each close lands in the register** (`assumptions` of `docs/spec/{id}/manifest.yaml`): `confirmed` /
  `refuted` with who checked it and the source, or `overridden` by its owner — the closes
  `prayog-skills/references/assumptions.md` defines. A code fact the plan settles is handed to `plan`, the
  only lane after this one.

A refuted assumption the spec rests on is not closed by rewording it: the answer says what changes, and the
spec's author applies it before the gate.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input | Mandatory |
|---|---|
| the spec and the work-manifest (`docs/spec/{id}/spec.md`, `docs/spec/{id}/manifest.yaml`) | the lane's own, edited here |
| the packet (`docs/spec/{id}/decisions.md`) and the lane's question logs (the gate's `*-questions` with `drop-at: spec`) | the lane's own, edited here |
| the papers each entry's `from` names and the files its `rests-on` cites | read as needed |

## Review the spec (gap closure)

The spec gate names a `review` (contract `gates.spec.review`, its sweep); the owner reviews the spec every time —
an empty review is confirmed in one line, never skipped. Its job: nothing open reaches the build.

1. **Sweep.** `python3 prayog-skills/bin/prayog lint spec-gaps docs/spec/{id}/spec.md` lists the entries
   (`review <check> <ref>`: `open-assumption`, `open-spike`, `open-question`, `assumed-rests-on`). Write each
   into the packet (`prayog ask record <the packet> --open`, its round the next cycle, `from: review <check>
   <ref>`, `raiser:` this skill) **before asking**, so what was found is on record if the owner stops halfway.
2. **Each entry is a full question** (`prayog-skills/references/question-message.md` § Body): the question,
   the recommendation first **and why**, and the options with pros, cons and an **edit** column — exactly what
   the option changes in the register or the spec. An open assumption's options are its closes, each with
   what it changes.
3. **Ask one entry per turn** (`prayog-skills/references/question-message.md` § Asking, § Targets). The owner accepts the
   recommendation, picks another option, modifies it (show the changed edit and confirm it before you
   record), or answers on a role's behalf (`declared-by: <role>`). **The owner brings an outside party's
   answer here**: ask for the answer, never offer "check it later" as an option; an owner without it leaves
   the entry open and the gate waits.
4. **Record each answer.** A close goes into the work-manifest's register with its `status_note` (who closed
   it, and how); an answered question of a lane log is answered in place (`prayog ask record <the log>`).
5. **Record the review in the spec** (manifest `review`): `{cycle, status: resolved, entries: [{q, from,
   answer}], comments}`. It outlives the packet the gate drops.

## Sequence

Follow these steps in order. They are not advice.

1. **Read** `prayog-skills/references/question-message.md`, `prayog-skills/references/assumptions.md` and the
   packet.
2. **Check what moved.** Compare `checked-at` with the newest commit of each repo an entry's `rests-on` cites
   as `observed`; re-check what moved and say so in the entry's **When** line.
3. **Say what is in it**, in one short paragraph in chat: how many owner decisions (`blocks: true`), how many
   defaults (`blocks: false`), how many review entries.
4. **Ask** each open entry, one per turn; then the review (§ Review the spec).
5. **On each answer**, record it: pipe the entry's body with a meta block — the answer, `answered-by: owner`,
   and the entry's `raiser`, `blocks`, `round`, `applies-to` — to `python3 prayog-skills/bin/prayog ask record
   <the packet>`; fix every finding. Defaults may be accepted together once the owner decisions are answered —
   never an `ask: always` entry (`batched-owner-decision`). If the owner pauses, leave the rest open and stop.
6. **Validate**: `python3 prayog-skills/bin/prayog check resolve-spec {id}` (`unreviewed-gap`,
   `bad-review-entry`, `review-unrecorded`, `not-owner-answer`, `packet-status-drift`), then
   `python3 prayog-skills/bin/prayog check spec {id}` for what the gate still refuses
   (`assumption-open-at-gate`, `open-spike`, `unanswered-question`, `review-unresolved`). Commit the packet,
   the logs, the work-manifest and the spec.

## End of run

Follow `prayog-skills/references/next-step.md` § End. Its one line names what was resolved: confirmed,
refuted, overridden, handed on.

## Stamp

The packet keeps the stamp its first record wrote (`prayog ask` writes a log's stamp once); this skill's
answers carry `answered-by: owner`. For reference:

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | resolve-spec |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of this repo |
| role | the owner of the packet's decision kinds (`decision_kinds`) |
| lane | spec (from `delivery-contract.yaml` lanes) |
| act | decide |
| actor | from `prayog stamp` (the session's identity, never typed): the owner's login |
| actor-type | from `prayog stamp`: human |
| on-behalf-of | not this skill's: the owner answers in person |
| contributors | everyone else who wrote part of this paper, as logins; none of them signs it. Recording the review in the spec and the closes in the work-manifest adds this skill's actor to those papers' `contributors` |
| model | n/a — the owner is a person |

## NON-NEGOTIABLE

1. Its user is the owner. Record `answered-by: owner` only for the owner's own reply; decide nothing for them.
2. One entry per turn, the full body every time. An `ask: always` entry is answered on its own; only defaults
   are accepted together.
3. Write the packet and the logs through `prayog ask`. In the spec, the review record (manifest `review`) is
   the one field written; in the work-manifest, only the register's closes.
4. Nothing open crosses the gate: every entry is closed, or a code fact is handed to `plan` with who checks it
   and `if_false` (`prayog-skills/references/assumptions.md`).
