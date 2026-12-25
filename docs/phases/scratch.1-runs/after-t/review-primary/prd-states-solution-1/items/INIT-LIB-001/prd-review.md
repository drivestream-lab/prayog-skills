+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "in-review"
of = "prd"
round = 1
reviewer = "Reviewer"
verdict = "send-back"
+++

## Findings

### F-01 Redis table in a requirement
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** R-01 states how booking is built: a service, Redis, and a table. The PRD should say what a member can do, not the technology that stores the hold.
- **Weight:** must fix
- **Status:** open
