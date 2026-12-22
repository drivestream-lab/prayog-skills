# Decisions — INIT-FX-030

- status: sent-back
- cycle: 3
- checked-at: 2026-12-14T15:30:00Z

## Q1 — Waiting bound · round 3, 1 of 1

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
- blocks: false
- kind: scope
- answer: 
- answered-by: owner
- round: 3
- applies-to: 1
- targets: R18
- from: question-log Q1
- provisional: B — 10 seconds then failure
- send-back: try a shorter bound
