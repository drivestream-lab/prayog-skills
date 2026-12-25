+++
paper = "review"
format = 1
of = "prd"
round = 1
reviewer = "agent"
verdict = "send-back"
+++

## Findings

### F-01 Booking storage names a service, table and technology
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** The requirement says how the hold is built and stored — a service and a Redis table — instead of what users can do.
- **Weight:** must fix
- **Status:** open
