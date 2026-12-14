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

## Q2 — Retry bound · round 2, 1 of 1

- question: How many retries before the failure notice?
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
- round: 2
- applies-to: 1
