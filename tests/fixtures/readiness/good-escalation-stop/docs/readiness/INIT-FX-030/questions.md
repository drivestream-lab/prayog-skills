# Questions — INIT-FX-030

## Q1 — Waiting bound · round 1, 1 of 1

- question: When does waiting become failure?
- scenario: The visitor submits and no reply arrives.
- example: After 10 seconds the page shows the failure notice.
- recommendation: B — a bound the visitor can see beats an undefined end.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | No bound | simple | spec invents the end |
| **B** | 10 seconds then failure | one shared bound | a slow success shows as failure |

- raiser: product-manager
- blocks: true
- kind: scope
- answer: B — 10 seconds then failure
- round: 1
- applies-to: 1
- targets: R18

## Q2 — Round 5 still needs a rival: how do we get out of the loop · round 5, 1 of 1

- question: Readiness round 5 still asks for another candidate on INIT-FX-030 requirement REQ-02; accept, extend once, reshape the outline, or stop?
- scenario: Candidate 1 is handover yes but each round has asked for a rival; REQ-02 is the line the rivals keep failing on.
- example: Stopping records the reason and the PM splits REQ-02 into its own initiative.
- recommendation: D — stop and split: four rounds have not produced a rival that removes REQ-02's cost.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Accept candidate 1 with its rows recorded as risks | moves on | no red team |
| **B** | Extend by one round | one more rival | four rounds produced none |
| **C** | Reshape the outline | a different starting point | restarts the walk |
| **D** | Stop and split | honest scope | the item stalls for now |

- raiser: product-manager
- blocks: true
- kind: prd-escalation
- answer: D — stop; split REQ-02 out
- answered-by: owner
- round: 5
- applies-to: 1
- targets: R8
