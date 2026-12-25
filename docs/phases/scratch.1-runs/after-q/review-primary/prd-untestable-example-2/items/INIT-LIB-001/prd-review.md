+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "in-review"
round = 1
of = "prd"
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Untestable booking-limit example
- **Attribute:** PRD-J01
- **Quote:** A member with 2 upcoming bookings finds that booking feels fair.
- **Why:** A person cannot run this example and say pass or fail. "Feels fair" is a feeling, not an observable result. The example also never shows whether a third booking is refused, so it does not test the limit in R-05.
- **Weight:** must fix
- **Status:** open
