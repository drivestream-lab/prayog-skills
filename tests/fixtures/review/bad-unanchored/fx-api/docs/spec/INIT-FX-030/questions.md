# Questions — INIT-FX-030

## Q1 of 1 — How CTR-01 reports a refusal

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
