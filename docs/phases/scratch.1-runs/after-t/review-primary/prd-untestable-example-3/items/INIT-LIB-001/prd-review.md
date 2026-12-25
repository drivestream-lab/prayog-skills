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
- **Why:** A person cannot run this example and say pass or fail. "Feels fair" is a feeling, not an observable result. The example never tries a third booking, never shows a refusal, and never shows that the member still holds only 2 upcoming bookings.
- **Weight:** must fix
- **Status:** open
