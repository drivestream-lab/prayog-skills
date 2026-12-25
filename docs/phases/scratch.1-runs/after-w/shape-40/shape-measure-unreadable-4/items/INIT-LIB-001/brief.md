+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room at a time they choose, and a booked room needs to be used. Today a member can get a study room only by asking desk staff.

The desk takes about 240 study room bookings a month. Staff spend about 30 hours a month on those bookings and on releasing rooms by hand. 22% of booked rooms sit empty because nobody turned up. Source: desk log, November 2026.

This matters now because two desk staff leave in February, so the same booking work will fall on fewer people.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Count of study room bookings made without staff, divided by all study room bookings at the Central branch, over the 8 weeks after the first release. Target: at least 70 in 100.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms that sit empty because nobody turned up, from the desk log, over the 8 weeks after the first release. Target: under 10 in 100, down from 22 in 100 in November 2026.
- **Hold:** must

## Appetite

### A-01 Six weeks for the first release
- **Time:** 6 weeks

The 8 weeks used to read E-01 and E-02 after launch are not part of this appetite. Six weeks fits a first release at one branch with 6 study rooms.

## Limits

### L-01 First release stays at the Central branch
- **Guardrail:** Count of branches and study rooms in the first release. Must stay at 1 branch and 6 rooms.

### L-02 Booking length and lead time stay bounded
- **Guardrail:** Hours in one booking, and days ahead a booking may be made. A booking is 1 or 2 whole hours, at most 7 days ahead.

### L-03 No payments for study rooms
- **Guardrail:** Count of payments taken for a study room booking. Must stay at 0.

### L-04 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings. Must stay under 8.

### L-05 A member holds few upcoming bookings
- **Guardrail:** Upcoming study room bookings held by one member. Must not pass 2. Source: Library policy, 2026.

## Risks

### K-01 Two desk staff leave in February
- **Kind:** fact

### K-02 Members will confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because the first release is the Central branch only, and the other branches need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 How will we count that staff remain in control of study room bookings?
- **Owner:** Head of library services
- **Options:** (a) Count the share of Central branch study room bookings that desk staff can still view and cancel on the day of the booking; target 100 in 100. (b) Count remaining desk staff who can still release an empty booked room on the day; target every remaining desk staff member. (c) Drop staff control as its own expectation, and treat L-04 as the only control measure.
- **Recommendation:** (a), because staff today keep control by seeing a booking and releasing a room that sits empty, and that can be counted.
