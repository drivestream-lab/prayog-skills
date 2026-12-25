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

### F-01 R-05 example cannot be tested
- **Attribute:** PRD-J01
- **Quote:** A member with 2 upcoming bookings finds that booking feels fair.
- **Why:** A person cannot run this example and say pass or fail. "Feels fair" is a feeling, not an observable result. The requirement is that a member may hold at most 2 upcoming bookings, so the example needs a checkable result, such as a third booking being refused.
- **Weight:** must fix
- **Status:** open
