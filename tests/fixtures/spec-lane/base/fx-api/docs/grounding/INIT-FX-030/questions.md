# Questions — INIT-FX-030

## Q1 of 1 — What a visitor sees when the name is refused

- question: When the service refuses a submitted name, what does the visitor see?
- scenario: REQ-02 refuses a name; the PRD names the refusal but not its wording.
- example: A visitor submits a refused name and sees the reason under the field.
- recommendation: A — the reason under the field, so the visitor can correct it.
- options:
  - A: Show the reason under the field. Pros: the visitor can act. Cons: one more message to maintain.
  - B: Show a generic failure. Pros: no new copy. Cons: the visitor cannot tell what to fix.
- raiser: principal-engineer
- blocks: true
- answer: A — the reason under the field
- round: 1
- applies-to: 1
