+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

Members need a study room at a chosen time. Today only desk staff can book one. Desk log, November 2026: about 240 bookings a month, 22% sit empty after no-shows, staff spend about 30 hours a month on bookings and releasing rooms. Why now: two desk staff leave in February.

## Expectations

### E-01 Bookings made without staff
- **Hold:** must
- **Measure:** Within 8 weeks of launch, the share of study room bookings made without staff, counted from the booking record, is at least 70%.

### E-02 Booked rooms sit empty
- **Hold:** must
- **Measure:** Within 8 weeks of launch, the share of booked study rooms that sit empty because nobody turned up, counted from the desk log, is under 10%.

### E-03 Staff cancel or move in under a minute
- **Hold:** must
- **Measure:** Every staff cancel or move of a study room booking finishes in under 1 minute, timed by a person from when staff start until the booking record shows the result.

## Appetite

### A-01 Six weeks
- **Time:** 6 weeks

Worth 6 weeks. No cost named.

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings must not pass 8.

### L-02 First release stays at Central
- **Guardrail:** Bookings outside Central's 6 study rooms must be 0.

### L-03 Bookings stay 1 or 2 hours
- **Guardrail:** Bookings that are not 1 or 2 hours must be 0.

### L-04 Bookings stay at most 7 days ahead
- **Guardrail:** Bookings made more than 7 days ahead must be 0.

### L-05 No payments
- **Guardrail:** Payments taken for a study room booking must be 0.

### L-06 A member holds at most 2 upcoming room bookings
- **Guardrail:** Members holding more than 2 upcoming room bookings must be 0.

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members with a first-month study room booking check in at the desk, counted from the desk log, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact
- **Measure:** The sponsor can confirm whether two desk staff leave in February.

## Out of scope

- The event hall, the other branches, and fines for no-shows, because those need a separate policy review.

## Open questions

### Q-01 How is a staff cancel or move counted as under a minute?
- **Owner:** Head of library services
- **Options:**
  - (a) Every cancel or move, timed by a person from start until the booking record shows the result.
  - (b) At least 9 in 10, timed as in (a).
  - (c) Every cancel or move, timed from booking-record timestamps.
- **Recommendation:** (a). Intake names no share or timestamp.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-02 What counts as a member confirming arrival?
- **Owner:** Head of library services
- **Options:**
  - (a) Of members with a first-month study room booking, the share who check in at the desk, from the desk log.
  - (b) Of those members, the share who arrive and use the room, from the desk log.
  - (c) Of members who booked without staff, the share who confirm in the booking record before start.
- **Recommendation:** (a). No-shows today come from the desk log.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.
