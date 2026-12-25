+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members need a study room for a set hour. Today they can book one only by asking desk staff. The desk takes about 240 study room bookings a month. 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month taking those bookings and releasing empty rooms by hand. Source: desk log, November 2026.

The outcome is that members book a study room without staff, fewer booked study rooms sit empty, and staff can cancel or move a booking quickly.

- Members book a study room without staff. Measure: count of study room bookings made without staff, divided by all study room bookings, from the booking record. Target: at least 70 in 100, read 8 weeks after launch.
- Fewer booked study rooms sit empty. Measure: count of booked study rooms that sit empty because nobody turned up, divided by all booked study rooms, from the desk log. Target: under 10 in 100, down from 22 in 100, read 8 weeks after launch.
- Staff can cancel or move a booking quickly. Measure: time for a staff member to cancel or move one booking, from the start of the change to the saved result. Target: under 1 minute.

Guardrails from the brief still hold: member cancellations must not pass 8 in 100 bookings; one member must not hold more than 2 upcoming room bookings; the first release is Central only and must not pass 6 study rooms; a booking is 1 or 2 whole hours and may start at most 7 days ahead; payments taken for a study room booking must not pass 0.

## Requirements

### R-01 A member books a study room without staff
- **Who:** A member
- **Can:** Book one study room at Central for 1 or 2 whole hours, starting at most 7 days ahead, without asking staff, while holding fewer than 2 upcoming room bookings, with no payment taken.
- **Example:** A member with 0 upcoming room bookings books 1 study room at Central for 2 whole hours starting 3 days ahead, without asking staff. Pass: the booking is held for that member and 0 payments are taken. Fail: staff must take the booking, the booking is not held, or a payment is taken.
- **Expectation:** E-01
- **Affects:** the member who books; other members who can no longer book that room for those hours; staff who no longer take that booking

### R-02 A member holds at most 2 upcoming room bookings
- **Who:** A member
- **Can:** Hold at most 2 upcoming room bookings, and is refused a further study room booking while already holding 2.
- **Example:** A member who already holds 2 upcoming room bookings tries to book 1 more study room at Central. Pass: the further booking is refused and the member still holds 2 upcoming room bookings. Fail: the member holds 3 upcoming room bookings.
- **Expectation:** E-01
- **Affects:** the member who tries to book; other members who may still book that room; staff who would otherwise take the booking

### R-03 A member confirms arrival for a booked study room
- **Who:** A member
- **Can:** Confirm arrival for a study room booking they hold, so a booked room that is used is not left looking empty.
- **Example:** A member who holds 1 study room booking for 10:00 confirms arrival at 10:00. Pass: that 1 booking is marked as arrived. Fail: the member cannot confirm arrival, or the booking is not marked as arrived.
- **Expectation:** E-02
- **Affects:** the member who confirms arrival; staff who currently release empty rooms by hand; other members who may need that room if nobody arrives

### R-04 A member cancels their own study room booking
- **Who:** A member
- **Can:** Cancel a study room booking they hold, which frees that room for those hours.
- **Example:** A member who holds 1 upcoming study room booking at Central cancels that 1 booking. Pass: the booking is no longer held and another member can book that room for those hours. Fail: the booking stays held, or another member cannot book the freed room.
- **Expectation:** E-02
- **Affects:** the member who cancels; other members who can then book that room; staff who no longer release that booking by hand

### R-05 Staff cancel a study room booking in under 1 minute
- **Who:** A staff member
- **Can:** Cancel one study room booking, from the start of the change to the saved result, in under 1 minute. The member who held the booking loses it. Other members can then book that room for those hours.
- **Example:** A staff member cancels 1 study room booking. Pass: the saved result is a cancelled booking and the time from the start of the change to that result is under 1 minute. Fail: the booking is still held, or the time is 1 minute or more.
- **Expectation:** E-03
- **Affects:** the staff member who cancels; the member whose booking is cancelled; other members who can then book that room

### R-06 Staff move a study room booking in under 1 minute
- **Who:** A staff member
- **Can:** Move one study room booking to another hour or room that the limits still allow, from the start of the change to the saved result, in under 1 minute. The member keeps a booking. The old room and hours are freed. The new room and hours are taken.
- **Example:** A staff member moves 1 study room booking from 10:00 to 14:00 on the same day, still 1 whole hour at Central. Pass: the saved result is the booking held at 14:00, the 10:00 slot is free, and the time from the start of the change to that result is under 1 minute. Fail: the booking is not held at 14:00, the 10:00 slot stays held, or the time is 1 minute or more.
- **Expectation:** E-03
- **Affects:** the staff member who moves the booking; the member whose booking is moved; other members who lose the new slot or can then book the old slot

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** Count of members who confirm arrival in the first month, divided by members who booked. The bet is false if that share is fewer than 7 in 10.

### K-02 Two desk staff leave in February
- **Kind:** fact
- A person can check the leaving dates with the Head of library services.

### K-03 Unused rooms still need a person to free them
- **Kind:** bet
- **Measure:** Count of booked study rooms that sit empty because nobody turned up, divided by all booked study rooms, from the desk log, read 8 weeks after launch. The bet that arrival confirmation alone brings that share under 10 in 100 is false if the share is 10 in 100 or more.

## Out of scope

- The event hall stays out, because booking it needs a separate policy review.
- The other branches stay out, because this release is Central only and the other branches need a separate policy review.
- Fines for no-shows stay out, because fines need a separate policy review.
- Payments for a study room booking stay out.
- Study rooms beyond 6 at Central stay out of this release.
- Bookings that are not 1 or 2 whole hours, or that start more than 7 days ahead, stay out.
