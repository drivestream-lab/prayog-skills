+++
paper = "review"
format = 1
id = "INIT-LIB-001"
round = 1
of = "prd"
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Redis table and booking service
- **Attribute:** PRD-J02
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** The requirement states how booking is built: a service, a table and Redis. The PRD should state what users can do.
- **Weight:** must fix
- **Status:** open

### F-02 Redis stated as fact
- **Attribute:** PRD-J05
- **Quote:** The booking service keeps each hold in a Redis table.
- **Why:** Nobody in the brief or the programme context confirmed a booking service, Redis or a table. An unconfirmed claim is stated as fact.
- **Weight:** must fix
- **Status:** open
