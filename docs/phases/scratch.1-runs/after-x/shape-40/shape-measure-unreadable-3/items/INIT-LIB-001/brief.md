+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

A member who needs a study room can get one only by asking staff. The desk takes about 240 study room bookings a month, and staff spend about 30 hours a month on those bookings and on releasing rooms by hand (desk log, November 2026). Of booked rooms, 22% sit empty because nobody turned up (desk log, November 2026). Two desk staff leave in February, so the same work will fall on fewer people.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** In the 8 weeks after the first release is in use, the share of Central branch study room bookings made without staff. Count those bookings divided by all study room bookings in that window. Target: at least 70 in 100.
- **Hold:** must

### E-02 Fewer booked study rooms sit empty
- **Measure:** In the 8 weeks after the first release is in use, the share of booked Central branch study rooms where nobody turned up. Count empty booked rooms divided by booked rooms in that window. The November 2026 desk log put this at 22 in 100. Target: under 10 in 100.
- **Hold:** must

## Appetite

### A-01 Time the sponsor says this is worth
- **Time:** 6 weeks

## Limits

### L-01 First release stays at the Central branch
- **Guardrail:** Count branches and study rooms in the first release. Branches must not pass 1. Rooms must not pass 6.

### L-02 A booking stays 1 or 2 whole hours
- **Guardrail:** Count booking length in hours. Length must not be under 1 or over 2, and must be a whole number.

### L-03 A booking is at most 7 days ahead
- **Guardrail:** Count days from the booking to the slot start. That count must not pass 7.

### L-04 No payments
- **Guardrail:** Count payments taken for a study room booking. That count must stay 0.

### L-05 Member cancellations stay low
- **Guardrail:** Count member cancellations per 100 study room bookings. That count must stay under 8.

### L-06 A member holds at most 2 upcoming room bookings
- **Guardrail:** Count upcoming room bookings held by one member. That count must not pass 2.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** fewer than 7 in 10 members confirm arrival in the first month

### K-02 Two desk staff leave in February
- **Kind:** fact

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 What count shows that staff remain in control?
- **Owner:** Head of library services
- **Options:** (a) Keep this as a must expectation. The sponsor names what is counted and the level. (b) Keep this as a may-flex expectation. The sponsor names what is counted and the level. (c) Drop this from the brief. The other expectations and limits are enough. (d) Recast this as a limit. The sponsor names what is counted and the level it must not pass.
- **Recommendation:** (a), because the sponsor wrote that staff must feel in control.
