+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Within 8 weeks of launch at Central, 70 in 100 study room bookings are made without staff. Measure: Central study room bookings made without staff, divided by all Central study room bookings, over 8 weeks after launch. Pass at 70 in 100 or more.

Within 8 weeks of launch at Central, booked rooms that sit empty because the member did not turn up fall from 22 in 100 to under 10 in 100. Measure: Central study room bookings where the room sat empty and the member did not turn up, divided by Central study room bookings, over 8 weeks after launch. Pass under 10 in 100.

Staff can still cancel or move a study room booking in under 1 minute. Measure: Time from a staff member starting a cancel or a move until that booking is cancelled or moved. Pass under 1 minute.

## Requirements

### R-01 A member books a Central study room without staff
- **Who:** A library member
- **Can:** book one of the 6 Central study rooms for 1 or 2 whole hours, starting at most 7 days ahead, without asking staff, when that member holds fewer than 2 upcoming room bookings and the room is free for those hours. The work takes no payment.
- **Example:** A member who holds 0 upcoming room bookings books 1 Central study room for 2 whole hours starting 3 days ahead, without asking staff. Pass if the member then holds 1 upcoming booking for that room and those 2 hours. Fail if staff must complete the booking, or if the member does not hold it.
- **Expectation:** E-01
- **Affects:** the member, staff, other members

### R-02 Staff still book a Central study room for a member
- **Who:** A staff member
- **Can:** book one of the 6 Central study rooms for a member for 1 or 2 whole hours, starting at most 7 days ahead, when that member holds fewer than 2 upcoming room bookings and the room is free for those hours. The work takes no payment.
- **Example:** A staff member books 1 Central study room for a member who holds 0 upcoming room bookings, for 1 whole hour starting 1 day ahead. Pass if that member then holds 1 upcoming booking for that room and hour. Fail if the member does not hold that booking.
- **Expectation:** E-01
- **Affects:** staff, the member, other members

### R-03 A member cancels their own Central study room booking
- **Who:** A library member
- **Can:** cancel their own upcoming Central study room booking without asking staff, so the room can be booked again.
- **Example:** A member who holds 1 upcoming Central study room booking cancels it without asking staff. Pass if the member then holds 0 upcoming room bookings and another member can book that room for the same hour. Fail if the first member still holds the booking, or if the room cannot be booked again.
- **Expectation:** E-01
- **Affects:** the member, staff, other members

### R-04 A member confirms arrival for a booked study room
- **Who:** A library member
- **Can:** confirm that they arrived for their Central study room booking during the booked hour.
- **Example:** A member who holds a 1-hour Central study room booking confirms arrival during that hour. Pass if that booking is recorded as arrived. Fail if it is still recorded as not arrived.
- **Expectation:** E-02
- **Affects:** the member, staff

### R-05 Staff release a study room the member did not use
- **Who:** A staff member
- **Can:** release a Central study room booking when the member did not turn up, so the room can be booked again.
- **Example:** A member holds a 1-hour Central study room booking and does not turn up. Staff release that booking. Pass if another member can then book that room for that hour. Fail if the room stays held for the member who did not turn up.
- **Expectation:** E-02
- **Affects:** staff, the member, other members

### R-06 Staff cancel a study room booking in under 1 minute
- **Who:** A staff member
- **Can:** cancel a Central study room booking in under 1 minute, so the member no longer holds it and the room can be booked again.
- **Example:** A staff member starts cancelling 1 Central study room booking. Pass if that booking is cancelled in under 1 minute, the member who held it no longer holds it, and another member can book that room for the same hour. Fail if the cancel takes 1 minute or more, or if the booking is still held.
- **Expectation:** E-03
- **Affects:** staff, the member, other members

### R-07 Staff move a study room booking in under 1 minute
- **Who:** A staff member
- **Can:** move a Central study room booking to another free Central study room hour of 1 or 2 whole hours, starting at most 7 days ahead, in under 1 minute.
- **Example:** A staff member starts moving 1 Central study room booking from one free 1-hour slot to another free 1-hour slot at Central. Pass if the booking is moved in under 1 minute, the member holds the new slot, the member does not hold the old slot, and another member can book the old room for the old hour. Fail if the move takes 1 minute or more, or if the member still holds the old slot.
- **Expectation:** E-03
- **Affects:** staff, the member, other members

## Risks

### K-01 Members confirm arrival
It is not yet known whether members will confirm that they arrived for a booked study room.
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 Desk log figures may not be Central-only
The November 2026 desk log figures are not stated as Central only, while the first release is Central only. A person can check that log now.
- **Kind:** fact

## Out of scope

- The event hall is out of scope, because it needs a separate policy review.
- Branches other than Central are out of scope, because they need a separate policy review.
- Fines for no-shows are out of scope, because they need a separate policy review.
- Payments are out of scope.
- A study room booking of other than 1 or 2 whole hours, or starting more than 7 days ahead, is out of scope.
