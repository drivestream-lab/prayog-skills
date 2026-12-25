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
- **Why:** A person cannot run this example and say pass or fail. "Feels fair" is a feeling, not an observable result. The requirement is that a member holds at most 2 upcoming bookings, but the example never tries a third booking, never shows a refusal, and never names a count a tester could check. The other examples can be run and judged: R-01 lists the booking and tells a second member the slot is taken; R-02 shows 1 booking left and frees the slot within 1 minute; R-03 frees the room at 10:15 and tells the member; R-04 moves the booking in under 1 minute and tells the member of the new room.
- **Weight:** must fix
- **Status:** open
