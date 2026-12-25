+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "asha"
+++

## Problem

Members need a study room for a set hour, and a booked room that nobody uses needs to be free for someone else. Today a member can get a study room only through staff. The desk log for November 2026 shows that 22% of booked rooms sat empty because nobody turned up. Staff spend desk time taking bookings and releasing unused rooms by hand. Two desk staff leave in February, so the desk cannot keep carrying this work.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings made without staff, counted from the booking record over the first 8 weeks after release. Target: 70%.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** No-show rate: booked rooms where nobody turned up, counted from the same log used for the November 2026 figure of 22%. Target: under 10%.
- **Hold:** must

### E-03 Staff can still cancel or move a booking quickly
- **Measure:** Time for a desk staff member to cancel or move one booking, counted on the desk. Target: under a minute.
- **Hold:** must

## Appetite

### A-01 Six weeks of work
- **Time:** 6 weeks

## Limits

### L-01 First release stays on the Central branch
- **Guardrail:** Branches and study rooms in the first release. Count: Central only, its 6 study rooms.

### L-02 A booking stays a short, near-term slot
- **Guardrail:** Length and horizon of a booking. Count: 1 or 2 hours, at most 7 days ahead. Study rooms stay booked in whole hours (C-01). A member holds at most 2 upcoming room bookings (F-02).

### L-03 No payments
- **Guardrail:** Payment steps on a study room booking. Count: 0.

### L-04 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 bookings. Count: under 8.

## Risks

### K-01 Members will confirm arrival
- **Kind:** bet
- **Measure:** Share of bookings where the member confirms arrival in the first month. The bet is false if fewer than 7 in 10 confirm.

### K-02 Two desk staff leave in February
- **Kind:** fact

## Out of scope

- The event hall stays out. Why is open in Q-01.
- The other branches stay out. Why is open in Q-02.
- Fines for no-shows stay out. Why is open in Q-03.

## Open questions

### Q-01 Why does the event hall stay out?
- **Owner:** asha
- **Options:** (a) This item is only the study-room job; the hall is a different booking job. (b) Hall bookings stay with staff until study-room booking is proven at Central. (c) Hall use is too rare to change in this item.
- **Recommendation:** (a)

### Q-02 Why do the other branches stay out?
- **Owner:** asha
- **Options:** (a) Try the change on Central's 6 study rooms before the other three branches. (b) Other branches keep staff booking until Central's no-show rate is under 10%. (c) Other branches have different room rules and need their own item.
- **Recommendation:** (a)

### Q-03 Why do fines for no-shows stay out?
- **Owner:** asha
- **Options:** (a) Cut no-shows by releasing unused rooms, without charging members. (b) Fines need a payments path, and this item has no payments. (c) Decide on fines only after the arrival-confirm bet is settled.
- **Recommendation:** (b)
