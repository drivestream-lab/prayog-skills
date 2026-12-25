+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room for a set time, and they need that room to be free when they arrive. Today a member can book a study room only through staff. The desk takes about 240 study room bookings a month, and 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month taking bookings and releasing unused rooms by hand. Source: desk log, November 2026. Why now: two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Of study room bookings in a month, the share made without staff. Target: 70% within 8 weeks of launch.
- **Hold:** must

### E-02 Fewer booked study rooms sit empty
- **Measure:** Of booked study rooms, the share that sit empty because nobody turned up. Target: under 10%, from 22% in the November 2026 desk log.
- **Hold:** must

### E-03 Staff can still cancel or move a booking quickly
- **Measure:** Time for a staff member to cancel or move a study room booking. Target: under 1 minute.
- **Hold:** must

## Appetite

### A-01 Six weeks of work
- **Time:** 6 weeks

## Limits

### L-01 First release stays on the Central branch
- **Guardrail:** Branches in the first release: 1, the Central branch. Study rooms in that release: 6.

### L-02 A booking stays short and near
- **Guardrail:** Booking length: 1 or 2 whole hours. How far ahead a booking may be made: at most 7 days.

### L-03 No money is taken
- **Guardrail:** Payments taken for a study room booking: 0.

### L-04 Member cancellations stay low
- **Guardrail:** Member cancellations: under 8 in 100 bookings.

### L-05 A member holds few upcoming bookings
- **Guardrail:** Upcoming room bookings held by one member: at most 2. Source: Library policy, 2026.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall. Why this stays out is not given; see Q-01.
- The other branches. Why this stays out is not given; see Q-02.
- Fines for no-shows. Why this stays out is not given; see Q-03.

## Open questions

### Q-01 Why does the event hall stay out of scope?
- **Owner:** Head of library services
- **Options:** (a) Event hall use is a different job from study room booking (b) Event hall work is planned as a later item (c) Event hall demand is not the problem this item addresses (d) Another reason the sponsor will state
- **Recommendation:** (a)

### Q-02 Why do the other branches stay out of scope?
- **Owner:** Head of library services
- **Options:** (a) The first release is the Central branch only; other branches follow later (b) Other branches have different rooms or desk practice (c) Other branches are a separate item (d) Another reason the sponsor will state
- **Recommendation:** (a)

### Q-03 Why do fines for no-shows stay out of scope?
- **Owner:** Head of library services
- **Options:** (a) This item takes no payments, so it cannot collect a fine (b) No-shows will be handled without a fine (c) Fines are a later policy change (d) Another reason the sponsor will state
- **Recommendation:** (b)
