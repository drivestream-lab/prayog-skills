# Questions — INIT-FX-030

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
- blocks: true
- kind: scope
- answer: B — 10 seconds then failure
- round: 1
- applies-to: 1
- targets: R18

## Q2 — Do browsers offer past entries? · round 1, 2 of 2

- question: Do browsers offer the visitor's past entries in the field (assumption ASM-01), so this shape can rely on them?
- scenario: The shape rests on assumption ASM-01: the browser offers past entries when the visitor focuses the field. If it does not, the shape has nothing to offer.
- example: The visitor focuses the field and sees no past entries: the shape fails its job.
- recommendation: A — the platform engineer checks it in a browser before the shape goes further.
- rests-on: ASM-01 is not yet checked [assumed: ASM-01]
- options:

| option | text | pros | cons | closes |
|---|---|---|---|---|
| **A** | Confirmed: browsers offer past entries | the shape stands | none | confirmed |
| **B** | Refuted: browsers do not offer past entries | no build on a false bet | the shape is reopened | refuted |

- raiser: product-manager
- blocks: true
- kind: assumption
- evidence: none
- asked-to: Platform engineer
- checked-by: Platform engineer — opened the field in two browsers; no past entries offered
- closes: A=confirmed, B=refuted
- answer: B — Refuted: browsers do not offer past entries
- answered-by: owner
- round: 1
- applies-to: 1
- targets: ASM-01
