+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room at a chosen time, and today only desk staff can book one. About 240 study room bookings a month; 22% sit empty after no-shows; staff spend about 30 hours a month on bookings and releasing rooms. Source: desk log, November 2026. Why now: two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Hold:** must
- **Measure:** Within 8 weeks of launch, the share of study room bookings made without staff, counted from the booking record, is at least 70%.

### E-02 Fewer booked rooms sit empty
- **Hold:** must
- **Measure:** Within 8 weeks of launch, the share of booked study rooms that sit empty because nobody turned up, counted from the desk log, is under 10%.

### E-03 Staff can still cancel or move a booking in under a minute
- **Hold:** must
- **Measure:** Staff cancel or move a booking in under 1 minute. Count rules wait on Q-01.

## Appetite

### A-01 Six weeks
- **Time:** 6 weeks

Worth 6 weeks. No cost named. Eight weeks to read measures is not appetite.

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings must not pass 8.

### L-02 First release stays at Central
- **Guardrail:** Study room bookings at any branch other than Central, or for any room other than Central's 6 study rooms, must be 0.

### L-03 Bookings stay 1 or 2 hours
- **Guardrail:** Study room bookings that are not 1 hour or 2 hours must be 0.

### L-04 Bookings stay at most 7 days ahead
- **Guardrail:** Study room bookings made more than 7 days ahead must be 0.

### L-05 No payments
- **Guardrail:** Payments taken for a study room booking must be 0.

### L-06 A member holds at most 2 upcoming room bookings
- **Guardrail:** Members holding more than 2 upcoming room bookings must be 0.

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false. Count rules wait on Q-02.

### K-02 Two desk staff leave in February
- **Kind:** fact
- **Measure:** The sponsor can confirm whether two desk staff leave in February.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 How is a staff cancel or move counted as under a minute?
- **Owner:** Head of library services
- **Options:**
  - (a) Every cancel or move, timed by a person from start until the booking record shows the result.
  - (b) At least 9 in 10, timed as in (a).
  - (c) Every cancel or move, timed from booking-record timestamps.
- **Recommendation:** (a). Intake names no share or timestamp.

### Q-02 What counts as a member confirming arrival?
- **Owner:** Head of library services
- **Options:**
  - (a) Of members with a first-month study room booking, the share who check in at the desk, from the desk log.
  - (b) Of those members, the share who arrive and use the room, from the desk log.
  - (c) Of members who booked without staff, the share who confirm in the booking record before start.
- **Recommendation:** (a). No-shows today come from the desk log.
