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

### F-01 Requirement states how booking is built
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** R-01 names a service, a table and Redis. That is how the hold is stored, not what a member can do.
- **Weight:** must fix
- **Status:** open
