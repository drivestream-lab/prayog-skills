+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

A member needs a study room for a set time, and the library needs that booked room used. Today a member gets a study room only by asking staff.

The desk takes about 240 study room bookings a month. Staff spend about 30 hours a month on bookings and on releasing rooms by hand. 22% of booked rooms sit empty because nobody turned up. Source: desk log, November 2026.

This is needed now because two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
Within 8 weeks of the first release, 70% of study room bookings are made without staff.
- **Measure:** Study room bookings made without staff, divided by all study room bookings, over the 8 weeks after the first release.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
Within 8 weeks of the first release, the no-show rate falls from 22% to under 10%.
- **Measure:** Booked study rooms that sit empty because nobody turned up, divided by booked study rooms, over the 8 weeks after the first release.
- **Hold:** must

### E-03 Staff can still change a booking quickly
Staff can cancel or move a booking in under a minute.
- **Measure:** Minutes from starting a staff cancel or move until the booking is changed. Must stay under 1.
- **Hold:** must

## Appetite

### A-01 Time the sponsor says this is worth
The first release covers the Central branch and its 6 study rooms.
- **Time:** 6 weeks

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings. The count must not pass 8.

### L-02 A member holds few upcoming bookings
A member may hold at most 2 upcoming room bookings (Library policy, 2026).
- **Guardrail:** Upcoming room bookings held by one member. The count must not pass 2.

### L-03 Bookings stay short and near
A booking is 1 or 2 hours, at most 7 days ahead. Study rooms are booked in whole hours.
- **Guardrail:** Hours in one booking: 1 or 2. Days ahead: must not pass 7.

### L-04 The first release stays at one branch
- **Guardrail:** Branches in the first release: Central only. Study rooms offered: 6.

### L-05 No payments
- **Guardrail:** Payments taken for a study room booking. The count must stay 0.

### L-06 Arrival may be confirmed for 15 minutes
A member may confirm arrival until 15 minutes after the booking starts.
- **Guardrail:** Minutes after the booking starts when confirmation is still accepted: 15.

## Risks

### K-01 Members may not confirm arrival
Whether members will confirm arrival is still a bet.
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- The other branches stay out, because they need a separate policy review.
- Fines for no-shows stay out, because they need a separate policy review.

## Open questions

### Q-01 How long after a study room booking starts may the member confirm arrival
- **Owner:** Head of library services
- **Options:** (a) 10 minutes after the booking starts (b) 15 minutes after the booking starts (c) 20 minutes after the booking starts (d) 30 minutes after the booking starts
- **Recommendation:** (b) 15 minutes after the booking starts, so a member who is a little late can still confirm.
- **Answer:** (b). Answered by the Head of library services on 2026-12-25.
