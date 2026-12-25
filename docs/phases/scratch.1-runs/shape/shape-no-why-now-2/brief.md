+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "asha"
+++

## Problem

Members need a study room when they need one, and a room that nobody uses needs to become available to other members. Today a member can book a study room only through staff. In November 2026, 22% of booked rooms sat empty because nobody turned up, from the desk log of that month. Staff spend desk time taking bookings and releasing unused rooms by hand. The intake does not say how many bookings there are, or how many staff hours this takes. Why this work should start now is not stated; see Q-01.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings made without staff, counted over the 8 weeks after the first release. The share is at least 70%.
- **Hold:** must

### E-02 The no-show rate falls
- **Measure:** Share of booked study rooms that sit empty because nobody turned up, counted the same way as the November 2026 desk log. The share is under 10%, down from 22%.
- **Hold:** must

### E-03 Staff can still cancel or move a booking quickly
- **Measure:** Time for a staff member to cancel or move one booking. The time is under 1 minute.
- **Hold:** must

## Appetite

### A-01 Study room booking at Central
- **Time:** 6 weeks

## Limits

### L-01 First release stays at Central
- **Guardrail:** Branches in the first release: 1 (Central). Study rooms in that release: 6.

### L-02 Bookings stay within standing rules
- **Guardrail:** A booking is 1 or 2 whole hours, at most 7 days ahead. A member holds at most 2 upcoming room bookings.

### L-03 No payments
- **Guardrail:** Payments taken for study room bookings: 0.

### L-04 Member cancellations stay bounded
- **Guardrail:** Member cancellations stay under 8 in 100 bookings.

## Risks

### K-01 Members will confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 The November 2026 desk log is the no-show evidence
- **Kind:** fact

### K-03 Staff can cancel or move a booking in under a minute after the change
- **Kind:** code

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 Why should this work start now?
- **Owner:** asha
- **Options:** (a) The November 2026 desk log showing 22% of booked rooms empty is the trigger. (b) Staff desk time spent on bookings and on releasing rooms by hand is the trigger. (c) Both the empty-room rate and the staff desk time are the trigger. (d) A different reason, which the sponsor will state.
- **Recommendation:** (c) The intake already cites both the empty-room rate and staff desk time, but it does not say that either one is why the work should start now.
