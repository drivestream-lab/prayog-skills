+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "in-review"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Requirement names a service and a technology
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** The requirement states how booking is built: it names a service, Redis, and a table. The PRD should say what a member can do, not how holds are stored.
- **Weight:** must fix
- **Status:** open
