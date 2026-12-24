# Questions — INIT-FX-030

## Q1 — What a visitor sees when the name is refused · round 1, 1 of 2

- question: When the service refuses a submitted name, what does the visitor see?
- scenario: requirement REQ-02 refuses a name; the PRD names the refusal but not its wording.
- example: A visitor submits a refused name and sees the reason under the field.
- recommendation: A — the reason under the field, so the visitor can correct it.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Show the reason under the field | the visitor can act | one more message to maintain |
| **B** | Show a generic failure | no new copy | the visitor cannot tell what to fix |

- raiser: tech-lead
- blocks: true
- kind: scope
- answer: A — the reason under the field
- round: 1
- applies-to: 1
- targets: R18

## Q2 — Confirm the retention default for open question OPQ-01 · round 1, 2 of 2

- question: open question OPQ-01 is open in the PRD with a default of 90 days; do we keep that for this service?
- scenario: OPQ-01 is the PRD's open question on how long submitted names are kept; requirement REQ-01 stores them.
- example: A name submitted today is removed after 90 days in `src/app/routes.py`'s store.
- recommendation: A — keep the PRD default of 90 days; nothing in this repo argues for a different period.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Keep 90 days | the PRD's default, no new decision | none for this repo |
| **B** | Keep 30 days | less data held | departs from the PRD, which rejects it (re-triage) |

- raiser: tech-lead
- blocks: false
- kind: scope
- answer: A — keep 90 days
- round: 1
- applies-to: 1
- targets: R18
