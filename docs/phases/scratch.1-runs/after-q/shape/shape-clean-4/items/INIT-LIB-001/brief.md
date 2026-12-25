+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
+++

## Problem

Members need a study room for a set time. Today they can get one only by asking desk staff. Staff also spend desk time releasing rooms by hand when nobody turns up. In November 2026, 22% of booked rooms sat empty because nobody turned up (desk log of November 2026). Two desk staff leave in February, so the desk will have less time for this work.

How often members need a room, and how much desk time this takes, are not given. Those figures and their sources are asked below.

## Expectations

### E-01 Most study room bookings are made without staff
- **Hold:** must
- **Measure:** Within 8 weeks, bookings made without staff are at least 70 in 100, counted from booking records.

### E-02 Fewer booked rooms sit empty
- **Hold:** must
- **Measure:** No-show rate falls from 22% to under 10%. Count booked rooms where nobody turned up, divided by booked rooms, from the desk log.

### E-03 Staff can still cancel or move a booking quickly
- **Hold:** must
- **Measure:** Time from the start of a staff cancel or move to the updated booking is under one minute.

## Appetite

### A-01 Time this item is worth
- **Hold:** must
- **Time:** 6 weeks

## Limits

### L-01 First release stays on the Central branch
- **Guardrail:** Count of other branches, and of rooms other than Central's 6, in the first release. Must stay 0.

### L-02 A booking stays 1 or 2 hours and at most 7 days ahead
- **Guardrail:** Count of bookings that are not 1 or 2 whole hours, or that start more than 7 days ahead. Must stay 0.

### L-03 No payments for study rooms
- **Guardrail:** Count of payments taken for a study room booking. Must stay 0.

### L-04 Member cancellations stay under 8 in 100
- **Guardrail:** Member cancellations divided by bookings. Must stay under 8 in 100.

### L-05 A member holds at most 2 upcoming room bookings
- **Guardrail:** Count of members with more than 2 upcoming room bookings. Must stay 0. Source: Library policy, 2026.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 Desk time on bookings is not yet counted
- **Kind:** fact
- **Measure:** A count of desk time on bookings and hand releases, with a named source, is still missing.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 Who is the sponsor of this item?
- **Owner:** Head of library services
- **Options:** A: Head of library services; B: A named desk lead; C: Another named sponsor, given with the answer
- **Recommendation:** A, because that role already decided that study rooms are booked in whole hours.

### Q-02 How often do members need a study room, and what is the source?
- **Owner:** Head of library services
- **Options:** A: Give the booking count for November 2026 from the desk log; B: Give another named period, count and source; C: State that no count is held, and name who will start counting
- **Recommendation:** A, because the no-show rate already comes from the desk log of November 2026.

### Q-03 How much desk time do staff spend on bookings and on releasing rooms by hand, and what is the source?
- **Owner:** Head of library services
- **Options:** A: Give hours or minutes per week, with a named source; B: Give a count of booking and release actions at the desk, with a named source; C: State that no count is held, and name who will start counting
- **Recommendation:** A, because the problem needs a cost that a person can check.
