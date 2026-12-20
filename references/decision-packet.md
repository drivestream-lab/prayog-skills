# Decision packet (a lane's judge and author)

Agents may run a lane's rounds for its owner: whoever is acting answers the
owner's questions (`answered-by: acting`), or an answer policy the owner
recorded does (`policy`). Those answers stand **provisionally** — the work goes
on, and the owner decides them all in one place before the gate (contract
`decision_packet`). A lane adopts the packet when its gate names one
(`gates.<gate>.packet`); its judge writes it, the owner resolves it
(`/resolve-decisions`), its author folds what the owner changed, and the gate
refuses until it is resolved (`owner-decisions-unresolved`).

This file is every lane's; a lane's judge adds only when it writes the packet
and how its author folds a changed answer.

## The judge

1. **When.** At handover — the rows say `pass` — and something of the lane was
   answered for the owner. Nothing answered for the owner → no packet.
2. **What goes in.** Every question of the lane's question logs (and the
   outline's `questions`) answered `acting` or `policy` whose kind the owner
   decides (`ask: always`, and the `on-fail` defaults), and every answer the
   owner **brings from an outside party** — whoever answered it: a question
   with `brought-by: <party>, by <when>` in its meta (`brought_by` in the
   outline), or an assumption closed `open`. One entry each. The brought ones
   wait there from the round they are given, whatever the outcome; the owner
   records the party's answer at `/resolve-decisions`. Escalations are never in
   it: the owner answers them in person already. A missing entry is refused
   (`owner-decisions-unpacked`).
3. **Each entry** is the original question re-asked of the owner, recorded with
   `prayog ask record <the packet> --open`; its meta block adds `from:` (the
   log and the question, `solution-questions Q3`) and `provisional:` (the answer
   given for the owner), `round:` the packet's cycle, and `kind:` the decision
   kind it settles. An `ask: always` kind holds the packet (`blocks: true`);
   only `on-fail` defaults may be `blocks: false`, which the owner may accept
   together (`batched-owner-decision`).
4. **Order.** Roots first (`decision_packet.roots`, `roots-not-first`), then by
   how much of the paper the decision moves times how little is known (the
   provisional answer rests on `none`, then `assumed`, then `observed`
   evidence). More owner decisions
   than `decision_packet.cap` opens the packet with a `scope-change` question
   that recommends a smaller phase (`packet-over-cap`).
5. **The owner resolves it** (`prayog check resolve-decisions {id}` validates
   it); `prayog ask` keeps its header (`status`, `cycle`, `checked-at`).
6. **On the next run** read the packet first. An owner's answer equal to the
   provisional one confirms it. Another option, their own words or a send-back
   is **changed**: until the author has folded it, the outcome is `findings`
   (`wrong-next-step`). New answers given for the owner after a fold go into the
   next cycle (`round` + 1). Past `decision_packet.send_backs` the owner's way
   out is the escalation question, never another send-back (`send-back-limit`).

## The author

An owner's changed answer is folded into the paper on the next run: change what
it decides, then add the packet's id to the manifest's `folded` list
(`"folded": ["Q2"]`). Fold only what the owner changed; a confirmed answer needs
nothing.
