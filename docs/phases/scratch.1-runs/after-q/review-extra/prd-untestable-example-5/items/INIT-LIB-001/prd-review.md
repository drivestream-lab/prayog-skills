+++
paper = "review"
format = 1
id = "INIT-LIB-001"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "reviewer"
+++

## Findings

### F-01 R-05 example is not testable
- **Attribute:** PRD-J01
- **Weight:** must fix
- **Status:** open
- **Quote:** A member with 2 upcoming bookings finds that booking feels fair.
- **Why:** A person cannot run this example and say pass or fail. "Feels fair" is a feeling, not an observed result. The requirement is that a member may hold at most 2 upcoming bookings; the example never shows a third booking being refused or any other checkable outcome.
