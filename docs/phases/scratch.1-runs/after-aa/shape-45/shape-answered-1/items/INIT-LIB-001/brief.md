+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

Members need a study room for a booked hour, and a booked room should be used by the member who booked it. Today a member can book a study room only through staff. The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month on bookings and on releasing rooms by hand. Source: desk log, November 2026. This is needed now because two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** In the 8 weeks after the first release, at least 70% of study room bookings are made by the member without staff.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** In the 8 weeks after the first release, the no-show rate is under 10%. The desk log of November 2026 counted 22%.
- **Hold:** must

## Appetite

### A-01 Six weeks for the first release
- **Time:** 6 weeks

## Limits

### L-01 First release is the Central branch only
- **Guardrail:** The first release covers only the Central branch and its 6 study rooms.

### L-02 A booking is 1 or 2 hours
- **Guardrail:** A study room booking is 1 or 2 hours, in whole hours, and at most 7 days ahead.

### L-03 No payments
- **Guardrail:** This work takes no payments.

### L-04 Member cancellations stay low
- **Guardrail:** Member cancellations stay under 8 in 100 bookings.

### L-05 Staff can still change a booking quickly
- **Guardrail:** Staff can cancel or move a booking in under a minute.

### L-06 A member has 15 minutes to confirm arrival
- **Guardrail:** A member may confirm arrival until 15 minutes after the booking starts.

### L-07 A member holds at most 2 upcoming bookings
- **Guardrail:** A member may hold at most 2 upcoming room bookings.

## Risks

### K-01 Two desk staff leave in February
- **Kind:** fact

### K-02 The programme can count bookings made without staff
- **Kind:** code

### K-03 Members will confirm arrival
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
