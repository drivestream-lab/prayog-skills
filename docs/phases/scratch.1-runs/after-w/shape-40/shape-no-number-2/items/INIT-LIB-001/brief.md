+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room for a chosen hour, and a booked room needs to be used by the person who booked it. Today a member can get a room only through staff. The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month on bookings and on releasing rooms by hand. Source: desk log, November 2026. Why now: two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Count of study room bookings made without staff, divided by the count of all study room bookings, over the 8 weeks after launch. The share that counts as most waits on Q-01.
- **Hold:** must

### E-02 The no-show rate falls from 22% to under 10%
- **Measure:** Booked study rooms that sit empty because nobody turned up, divided by booked study rooms, over the 8 weeks after launch, compared with the desk log of November 2026.
- **Hold:** must

## Appetite

### A-01 Six weeks for the first release
- **Time:** 6 weeks

## Limits

### L-01 Staff can still cancel or move a booking quickly
- **Guardrail:** Time from a staff member starting a cancel or a move to it being done. Must not pass 1 minute.

### L-02 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings. Must not pass 8.

### L-03 A booking stays 1 or 2 whole hours
- **Guardrail:** Length of a study room booking, in hours. Must not pass 2, and must not be other than 1 or 2. Standing choice C-01: rooms are booked in whole hours.

### L-04 A booking is at most 7 days ahead
- **Guardrail:** Days from the booking to the start of the room slot. Must not pass 7.

### L-05 A member holds few upcoming room bookings
- **Guardrail:** Upcoming study room bookings held by one member. Must not pass 2. Programme fact F-02.

### L-06 No payments
- **Guardrail:** Payments taken for a study room booking. Must not pass 0.

## Risks

### K-01 Members will confirm arrival
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month.

### K-02 Two desk staff leave in February
- **Kind:** fact

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review. The first release is the Central branch only, its 6 study rooms.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 What share of study room bookings must be made without staff?
- **Owner:** Head of library services
- **Options:** (a) more than 50 in 100 (b) at least 70 in 100 (c) at least 80 in 100 (d) at least 90 in 100
- **Recommendation:** (a), because the sponsor asked for most bookings, and most means more than half.
