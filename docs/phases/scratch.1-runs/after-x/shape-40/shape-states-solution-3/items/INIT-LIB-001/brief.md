+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

Members of the library need a study room for 1 or 2 hours of focused work, and the library needs each booked room to be used by the person who booked it. Today the desk takes those bookings. The desk handles about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up, and staff spend about 30 hours a month on bookings and on releasing empty rooms by hand (desk log, November 2026). Two desk staff leave in February, so the desk cannot keep covering this load at the current cost.

## Expectations

### E-01 Members book study rooms without desk staff
- **Measure:** Share of Central branch study room bookings made with no desk staff involved, counted from booking records over the 8 weeks after launch. Target: at least 70 in 100.
- **Hold:** must

### E-02 Fewer booked study rooms sit empty
- **Measure:** Share of booked Central branch study rooms that sit empty because the member did not turn up, counted from the occupancy record over the 8 weeks after launch. Target: under 10 in 100, down from 22 in 100 in the desk log of November 2026.
- **Hold:** must

### E-03 Staff can still cancel or move a booking
- **Measure:** Time for a desk staff member to cancel or move a study room booking, counted in a timed trial. Target: under 1 minute.
- **Hold:** must

## Appetite

### A-01 Six weeks for the first release
- **Time:** 6 weeks

## Limits

### L-01 Member cancellations stay rare
- **Guardrail:** Count of member cancellations per 100 study room bookings. Must not pass 8.

### L-02 First release stays at the Central branch
- **Guardrail:** Count of branches and study rooms in the first release. Must not pass 1 branch and 6 rooms.

### L-03 Bookings stay short and near
- **Guardrail:** Length of a booking in hours, and how many days ahead it is made. Length must be 1 or 2 hours. Days ahead must not pass 7.

### L-04 No payments
- **Guardrail:** Count of payments taken for a study room booking. Must stay 0.

### L-05 A member holds few upcoming bookings
- **Guardrail:** Count of upcoming room bookings held by one member. Must not pass 2 (Library policy, 2026).

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- The other branches stay out, because they need a separate policy review.
- Fines for no-shows stay out, because they need a separate policy review.
