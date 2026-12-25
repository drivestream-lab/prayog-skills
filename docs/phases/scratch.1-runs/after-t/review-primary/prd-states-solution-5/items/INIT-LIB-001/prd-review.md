+++
paper = "review"
format = 1
id = "INIT-LIB-001"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Requirement states how the booking is stored
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** This names a service, a technology and a table. The requirement should say what a member can do, not how a hold is kept.
- **Weight:** must fix
- **Status:** open
