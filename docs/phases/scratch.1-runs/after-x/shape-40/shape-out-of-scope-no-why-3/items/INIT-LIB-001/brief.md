+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room for a set hour, and a booked room should be used. Today a member can book a study room only through staff. The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month on bookings and on releasing rooms by hand. Source: desk log of November 2026. Why now: two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings made without staff, over the 8 weeks after the change is in use. Target: 70%.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms that sit empty because nobody turned up, from the desk log. Target: under 10%, down from 22%.
- **Hold:** must

### E-03 Staff can still change a booking quickly
- **Measure:** Time for staff to cancel or move one booking. Target: under a minute.
- **Hold:** must

## Appetite

### A-01 Six weeks
- **Time:** 6 weeks

## Limits

### L-01 First release is Central only
- **Guardrail:** Branches in the first release: 1. Study rooms in the first release: 6.

### L-02 Booking length and horizon
- **Guardrail:** Bookings that are not 1 or 2 whole hours: 0. Bookings more than 7 days ahead: 0.

### L-03 At most 2 upcoming room bookings
- **Guardrail:** Members with more than 2 upcoming room bookings: 0.

### L-04 No payments
- **Guardrail:** Payments taken: 0.

### L-05 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 bookings stay under 8.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 confirm arrival in the first month, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact

## Out of scope

- The event hall.
- The other branches.
- Fines for no-shows.

## Open questions

### Q-01 Why is the event hall out of scope?
The intake says the event hall stays out, and gives no reason.
- **Owner:** Head of library services
- **Options:** (a) The event hall is a different booking job from study rooms (b) Include the event hall in this item (c) Leave the event hall out until study-room booking is in use at Central
- **Recommendation:** (a) The event hall is a different booking job from study rooms

### Q-02 Why are the other branches out of scope?
The intake says the other branches stay out, and gives no reason. The library has four branches.
- **Owner:** Head of library services
- **Options:** (a) This release is limited to Central as the first site (b) Include all four branches in this item (c) Include Central and one other branch
- **Recommendation:** (a) This release is limited to Central as the first site

### Q-03 Why are fines for no-shows out of scope?
The intake says fines for no-shows stay out, and gives no reason.
- **Owner:** Head of library services
- **Options:** (a) This item changes booking and no-shows without adding charges; fines are a later policy (b) Add fines for no-shows in this item (c) Decide fines after the first month of arrival confirmation
- **Recommendation:** (a) This item changes booking and no-shows without adding charges; fines are a later policy
