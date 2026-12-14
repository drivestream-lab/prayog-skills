# Questions — demo-item-a1b2

## Q1 — Waiting bound · round 1, 1 of 1

- question: When does waiting become failure?
- scenario: The visitor submits and no reply arrives.
- example: After 10 seconds the page shows the failure notice.
- recommendation: B — a bound the visitor can see beats an undefined end.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:
  - A: No bound
    - pros: simple
    - cons: spec invents the end
  - B: 10 seconds then failure
    - pros: one shared bound
    - cons: a slow success shows as failure
- raiser: product-manager
- blocks: true
- kind: scope
- answer: B — 10 seconds then failure
- round: 1
- applies-to: 1

## Q2 — Which candidate do you promote · round 2, 1 of 1

- question: Which candidate do you promote?
- scenario: Both candidates are handover yes; the PM names the one that ships.
- example: Promote candidate 1; it keeps nothing on load.
- recommendation: A — candidate 1 has fewer exposures and no new store.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:
  - A: Promote candidate 1
    - pros: fewer exposures
    - cons: slower to use
  - B: Promote candidate 2
    - pros: quicker
    - cons: a new store
  - C: Neither; revise
    - pros: more time
    - cons: delay
- raiser: product-manager
- blocks: true
- kind: promote
- answer: A — candidate 1, because the shared screen must stay clean
- round: 2
- applies-to: 1, 2
