+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "approved"
brief = "brief.md"
author = "agent"
+++

## Outcome

A member can get a Central study room for the hours they need, and a room nobody uses can become available to another member, without that work sitting only on the desk. In the November 2026 desk log, 22 in 100 booked rooms sat empty because nobody arrived.

The measures are the brief's:

- Share of Central study room bookings made with no staff action, over the 8 weeks after first release. Target: at least 70 in 100.
- Share of booked Central study rooms where nobody turned up, counted as in the November 2026 desk log. Target: under 10 in 100, down from 22 in 100.
- Minutes a desk staff member needs to cancel or move one study room booking. Target: under 1 minute.
- Count of Central bookings that start after that room was released because nobody turned up, in the first 8 weeks after first release.

## Requirements

### R-01 A member books a Central study room without staff
- **Who:** A member
- **Can:** Book 1 of Central's 6 study rooms for 1 or 2 whole hours, starting up to 7 days ahead, while holding at most 2 upcoming room bookings, with 0 payment and with no staff action.
- **Example:** A member who holds 0 upcoming room bookings books Central study room 1 for 2 hours starting the next day. Pass if that member holds the booking, paid 0, and no desk staff acted. Fail if staff had to make the booking, the length is not 1 or 2 hours, the start is more than 7 days ahead, the member already held 2 upcoming room bookings, or a payment was taken.
- **Expectation:** E-01
- **Affects:** The member, other members who want that room, desk staff

### R-02 A member confirms arrival for their booking
- **Who:** A member
- **Can:** Confirm arrival for their own Central study room booking.
- **Example:** A member holds a booking that starts at 10:00 and confirms arrival at 10:05. Pass if that booking counts as arrived. Fail if the booking still counts as unused.
- **Expectation:** E-02
- **Affects:** The member, desk staff

### R-03 A room is released 15 minutes after the start when arrival is not confirmed
- **Who:** A member
- **Can:** Book a Central study room that was released because the previous member did not confirm arrival within 15 minutes of the start.
- **Example:** Member A books room 2 from 10:00 to 11:00 and does not confirm arrival by 10:15. At 10:16, member B, who holds 0 upcoming room bookings, books room 2 for 1 hour. Pass if member B holds that booking. Fail if room 2 is still held for member A.
- **Expectation:** E-02, E-04
- **Affects:** The member who did not confirm arrival, the member who takes the room, desk staff

### R-04 A member cancels their own upcoming booking
- **Who:** A member
- **Can:** Cancel their own upcoming Central study room booking with no staff action.
- **Example:** A member who holds 1 upcoming room booking cancels it. Pass if that member then holds 0 upcoming room bookings, the room is free for another member, and no desk staff acted. Fail if the booking remains or staff had to cancel it.
- **Expectation:** E-01, E-02
- **Affects:** The member, other members who want that room, desk staff

### R-05 A member moves their own upcoming booking
- **Who:** A member
- **Can:** Move their own upcoming Central study room booking to another free Central study room slot of 1 or 2 whole hours, starting up to 7 days ahead, while still holding at most 2 upcoming room bookings.
- **Example:** A member who holds 1 upcoming 1-hour booking on Tuesday moves it to a free Central study room on Wednesday for 1 hour. Pass if the Tuesday slot is free, the member holds the Wednesday booking, and no desk staff acted. Fail if the Tuesday booking remains, the new length is not 1 or 2 hours, the new start is more than 7 days ahead, or staff had to move the booking.
- **Expectation:** E-01
- **Affects:** The member, other members who want either room, desk staff

### R-06 Desk staff cancel or move one booking in under 1 minute
- **Who:** A desk staff member
- **Can:** Cancel or move 1 Central study room booking in under 1 minute.
- **Example:** A desk staff member cancels 1 study room booking. A person times the work from the start of the change to the moment it is done. Pass if the time is under 1 minute. Fail if the time is 1 minute or more.
- **Expectation:** E-03
- **Affects:** Desk staff, the member whose booking is changed, other members who may take the room

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Share of Central study room bookings where the member confirms arrival, in the first month after first release. The bet is false if that share is fewer than 7 in 10.

### K-02 Desk capacity falls in February
- **Kind:** fact
Two desk staff leave in February. This can be checked against the staffing roster now.

### K-03 The November no-show rate may already have moved
- **Kind:** fact
The 22 in 100 figure is from the desk log of November 2026. A later month's log can show whether the rate has already changed.

### K-04 Member cancellations may pass the guardrail
- **Kind:** bet
- **Measure:** Member cancellations per 100 study room bookings at Central, in the first 8 weeks after first release. The bet is false if that figure passes 8.

## Out of scope

- The event hall stays out, because booking it needs a separate policy review.
- The other three branches stay out of the first release, because the sponsor named Central only, and those branches need a separate policy review. First release is Central's 6 rooms only.
- Fines for no-shows stay out, because they need a separate policy review.
- Payments for a study room booking stay out. Payments taken must stay at 0.

## Open questions

### Q-01 How long a booked room is held when nobody arrives
- **Owner:** asha
- **Options:** (a) The room is released at the start time if arrival is not confirmed (b) The room is held for 10 minutes after the start (c) The room is held for 15 minutes after the start (d) The room is held for 30 minutes after the start
- **Recommendation:** (c) 15 minutes gives a member time to arrive and still leaves most of a 1-hour booking for another member.
- **Answer:** (c) 15 minutes gives a member time to arrive and still leaves most of a 1-hour booking for another member.

### Q-02 How the library knows a member has arrived
- **Owner:** asha
- **Options:** (a) The member confirms arrival for that booking (b) Desk staff mark that the member arrived (c) The booking counts as arrived unless staff mark that nobody came
- **Recommendation:** (a) The member confirms arrival, which matches the brief's bet on confirmation and keeps this work off the desk.
- **Answer:** (a) The member confirms arrival, which matches the brief's bet on confirmation and keeps this work off the desk.

### Q-03 Whether a member can change their own booking without staff
- **Owner:** asha
- **Options:** (a) A member can cancel their own upcoming booking, and staff still move bookings (b) A member can cancel or move their own upcoming booking (c) Only desk staff cancel or move a booking
- **Recommendation:** (b) A member can cancel or move their own booking, so a room they will not use can go to someone else without desk work.
- **Answer:** (b) A member can cancel or move their own booking, so a room they will not use can go to someone else without desk work.
