---
name: resolve-decisions
description: >-
  The owner closes what stands between the lane's paper and its gate, in
  person: the decision packet a lane's judge wrote (owner decisions agents
  answered for the owner), and in the PM lane, after promote, every open
  question, assumption and packet entry on the promoted PRD and the review of
  it — every gap the chosen shape leaves open and everything the lanes after
  the gate will need, put one at a time with a recommendation, pros and cons.
  The owner accepts, picks another option, answers in their own words (on a
  role's behalf if they consulted it), or sends an entry back; the skill
  records each answer and folds none. Use when a step's Next line names it.
disable-model-invocation: true
---

# Resolve decisions

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Agents can run a lane's rounds for its owner: they answer the owner's
questions **provisionally** (`answered-by: acting`, or under an answer
policy), and the lane's judge collects every such answer into one **decision
packet** (contract `decision_packet`; the gate's `packet` artifact — the PM
lane's is `docs/readiness/{id}/decisions.md`, a contract's
`docs/contracts/{id}/{contract}-decisions.md`; the solution lane resolves its
own at `/resolve-solution`). This skill is that packet's
other half: **its user is the owner**, a person deciding in person. Every
answer recorded here is the owner's (`answered-by: owner`); the gate refuses
until the packet is resolved and every answer in it is the owner's.

This skill decides nothing for the owner and **never folds**: it records the
answers, and the lane's judge routes them — confirmed answers stand, changed
ones are folded by the lane's author, a changed root
(`decision_packet.roots`) goes back to the outline.

### The PM lane: after promote

When the owner resolves, and what happens to the answers, is
`prayog-skills/references/decision-packet.md` § When the owner resolves: in the
PM lane, after promote (`resolve-before-promote`) and before the promoted PRD
is judged (`judged-before-resolved`). This skill's part, in one sitting:

- **Everything open on the promoted PRD** is answered or overridden: every
  open entry of the packet — the answers given for the owner and the
  assumptions waiting on an outside party (closed `open`, `brought-by`) — and
  every open question still on the promoted PRD, which the review's sweep
  finds (`later-lane`: `open-question-at-gate`).
- **The review** of the promoted PRD (§ Review the promoted paper).
- **No fold.** The answers wait in the packet and the review record; the
  fold of the promoted PRD applies them (`owner-unfolded`).

One skill for every lane that adopts a packet: the lane's gate names its
`packet` artifact; the steps below read whatever that artifact holds.

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or handed to a
named later lane, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Review the promoted paper (gap closure)

When the lane's gate names a `review` (contract `gates.<gate>.review`, its
sweep script — the PM lane's prd gate, a contract's gate), the owner reviews
the paper (the promoted PRD after promote and before it is judged; a contract
once it is judged) every time — an empty review is
confirmed in one line, never skipped. Its job: the lanes after the gate find
nothing the owner could have closed now.

1. **Sweep.** `python3 prayog-skills/bin/prayog lint <the gate's review> <the
   promoted paper>` lists the entries (`review <check> <ref>`) and the notes.
   Write each entry into the packet (`prayog ask record <the packet> --open`, its
   round the next cycle, `from: review <check> <ref>`, `raiser:` this
   skill) **before asking**, so what was found is on record if the owner
   stops halfway. A judgement entry (`guardrail-fit`) is written from your
   own reading of the paper: does what it measures catch the harm this shape
   can cause.
2. **Each entry is a full question** (`question-message.md` § Body): the
   question, When, the recommendation first **and why** — argued from the
   facts, never "you already said so" — and the options with pros, cons and
   an **edit** column: exactly what the option changes in the paper (ids
   added, fields changed, callouts added; the fold shape `{change, targets,
   new}`). An option that changes a root (`decision_packet.roots`) has the
   edit `back into the cycle`.
3. **Ask one entry per turn** (§ Sequence 4). The owner accepts the
   recommendation, picks another option, **modifies** it (show the changed
   edit and confirm it before you record), or sends it back. An answer may be
   given **on a role's behalf** — the owner consulted it (`declared-by:
   <role>`, a role of the registry `roles`; one the registry lacks is
   recorded with a warning, never refused). A fact so declared is evidence
   (`evidence: declared`, `declared_by: <role>`). **This is where the owner
   brings an outside party's answer** (legal, security, operations, a vendor):
   readiness never carries it past the gate (`carried-to-outside-party`), so
   the entry waits here until the owner has it. Ask for the answer, never offer
   "check it later" as an option: an owner without the answer yet leaves the
   entry open and the gate waits.
4. **Record each answer, never its edit.** The chosen option's edit is the
   fold's to apply once the promoted PRD is judged minor. A root answered
   differently: record it and say the item goes back into the cycle.
5. **Record the review in the paper** (manifest `review`, the one field this
   skill writes there): `{cycle, status: resolved, entries: [{q, from, answer,
   declared_by}], comments}` — the comments are the sweep's notes and what your
   reading of the paper noticed that nobody was asked. It outlives the packet
   the gate drops. Anything the lanes after the gate would refuse is not a
   comment: ask it as one more entry.
6. **Validate**: `prayog check resolve-decisions {id}` (`unreviewed-gap`,
   `bad-review-entry`, `review-unrecorded`, `resolve-before-promote`). Commit
   the packet and the paper. Stop (§ End of run).

## Inputs

| Input | Mandatory |
|---|---|
| the packet (the gate's `packet` artifact: `docs/readiness/{id}/decisions.md` in the PM lane, `docs/contracts/{id}/{contract}-decisions.md` for a contract) | the lane's own, edited here |
| the papers each entry's `from` names (the outline, a question log) and the files its `rests-on` cites | read as needed |

## Sequence

Follow these steps in order. They are not advice.

1. **Read** `prayog-skills/references/question-message.md` — every entry is
   put to the owner in its full body — and the packet. In the PM lane, refuse
   `resolve-before-promote` while the promoted PRD does not exist, enter what
   is still open on it (§ The PM lane: after promote) and review it (§ Review
   the promoted paper). Refuse `nothing-to-resolve` when the packet's `status`
   is not `awaiting-owner` and no review is owed.
2. **Check what moved.** Compare `checked-at` with the newest commit of each
   repo an entry's `rests-on` cites as `observed` (`git log -1 --format=%cI`).
   A repo that moved since: re-check those facts first and say in the entry's
   **When** line what changed — a fact that no longer holds is the owner's to
   know before they confirm.
3. **Say what is in it**, in one short paragraph in chat: how many owner
   decisions (`blocks: true`), how many defaults (`blocks: false`), and that
   the roots come first. More owner decisions than `decision_packet.cap` is
   the item's phase signal: the first entry is the scope question that says
   so.
4. **Ask** each open entry of the current cycle, in packet order
   (`prayog-skills/references/question-message.md` § Asking, § Targets), one per turn.
   The body (§ Body) uses the entry's heading and adds two lines:
   **Answered for you:** the entry's `provisional` answer, and who gave it
   (its source, `from`). Besides a letter or their own words, the owner may
   reply **send back** with a note.
5. **On each answer**, record it: pipe the entry's body with a
   meta block — the answer (or `send-back: <the owner's note>` and no
   answer), `answered-by: owner`, and the entry's `raiser`, `blocks`, `round`,
   `applies-to` — to `python3 prayog-skills/bin/prayog ask record
   <the packet>`: it fills the entry in place, keeps its `from` and
   `provisional`, sets the packet's `status`, and runs `prayog lint questions`; fix
   every finding. **Defaults together:** once the owner decisions are
   answered, the `blocks: false` entries may be put as one list (each with
   its provisional answer); "accept the defaults" records each as confirmed —
   never an `ask: always` entry (`batched-owner-decision`). If the owner
   pauses, leave the rest open (they are already recorded `--open` by the
   judge) and stop.
6. **A changed root** (an entry of a `decision_packet.roots` kind answered
   differently from its provisional answer): say in the recap that the item
   goes back to the outline and every answer that rested on it is asked
   again — then go on; the owner may still answer the rest.
7. **Validate**: `python3 prayog-skills/bin/prayog check resolve-decisions {id}`
   and fix every finding (`not-owner-answer`, `packet-status-drift`,
   `send-back-limit`). Commit the packet. Stop (§ End of run).

## Send back

A send-back is the owner saying "not yet — rework this": the agents rework
only what was sent back, and the judge brings the answers back in the next
cycle. It is recorded as the owner's (`answered-by: owner`) with
`send-back: <note>`. The owner may send the packet back
`decision_packet.send_backs` times; after that the way out is the loop's
escalation question — promote, cut to what is ready, or stop — never another
send-back (`send-back-limit`).

## End of run

Follow `prayog-skills/references/next-step.md` § End. Its one line names what was resolved: confirmed, changed, sent back.

## Stamp

The packet keeps the stamp the judge wrote on it (`prayog ask` writes a log's
stamp once); this skill's answers carry `answered-by: owner`. For reference:

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | resolve-decisions |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind, as triage recorded it (`workflow.yaml` `kinds`) |
| repo | `owner/name` of the repo the packet is in |
| role | the owner of the packet's decision kinds (`decision_kinds`) |
| lane | the lane of the gate whose packet it is |
| act | decide |
| actor | from `prayog stamp` (the session's identity, never typed): the owner's login |
| actor-type | from `prayog stamp`: human |
| on-behalf-of | from `prayog stamp`, an agent's stamp only — not this skill's: the owner answers in person |
| contributors | everyone else who wrote part of this paper, as logins; none of them signs it. Recording the review in the promoted paper adds this skill's actor to that paper's `contributors` |
| model | n/a — the owner is a person |

## NON-NEGOTIABLE

1. Its user is the owner. Record `answered-by: owner` only for the owner's
   own reply; a reply that says someone else answered is not this skill's to
   record (`question-message.md` § Who answers).
2. One entry per turn, the full body every time, the provisional answer
   shown. Never decide for the owner, never write an answer before they give it.
3. Write the packet through `prayog ask`. Never fold: never edit what the
   lane's papers decide (a candidate, the promoted PRD, the outline, a
   contract, a question log) — the judge routes the answers and
   the author folds them. The review record (manifest `review`) is the one
   field written in the promoted paper.
4. An `ask: always` entry is answered on its own; only defaults are accepted
   together.
5. Same skill for a person and an agent — an agent may read the packet aloud
   and clerk, but every answer is the owner's.

## How to run

**The owner.** Open this `SKILL.md` and the packet; answer each entry in chat
(or edit the packet's `answer` lines in the pull request, then run
`prayog check resolve-decisions {id}`).

**An agent clerking for the owner.** Follow § Sequence; the owner replies.
