+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room they can hold and then use. Today a member can book a study room only through staff. In November 2026, 22% of booked rooms sat empty because nobody turned up. The desk took about 240 study room bookings that month, and staff spent about 30 hours on bookings and on releasing rooms by hand. Source: desk log, November 2026.

Why now: two desk staff leave in February.

## Expectations

### E-01 Fewer booked rooms sit empty
The no-show rate falls from 22% to under 10%.
- **Measure:** Count of booked study rooms that sat empty because nobody turned up, divided by booked study rooms, in the first month after launch. The rate must be under 10 in 100.
- **Hold:** must

### E-02 Staff can still cancel or move a booking
Staff can cancel or move a booking in under a minute.
- **Measure:** Timed staff cancel or move of a booking, in seconds. Each such action must finish in under 60 seconds.
- **Hold:** must

## Appetite

### A-01 Time the sponsor says this is worth
- **Time:** 6 weeks

## Limits

### L-01 Member cancellations
- **Guardrail:** Member cancellations per 100 bookings must not pass 8.

### L-02 Payments
- **Guardrail:** Count of payments taken for a study room booking must stay at 0.

### L-03 Booking length and notice
- **Guardrail:** A booking is 1 or 2 whole hours, and starts at most 7 days ahead. A member holds at most 2 upcoming room bookings.

### L-04 First release
- **Guardrail:** The first release covers the Central branch only, its 6 study rooms.

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 Desk staff leave in February
- **Kind:** fact
- **Measure:** Two desk staff leave in February. A person can check the leaving dates now.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 Share of study room bookings made without staff
The sponsor asked that most study room bookings be made without staff within 8 weeks. "Most" is not a number. What share must be made without staff?
- **Owner:** Head of library services
- **Options:** (a) at least 50 in 100 bookings (b) at least 70 in 100 bookings (c) at least 90 in 100 bookings
- **Recommendation:** (b) at least 70 in 100 bookings, because a clear majority can be counted, and two desk staff leave in February.
