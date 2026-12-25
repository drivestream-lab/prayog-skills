+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Booking-limit example cannot be tested
- **Attribute:** PRD-J01
- **Quote:** A member with 2 upcoming bookings finds that booking feels fair.
- **Why:** A person could not run this example and say pass or fail. "Feels fair" is not an observable result. The requirement is a cap of 2 upcoming bookings, but the example never shows a third booking being refused or any other checkable outcome.
- **Weight:** must fix
- **Status:** open
