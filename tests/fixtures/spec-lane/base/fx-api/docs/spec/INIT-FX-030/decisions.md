# Decisions — INIT-FX-030

- status: resolved
- cycle: 1
- checked-at: 2026-12-14T15:30:00Z

## Q1 — How contract CTR-01 reports a refusal · round 1, 1 of 1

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
- kind: interface
- answer: A — typed error body
- answered-by: owner
- round: 1
- applies-to: 1
- targets: S2
- from: spec-questions Q1
- provisional: A — typed error body
