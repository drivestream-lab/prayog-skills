# Questions — INIT-FX-030

## Q1 of 2 — How CTR-01 reports a refusal

- question: How should CTR-01 report a refused name?
- scenario: REQ-02 refuses names; CTR-01 has no error shape.
- example: The consumer receives a refusal and must show its reason.
- recommendation: A — a typed error body, so refusals carry a reason code.
- options:
  - A: Typed error body. Pros: explicit reasons. Cons: one more shape to parse.
  - B: Status code only. Pros: nothing new. Cons: refusals look alike.
- raiser: tech-lead
- blocks: true
- answer: A — typed error body
- round: 1
- applies-to: 1

## Q2 of 2 — How heavy is the CTR-01 error-body decision

- question: Is one error body for CTR-01 an ADR, or a local choice recorded in the spec?
- scenario: SD-01 touches CTR-01, which crosses to the consumer service.
- example: Both services already share the body shape decided in SD-02.
- recommendation: B — tdd-only; SD-02's ADR already fixes the shape, SD-01 only applies it.
- options:
  - A: adr-required. Pros: a second record. Cons: duplicates ADR-0001.
  - B: tdd-only. Pros: no duplicate record. Cons: none beyond the spec entry.
- raiser: tech-lead
- blocks: true
- answer: B — tdd-only
- round: 1
- applies-to: 1
