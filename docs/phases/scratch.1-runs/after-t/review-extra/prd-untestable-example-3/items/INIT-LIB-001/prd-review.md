+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 R-05 example cannot be tested
- **Attribute:** PRD-J01
- **Quote:** A member with 2 upcoming bookings finds that booking feels fair.
- **Why:** A person could not run this example and say pass or fail. "Feels fair" is a feeling, not an observable result. The requirement is a cap of 2 upcoming bookings; the example never shows what happens at that cap, such as a third booking being refused.
- **Weight:** must fix
- **Status:** open
