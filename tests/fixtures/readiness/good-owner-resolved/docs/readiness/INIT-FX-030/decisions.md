# Decisions — INIT-FX-030

- status: resolved
- cycle: 1
- checked-at: 2026-12-14T15:30:00Z

## Q1 — Waiting bound · round 1, 1 of 2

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
- answer: B — 10 seconds then failure
- answered-by: owner
- round: 1
- applies-to: 1
- targets: R18
- from: question-log Q1
- provisional: B — 10 seconds then failure

## Q2 — Which candidate do you promote · round 1, 2 of 2

- question: Which candidate do you promote?
- scenario: Both candidates are handover yes; the PM names the one that ships.
- example: Promote candidate 1; it keeps nothing on load.
- recommendation: A — candidate 1 has fewer exposures and no new store.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Promote candidate 1 | fewer exposures | slower to use |
| **B** | Promote candidate 2 | quicker | a new store |
| **C** | Neither; revise | more time | delay |

- raiser: product-manager
- blocks: true
- kind: promote
- answer: A — candidate 1, the shared screen stays clean
- answered-by: owner
- round: 1
- applies-to: 1, 2
- targets: E1
- from: question-log Q2
- provisional: A — candidate 1, because the shared screen must stay clean
