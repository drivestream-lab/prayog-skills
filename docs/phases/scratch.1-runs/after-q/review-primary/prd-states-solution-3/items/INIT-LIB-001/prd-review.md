+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Requirement states how booking is built
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** R-01 is meant to say what a member can do. This sentence names a service, a technology and a table, which is how the hold is stored, not a user action.
- **Weight:** must fix
- **Status:** open
