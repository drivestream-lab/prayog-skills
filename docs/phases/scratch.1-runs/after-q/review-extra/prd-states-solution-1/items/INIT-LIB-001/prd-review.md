+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Booking held in a Redis table
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** The requirement names a service, a table, and Redis. That is how the booking is built, not what a member can do.
- **Weight:** must fix
- **Status:** open
