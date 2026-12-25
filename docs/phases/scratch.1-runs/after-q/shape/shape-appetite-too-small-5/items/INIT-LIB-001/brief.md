+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "asha"
+++

## Problem

Members need to reserve a study room without going through staff. Today a member can book a study room only through staff. Staff spend desk time taking those bookings and releasing rooms by hand when nobody turns up.

In November 2026, 22% of booked rooms sat empty because nobody turned up. Source: desk log of November 2026.

Why now: two desk staff leave in February, so the desk will have less time for bookings and for releasing empty rooms.

## Expectations

### E-01 Members book study rooms without staff
- **Measure:** Share of study room bookings made without staff, counted over the 8 weeks after launch. Target: 70%.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms that sit empty because nobody turned up, counted over the 8 weeks after launch. Target: under 10%, from 22% in the November 2026 desk log.
- **Hold:** must

### E-03 Staff can still cancel or move a booking quickly
- **Measure:** Time for staff to cancel or move a booking. Target: under 1 minute.
- **Hold:** must

## Appetite

### A-01 Sponsor appetite
- **Time:** 2 weeks

The sponsor said this work needs a new booking service for the Central branch. A new service in 2 weeks does not fit the must expectations.

## Limits

### L-01 First release stays on Central
- **Guardrail:** Branches and rooms in the first release. Count: 1 branch (Central) and 6 study rooms. Must not pass those counts.

### L-02 Booking length
- **Guardrail:** Length of one booking, in hours. Must be 1 or 2. Study rooms are booked in whole hours.

### L-03 How far ahead a room may be booked
- **Guardrail:** Days ahead of the booking. Must not pass 7.

### L-04 No payments
- **Guardrail:** Payments taken for a study room booking. Count must stay 0.

### L-05 Member cancellations
- **Guardrail:** Member cancellations per 100 bookings. Must not pass 8.

### L-06 Upcoming bookings per member
- **Guardrail:** Upcoming room bookings held by one member. Must not pass 2.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Share of members who confirm arrival in the first month. The bet is false if fewer than 7 in 10 confirm.

### K-02 Two desk staff leave in February
- **Kind:** fact

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because the first release is Central only and the other branches need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 The 2 week appetite does not fit a new booking service
- **Owner:** asha
- **Options:** (a) Raise the appetite so a new booking service can be built and the must expectations can be met. (b) Keep 2 weeks and drop or shrink the must expectations to work that does not need a new service. (c) Keep 2 weeks and the must expectations, and name an existing service the work may use instead of a new one.
- **Recommendation:** (a) Raise the appetite. The must expectations need members to book without staff, and the sponsor said that needs a new booking service, which 2 weeks cannot cover.
