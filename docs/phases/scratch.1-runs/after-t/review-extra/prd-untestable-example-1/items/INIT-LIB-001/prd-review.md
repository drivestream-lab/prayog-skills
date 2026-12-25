+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "reviewer"
+++

## Findings

### F-01 R-05 example cannot be tested
- **Attribute:** PRD-J01
- **Quote:** A member with 2 upcoming bookings finds that booking feels fair.
- **Why:** A person cannot run this example and say pass or fail. "Feels fair" is a feeling, not a result anyone can observe. The requirement is a cap of 2 upcoming bookings, but the example never shows a third booking refused or the count staying at 2.
- **Weight:** must fix
- **Status:** open
