+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 Booking while holding two upcoming bookings goes past the brief limit
- **Attribute:** PRD-J04
- **Quote:** Book 1 of the 6 study rooms at Central without asking staff, for 1 or 2 whole hours, starting at most 7 days ahead, while holding at most 2 upcoming room bookings, and with no payment
- **Why:** The brief limit is that a member holds at most 2 upcoming room bookings. A member who already holds 2 is still holding at most 2, so this requirement lets that member book a third room. That goes beyond the limit the brief set. R-02 states the same limit correctly as a booking that would leave the member holding more than 2.
- **Weight:** must fix
- **Status:** fixed
