+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Example books three hours
- **Attribute:** PRD-J01
- **Quote:** On Monday a member books Room 3 for Thursday 14:00 to 17:00 and sees it listed under their bookings.
- **Why:** 14:00 to 17:00 is 3 hours. B-02 says a booking is 1 or 2 whole hours, and R-01 says B-02 holds. A tester cannot say pass or fail: success would break B-02, and refusal would break the example.
- **Weight:** must fix
- **Status:** open

### F-02 Example goes beyond the brief length limit
- **Attribute:** PRD-J04
- **Quote:** On Monday a member books Room 3 for Thursday 14:00 to 17:00 and sees it listed under their bookings.
- **Why:** The brief limits a booking to 1 or 2 hours. This example has the member succeed at a 3-hour booking, which is beyond that limit.
- **Weight:** must fix
- **Status:** open

### F-03 Booking example contradicts the length rule
- **Attribute:** PRD-J14
- **Quote:** On Monday a member books Room 3 for Thursday 14:00 to 17:00 and sees it listed under their bookings.
- **Why:** R-01 says B-02 holds, and B-02 says a booking is 1 or 2 whole hours. The example holds a booking of 3 hours. Those two statements cannot both be true.
- **Weight:** must fix
- **Status:** open
