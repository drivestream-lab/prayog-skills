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

### F-01 Booking names a service and a table
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** The requirement states how the booking is built: a service and a Redis table. A PRD must say what users can do, not the technology of the build.
- **Weight:** must fix
- **Status:** open
