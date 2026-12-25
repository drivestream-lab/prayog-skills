+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

Members need to reserve a study room and use it, without desk staff taking the booking or releasing the room by hand. When nobody turns up, the room sits empty and another member cannot use it.

The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month on bookings and on releasing rooms by hand. Source: desk log, November 2026.

Why now: two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings made without staff, counted over 8 weeks after launch. The share is at least 70%.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms that sit empty because nobody turned up, counted over 8 weeks after launch. The share falls from 22% to under 10%.
- **Hold:** must

## Appetite

### A-01 Six weeks of work
- **Time:** 6 weeks

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings must not pass 8.

### L-02 Staff can still change a booking quickly
- **Guardrail:** Time for staff to cancel or move a booking must not pass 1 minute.

### L-03 First release stays at Central
- **Guardrail:** Study rooms in the first release must not pass 6, and all of them are at the Central branch.

### L-04 Booking length and lead time stay bounded
- **Guardrail:** A booking is 1 or 2 whole hours. The start is at most 7 days ahead.

### L-05 No payments
- **Guardrail:** Payments taken for a study room booking stay at 0.

### L-06 A member holds few upcoming bookings
- **Guardrail:** Upcoming room bookings held by one member must not pass 2.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
