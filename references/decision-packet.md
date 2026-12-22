# Decision packet (a lane's judge and author)

Agents may run a lane's rounds for its owner: whoever is acting answers the
owner's questions (`answered-by: acting`), or an answer policy the owner
recorded does (`policy`). Those answers stand **provisionally** — the work goes
on, and the owner decides them all in one place before the gate (contract
`decision_packet`). A lane adopts the packet when its gate names one
(`gates.<gate>.packet`); its judge writes it, the owner resolves it at the
lane's resolve step (`/resolve-decisions`; the solution lane's
`/resolve-solution`), its author folds what the owner changed, and the gate
refuses until it is resolved (`owner-decisions-unresolved`).

This file is every lane's; a lane's judge adds only when it writes the packet
and how its author folds a changed answer. When the owner resolves is the
lane's (§ When the owner resolves).

## The judge

1. **When.** At handover — the rows say `pass` — and something of the lane was
   answered for the owner. Nothing answered for the owner → no packet.
2. **What goes in: choices.** The packet holds the owner's choices — the
   roots, policy, changes to the objective: every question of the lane's
   question logs (and the outline's `questions`) answered `acting` or `policy`
   whose kind the owner decides (`ask: always`, and the `on-fail` defaults).
   **A fact is not a choice.** An assumption closed `confirmed` or `refuted`
   by the role that checks it (`answered-by: <the asked-to role>`, with
   `checked-by:` and its source) is that role's answer, never an entry
   (`fact-in-packet`). A fact the owner **brings from an outside party** — a
   question with `brought-by: <party>, by <when>` in its meta (`brought_by`
   in the outline), or an assumption closed `open` — waits there as a fact,
   its entry keeping `brought-by`, until the owner records the party's answer
   at the resolve step; it waits from the round it is given, whatever the
   outcome, and does not count against the cap. One entry each. Escalations
   are never in it: the owner answers them in person already. A missing
   entry is refused (`owner-decisions-unpacked`).
3. **Each entry** is the original question re-asked of the owner, recorded with
   `prayog ask record <the packet> --open`; its meta block adds `from:` (the
   log and the question, `solution-questions Q3`), its question's `targets:`, and
   `provisional:` (the answer
   given for the owner), `round:` the packet's cycle, and `kind:` the decision
   kind it settles. An `ask: always` kind holds the packet (`blocks: true`);
   only `on-fail` defaults may be `blocks: false`, which the owner may accept
   together (`batched-owner-decision`).
4. **Order.** Roots first (`decision_packet.roots`, `roots-not-first`), then by
   how much of the paper the decision moves times how little is known (the
   provisional answer rests on `none`, then `assumed`, then `observed`
   evidence). More owner choices (brought facts aside)
   than `decision_packet.cap` opens the packet with a `scope-change` question
   that recommends a smaller phase (`packet-over-cap`).
5. **The owner resolves it** (`prayog check <the resolve step> {id}` validates
   it, § When the owner resolves); `prayog ask` keeps its header (`status`,
   `cycle`, `checked-at`).
6. **On the next run** read the packet first. An owner's answer equal to the
   provisional one confirms it. Another option, their own words or a send-back
   is **changed**: until the author has folded it, the outcome is `findings`
   (`wrong-next-step`) — on a promoted paper only for a root; any other changed
   answer is the fold's (§ When the owner resolves). New answers given for the owner after a fold go into the
   next cycle (`round` + 1). Past `decision_packet.send_backs` the owner's way
   out is the escalation question, never another send-back (`send-back-limit`).

## When the owner resolves

- **A lane whose gate reviews the promoted paper** (`gates.<gate>.review`: the
  PM lane's prd gate, the solution gate) resolves **after promote**, at the
  lane's resolve step (the step whose paper is the packet). The judge collects entries
  through every candidate loop and the packet never holds a loop; the owner
  resolves the packet and reviews the promoted paper in one sitting, before the
  promoted paper is judged. An owner's answer before promote is refused
  (`resolve-before-promote`); judging the promoted paper before the owner has
  resolved is refused (`judged-before-resolved`). The resolve step records
  the answers and folds none. The judgement of the promoted paper reads them:
  a changed answer that is not a root is **minor** — the author's fold folds it
  (`owner-unfolded`, `review-unfolded`); a changed root is major (§ The judge,
  6). The judge of the promoted paper never opens a new cycle: a new owner
  decision there is asked of the owner in that session and answered in the
  question log (`promoted-packet-cycle`; the fold folds it, `answer-unfolded`).
- **Every other lane** (a contract) resolves when its judge
  hands the packet to the owner (`awaiting-owner`), before its gate; the
  judge's next run routes the answers (§ The judge, 6).

## The author

An owner's changed answer is folded into the paper on the next run: change what
it decides, then add the packet's id to the manifest's `folded` list
(`"folded": ["Q2"]`). Fold only what the owner changed; a confirmed answer needs
nothing. The PM lane's author records the fold as a decision instead
(`source_stage: owner`, `q` the packet's id), at its fold of the promoted PRD.
