---
name: resolve-solution
description: >-
  After promote, the owner closes, in person, everything open on the promoted
  solution: every open question, assumption and decision-packet entry (owner
  decisions agents answered for the owner), and the review of the promoted
  solution — every gap the chosen design leaves open and everything the lanes
  after the gate will need, put one at a time with a recommendation, pros and
  cons. The skill records each answer and the review, and folds none. Use when
  a step's Next line names it.
disable-model-invocation: true
---

# Resolve solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

The solution lane's judge collects every owner decision agents answered for the owner into the lane's
**decision packet** (`docs/solution/{id}-decisions.md`, the solution gate's `packet`) through every candidate
loop; the packet never holds a loop. This skill is the packet's other half, **after promote**: **its user is
the owner**, a person deciding in person, and every answer recorded here is the owner's
(`answered-by: owner`). When the owner resolves and what happens to the answers is
`prayog-skills/references/decision-packet.md` § When the owner resolves: after promote
(`resolve-before-promote`) and before the promoted solution is judged (`judged-before-resolved`).

In one sitting:

- **Everything open on the promoted solution** is answered or overridden: every open entry of the packet,
  every open question in `docs/solution/{id}-questions.md` and every open assumption, spike and `[assumed]`
  fact the promoted solution still rests on (the review's sweep finds them: `later-lane`, `open-assumption`,
  `open-spike`, `assumed-rests-on`).
- **The review** of the promoted solution (§ Review the promoted solution).
- **No fold.** The answers wait in the packet and the review record; `/write-solution`'s fold applies them
  (`owner-unfolded`, `review-unfolded`).

This skill decides nothing for the owner and **never folds**.

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or handed to a
named later lane, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input | Mandatory |
|---|---|
| the promoted solution (`docs/solution/{id}.md`) | the lane's own, edited here |
| the packet (`docs/solution/{id}-decisions.md`) and the question log (`docs/solution/{id}-questions.md`) | the lane's own, edited here |
| the papers each entry's `from` names and the files its `rests-on` cites | read as needed |

## Review the promoted solution (gap closure)

The solution gate names a `review` (contract `gates.solution.review`, its sweep); the owner reviews the
promoted solution every time — an empty review is confirmed in one line, never skipped. Its job: the lanes
after the gate find nothing the owner could have closed now.

1. **Sweep.** `python3 prayog-skills/bin/prayog lint solution-gaps docs/solution/{id}.md` lists the entries
   (`review <check> <ref>`). Write each into the packet (`prayog ask record <the packet> --open`, its round
   the next cycle, `from: review <check> <ref>`, `raiser:` this skill) **before asking**, so what was found
   is on record if the owner stops halfway.
2. **Each entry is a full question** (`prayog-skills/references/question-message.md` § Body): the question,
   the recommendation first **and why**, and the options with pros, cons and an **edit** column — exactly
   what the option changes in the promoted solution.
3. **Ask one entry per turn** (`prayog-skills/references/question-message.md` § Asking, § Targets). The owner accepts
   the recommendation, picks another option, modifies it (show the changed edit and confirm it before you
   record), or answers on a role's behalf (`declared-by: <role>`). **This is where the owner brings an outside
   party's answer**: ask for the answer, never offer "check it later" as an option; an owner without it
   leaves the entry open and the gate waits.
4. **Record each answer, never its edit.** The chosen option's edit is the fold's to apply once the promoted
   solution is judged minor.
5. **Record the review in the promoted solution** (manifest `review`, the one field this skill writes there):
   `{cycle, status: resolved, entries: [{q, from, answer}], comments}`. It outlives the packet the gate drops.

## Sequence

Follow these steps in order. They are not advice.

1. **Read** `prayog-skills/references/question-message.md` and the packet. Refuse `resolve-before-promote`
   while `docs/solution/{id}.md` does not exist.
2. **Check what moved.** Compare `checked-at` with the newest commit of each repo an entry's `rests-on`
   cites as `observed`; re-check what moved and say so in the entry's **When** line.
3. **Say what is in it**, in one short paragraph in chat: how many owner decisions (`blocks: true`), how
   many defaults (`blocks: false`), how many review entries.
4. **Ask** each open entry, one per turn, as `prayog-skills/references/question-message.md` § Asking
   defines; the body adds **Answered for you:** the entry's `provisional` answer and who gave it (`from`).
   Then the review (§ Review the promoted solution).
5. **On each answer**, record it: pipe the entry's body with a meta block — the answer, `answered-by:
   owner`, and the entry's `raiser`, `blocks`, `round`, `applies-to` — to `python3 prayog-skills/bin/prayog
   ask record <the packet>` (an open question of the log: `docs/solution/{id}-questions.md`); fix every
   finding. Defaults may be accepted together once the owner decisions are answered — never an
   `ask: always` entry (`batched-owner-decision`). If the owner pauses, leave the rest open and stop.
6. **Validate**: `python3 prayog-skills/bin/prayog check resolve-solution {id}` (`unreviewed-gap`,
   `bad-review-entry`, `review-unrecorded`, `resolve-before-promote`, `not-owner-answer`,
   `packet-status-drift`). Commit the packet, the log and the promoted solution.

## End of run

Follow `prayog-skills/references/next-step.md` § End. Its one line names what was resolved: confirmed,
changed.

## Stamp

The packet keeps the stamp the judge wrote on it (`prayog ask` writes a log's stamp once); this skill's
answers carry `answered-by: owner`. For reference:

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | resolve-solution |
| skill-version | 3.0.0-rc.9.3 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | the owner of the packet's decision kinds (`decision_kinds`) |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | decide |
| actor | from `prayog stamp` (the session's identity, never typed): the owner's login |
| actor-type | from `prayog stamp`: human |
| on-behalf-of | not this skill's: the owner answers in person |
| contributors | everyone else who wrote part of this paper, as logins; none of them signs it. Recording the review in the promoted solution adds this skill's actor to that paper's `contributors` |
| model | n/a — the owner is a person |

## NON-NEGOTIABLE

1. Its user is the owner. Record `answered-by: owner` only for the owner's own reply.
2. After promote only; one entry per turn, the full body every time, the provisional answer shown. Never
   decide for the owner.
3. Write the packet and the log through `prayog ask`. **Never fold**: never edit what the promoted solution
   decides — the review record (manifest `review`) is the one field written there.
4. An `ask: always` entry is answered on its own; only defaults are accepted together.
