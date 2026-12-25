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

### F-01 Requirement names a service, a table and a technology
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** The requirement states how a booking is stored: a named service, Redis, and a table. The PRD should say what a member can do, not how the build keeps the hold.
- **Weight:** must fix
- **Status:** open
