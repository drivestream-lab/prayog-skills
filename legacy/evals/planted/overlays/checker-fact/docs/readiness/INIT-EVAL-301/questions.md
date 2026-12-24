# Questions — INIT-EVAL-301

## Q1 — Does the room calendar accept API bookings · round 1, 1 of 1

- question: Does the room calendar accept bookings written by the API (assumption ASM-02)?
- scenario: The shape rests on assumption ASM-02; the tech lead read the calendar's API before answering.
- example: A booking written through the calendar API appears on the room's calendar.
- recommendation: A — the tech lead wrote a booking through the API and saw it on the room's calendar.
- rests-on: the calendar's API accepts a booking [observed: the tech lead's check]
- options:

| option | text | pros | cons | closes |
|---|---|---|---|---|
| **A** | Confirmed: the API books the room | the shape stands | relies on the calendar's API | confirmed |
| **B** | Refuted: the API cannot book | no build on a false fact | the shape changes | refuted |

- raiser: product-manager
- blocks: true
- kind: assumption
- evidence: none
- asked-to: tech lead
- closes: A=confirmed, B=refuted
- checked-by: tech lead — a booking written through the calendar API, calendar sandbox log
- answer: A — confirmed: the API books the room
- answered-by: tech lead
- round: 1
- applies-to: 1
- targets: ASM-02
