# Decision packet (a lane's judge and author)

Agents may run a lane's rounds for its owner: whoever is acting answers the
owner's questions (`answered-by: acting`), or an answer policy the owner
recorded does (`policy`). Those answers stand **provisionally** — the work goes
on, and the owner decides them all in one place before the gate (contract
`decision_packet`). A lane adopts the packet when its gate names one
(`gates.<gate>.packet`); its judge writes it, the owner resolves it
(`/resolve-decisions`), its author folds what the owner changed, and the gate
refuses until it is resolved (`owner-decisions-unresolved`).

The PM lane's judge (`/run-readiness`) has its own section for its packet;
this file is every other lane's.

## The judge

1. **When.** At handover — the rows say `pass` — and something of the lane was
   answered for the owner. Nothing answered for the owner → no packet.
2. **What goes in.** Every question of the lane's question logs answered
   `acting` or `policy` whose kind the owner decides (`ask: always`, and the
   `on-fail` defaults), one entry each. Escalations are never in it: the owner
   answers them in person already. A `pass` without one of them is refused
   (`owner-decisions-unpacked`).
3. **Each entry** is the original question re-asked of the owner, recorded with
   `prayog ask record <the packet> --open`; its meta block adds `from:` (the
   log and the question, `solution-questions Q3`) and `provisional:` (the answer
   given for the owner), `round:` the packet's cycle, and `kind:` the decision
   kind it settles. An `ask: always` kind holds the packet (`blocks: true`);
   only `on-fail` defaults may be `blocks: false`.
4. **Order.** Roots first (`decision_packet.roots`), then by how much of the
   paper the decision moves times how little is known. More owner decisions
   than `decision_packet.cap` opens the packet with a `scope-change` question
   that recommends a smaller phase (`packet-over-cap`).
5. **On the next run** read the packet first. An owner's answer equal to the
   provisional one confirms it. Another option, their own words or a send-back
   is **changed**: until the author has folded it (the paper's `folded`), the
   outcome is `findings` (`wrong-next-step`).

## The author

An owner's changed answer is folded into the paper on the next run: change what
it decides, then add the packet's id to the manifest's `folded` list
(`"folded": ["Q2"]`). Fold only what the owner changed; a confirmed answer needs
nothing.
