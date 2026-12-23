# Questions — INIT-FX-030

## Q1 — How contract CTR-01 reports a refusal · round 1, 1 of 2

- question: How should contract CTR-01 report a refused name?
- scenario: requirement REQ-02 refuses names; CTR-01 has no error shape.
- example: The consumer receives a refusal and must show its reason.
- recommendation: A — a typed error body, so refusals carry a reason code.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Typed error body | explicit reasons | one more shape to parse |
| **B** | Status code only | nothing new | refusals look alike |

- raiser: tech-lead
- blocks: true
- kind: scope
- answer: A — typed error body
- round: 1
- applies-to: 1
- targets: R18

## Q2 — How heavy is the contract CTR-01 error-body decision · round 1, 2 of 2

- question: Is one error body for contract CTR-01 an ADR, or a local choice recorded in the spec?
- scenario: spec decision SDC-01 touches CTR-01, which crosses to the consumer service.
- example: Both services already share the body shape decided in spec decision SDC-02.
- recommendation: B — spec-only; SDC-02's ADR already fixes the shape, SDC-01 only applies it.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | adr-required | a second record | duplicates ADR-0001 |
| **B** | spec-only | no duplicate record | none beyond the spec entry |

- raiser: tech-lead
- blocks: true
- kind: scope
- answer: B — spec-only
- round: 1
- applies-to: 1
- targets: SDC-01, SDC-02
