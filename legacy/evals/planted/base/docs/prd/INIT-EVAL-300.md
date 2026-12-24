---
contract-version: 3
skill: write-prd
role: product-manager
lane: pm
---

# INIT-EVAL-300 — Room requests by email

## job
A member gets a meeting room for a time slot by emailing the front desk; desk staff enter the booking in the room calendar and reply.

## requirements
1. A member emails the desk with the room, the day and the time.
2. Desk staff enter the booking in the room calendar and reply with a confirmation or a refusal that says why.
3. A slot holds at most one booking.

## constraints
- Only desk staff change a booking.
- A booking lasts at most 4 hours.

## non-goals
- Members booking without the desk.
- Recurring bookings.
