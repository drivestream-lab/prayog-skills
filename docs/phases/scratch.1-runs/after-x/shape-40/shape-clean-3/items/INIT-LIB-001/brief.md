+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

A library member needs a study room held for a planned session. Today the member can get that room only by asking desk staff.

The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month taking bookings and releasing unused rooms by hand. Source: desk log, November 2026.

This matters now because two desk staff leave in February, so the desk will have less time for this work.

## Expectations

### E-01 Members hold a study room without desk staff
- **Measure:** Of all study room bookings in 8 weeks, the share made by the member without staff. Pass if that share is at least 70 in 100.
- **Hold:** must

### E-02 Booked study rooms are used
- **Measure:** Of booked study rooms in those 8 weeks, the share that sit empty because nobody turned up. Pass if that share is under 10 in 100. The desk log of November 2026 recorded 22 in 100.
- **Hold:** must

### E-03 Desk staff can still cancel or move a booking
- **Measure:** Time from a staff member starting a cancel or a move until that booking is cancelled or moved. Pass if that time is under 1 minute.
- **Hold:** must

## Appetite

### A-01 First release of member-held study rooms
- **Time:** 6 weeks

The sponsor says this work is worth 6 weeks. No cost was named. Six weeks fits a first release for 6 rooms at one branch, with no payments. The 8 weeks used to read E-01 and E-02 is time after launch, not part of this appetite.

## Limits

### L-01 First release stays at Central
- **Guardrail:** Count of branches in the first release is 1, and that branch is Central. Count of study rooms in that release is 6.

### L-02 A booking stays short and near
- **Guardrail:** Length of a booking is 1 hour or 2 hours, in whole hours. Start of a booking is at most 7 days ahead.

### L-03 No payment is taken
- **Guardrail:** Count of payments taken for a study room booking is 0.

### L-04 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings stay under 8.

### L-05 A member holds few upcoming rooms
- **Guardrail:** Upcoming room bookings held by one member stay at most 2.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** In the first month, the share of bookings for which the member confirms arrival. The bet is false if that share is fewer than 7 in 10.

## Out of scope

- The event hall, because booking it needs a separate policy review.
- Study rooms at the other three branches, because those need a separate policy review.
- Fines for no-shows, because fines need a separate policy review.
