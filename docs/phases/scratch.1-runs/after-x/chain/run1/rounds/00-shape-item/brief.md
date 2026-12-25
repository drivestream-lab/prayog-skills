+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "Head of library services"
+++

## Problem

Members need a study room for a set hour. Today they can book one only by asking desk staff. The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month taking those bookings and releasing empty rooms by hand. Source: desk log, November 2026. Why now: two desk staff leave in February, so the desk will have less time to take bookings and free unused rooms.

## Expectations

### E-01 Members book a study room without staff
- **Hold:** must
- **Measure:** Count of study room bookings made without staff, divided by all study room bookings, from the booking record. Target: at least 70 in 100, read 8 weeks after launch.

### E-02 Fewer booked study rooms sit empty
- **Hold:** must
- **Measure:** Count of booked study rooms that sit empty because nobody turned up, divided by all booked study rooms, from the desk log. Target: under 10 in 100, down from 22 in 100, read 8 weeks after launch.

### E-03 Staff can cancel or move a booking quickly
- **Hold:** must
- **Measure:** Time for a staff member to cancel or move one booking, from the start of the change to the saved result. Target: under 1 minute.

## Appetite

### A-01 Time this item is worth
- **Time:** 6 weeks
- The sponsor named no cost.

## Limits

### L-01 Member cancellations stay rare
- **Guardrail:** Count of member cancellations divided by all study room bookings. Must not pass 8 in 100.

### L-02 A member holds few upcoming bookings
- **Guardrail:** Count of upcoming room bookings held by one member. Must not pass 2. Source: Library policy, 2026.

### L-03 First release stays at Central
- **Guardrail:** Count of branches whose study rooms members can book. Must not pass 1. Count of study rooms in that release. Must not pass 6.

### L-04 A booking stays short and near
- **Guardrail:** Length of one booking in hours. Must be 1 or 2. Days ahead a booking may start. Must not pass 7. Study rooms are booked in whole hours.

### L-05 No payments
- **Guardrail:** Count of payments taken for a study room booking. Must not pass 0.

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** Count of members who confirm arrival in the first month, divided by members who booked. The bet is false if that share is fewer than 7 in 10.

### K-02 Two desk staff leave in February
- **Kind:** fact
- A person can check the leaving dates with the Head of library services.

## Out of scope

- The event hall stays out, because booking it needs a separate policy review.
- The other branches stay out, because this release is Central only and the other branches need a separate policy review.
- Fines for no-shows stay out, because fines need a separate policy review.
