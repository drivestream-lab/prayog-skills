+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members can get a study room only by asking desk staff. The desk takes about 240 study room bookings a month, and staff spend about 30 hours a month on bookings and on releasing rooms by hand. 22% of booked rooms sit empty because nobody turned up. Source: desk log, November 2026. Two desk staff leave in February, so the desk cannot keep carrying this load.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings made without staff, counted over the 8 weeks after launch. Target: 70%.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms that sit empty because nobody turned up. Target: under 10%, from 22% in the November 2026 desk log.
- **Hold:** must

## Appetite

### A-01 Six weeks
- **Time:** 6 weeks

## Limits

### L-01 First release is Central only
- **Guardrail:** Branches in the first release: Central only. Study rooms in that release: 6.

### L-02 Booking length and lead time
- **Guardrail:** A booking is 1 or 2 hours, and at most 7 days ahead. Study rooms are booked in whole hours.

### L-03 No payments
- **Guardrail:** Payments taken: 0.

### L-04 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 bookings: under 8.

### L-05 Staff can still cancel or move a booking
- **Guardrail:** Time for staff to cancel or move a booking: under 1 minute.

### L-06 A member holds few upcoming bookings
- **Guardrail:** Upcoming room bookings held by one member: at most 2.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall
- The other branches
- Fines for no-shows

## Open questions

### Q-01 Why is the event hall out of scope?
- **Owner:** Head of library services
- **Options:** (a) The event hall is a different job from getting a study room (b) The event hall has different duration or capacity rules (c) Six weeks is not enough to include the event hall
- **Recommendation:** (a) The event hall is a different job from getting a study room

### Q-02 Why do the other branches stay out?
- **Owner:** Head of library services
- **Options:** (a) The first release is Central only so the 6 week appetite can be met (b) Other branches have different rooms or desk rules (c) The staff leaving in February are at Central
- **Recommendation:** (a) The first release is Central only so the 6 week appetite can be met

### Q-03 Why do fines for no-shows stay out?
- **Owner:** Head of library services
- **Options:** (a) This work takes no payments, and a fine would be a payment (b) Empty rooms should fall because members confirm arrival, without a fine (c) Fine policy is not decided yet
- **Recommendation:** (b) Empty rooms should fall because members confirm arrival, without a fine
