+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "product"
+++

## Outcome

Members make study room bookings without staff, fewer booked study rooms sit empty, and staff can still cancel or move a booking.

### E-01 Members make study room bookings without staff
- **Measure:** Within 8 weeks of the first release, at least 70 in 100 study room bookings at the Central branch are created by a member, with no staff member creating the booking. Count from that month's booking record.

### E-02 Fewer booked study rooms sit empty
- **Measure:** Within 8 weeks of the first release, fewer than 10 in 100 booked study rooms at the Central branch sit empty because nobody turned up. Count empty booked rooms divided by booked rooms in that month. The November 2026 desk log baseline is 22 in 100.

### E-03 Staff can still cancel or move a booking
- **Measure:** A staff member can cancel or move a study room booking in under 1 minute, timed from the start of the change to the booking showing the new state.

## Requirements

### R-01 A member books a Central study room without staff
- **Who:** A member
- **Can:** book 1 of the 6 study rooms at the Central branch, for 1 or 2 whole hours, starting at most 7 days after the booking is made, with no staff member creating the booking and with 0 payments taken
- **Example:** A member with 0 upcoming room bookings books 1 study room at the Central branch for 1 whole hour starting 2 days later. Pass if that member holds the booking, no staff member created it, and 0 payments were taken. Fail if a staff member created the booking, the room is not one of the 6 at Central, or a payment was taken.
- **Expectation:** E-01
- **Affects:** the member, other members, staff

### R-02 A member is refused a booking outside the length or horizon
- **Who:** A member
- **Can:** be refused a study room booking that is not 1 or 2 whole hours, or that starts more than 7 days after it is made
- **Example:** A member tries to book 1 study room at the Central branch for 3 whole hours. Pass if that booking is refused. Fail if the member holds a 3-hour booking. A second try for 1 whole hour starting 8 days later is also refused.
- **Expectation:** E-01
- **Affects:** the member, other members, staff

### R-03 A member holds at most 2 upcoming room bookings
- **Who:** A member
- **Can:** hold at most 2 upcoming room bookings, and be refused a third
- **Example:** A member who already holds 2 upcoming room bookings tries to book 1 more study room at the Central branch for 1 whole hour. Pass if the third booking is refused and the member still holds 2. Fail if the member holds 3 upcoming room bookings.
- **Expectation:** E-01
- **Affects:** the member, other members, staff

### R-04 A member cannot book a study room outside the first release
- **Who:** A member
- **Can:** book a study room only at the Central branch, so the count of other branches using the change stays 0
- **Example:** A member tries to book 1 study room at a branch that is not Central, for 1 whole hour. Pass if the booking is refused and 0 other branches hold that booking. Fail if a booking is held at another branch.
- **Expectation:** E-01
- **Affects:** the member, other members, staff

### R-05 A member cancels their own study room booking
- **Who:** A member
- **Can:** cancel their own upcoming study room booking, with no staff member making the cancellation
- **Example:** A member holds 1 upcoming study room booking at the Central branch for 1 whole hour. The member cancels it. Pass if the booking no longer holds the room and no staff member cancelled it. Fail if the room stays held for that member, or staff had to cancel it.
- **Expectation:** E-02
- **Affects:** the member, other members, staff

### R-06 A member confirms arrival in the first 15 minutes
- **Who:** A member who holds a study room booking
- **Can:** confirm arrival in the first 15 minutes of the booked hour
- **Example:** A member holds a 1-hour study room booking at the Central branch. At 10 minutes after the booked hour starts, the member confirms arrival. Pass if the booking still holds the room for that member. Fail if confirmation at 10 minutes is refused, or the booking ends while the member is inside those 15 minutes.
- **Expectation:** E-02
- **Affects:** the member, other members, staff

### R-07 An unconfirmed booking ends and the room is free
- **Who:** Another member
- **Can:** take a study room for the rest of the hour after the booked member did not confirm arrival in the first 15 minutes, because that booking has ended, with no staff member releasing the room by hand
- **Example:** A member books 1 study room at the Central branch for 1 hour and does not confirm arrival in the first 15 minutes. At minute 16, another member takes that same room for the rest of the hour. Pass if the first booking has ended, the second member holds the room, and no staff member released it by hand. Fail if the first booking still holds the room, or staff had to release it.
- **Expectation:** E-02
- **Affects:** the member who did not confirm, the other member, staff

### R-08 A staff member cancels a booking in under 1 minute
- **Who:** A staff member
- **Can:** cancel a study room booking so the booking shows the cancelled state in under 1 minute, timed from the start of the change
- **Example:** A staff member starts cancelling 1 study room booking at the Central branch. Pass if the booking shows cancelled in under 1 minute from the start of the change. Fail if it takes 1 minute or more, or the booking still shows as held.
- **Expectation:** E-03
- **Affects:** staff, the member who held the booking, other members

### R-09 A staff member moves a booking in under 1 minute
- **Who:** A staff member
- **Can:** move a study room booking at the Central branch to another of the 6 study rooms or to another start of 1 or 2 whole hours, at most 7 days ahead, so the booking shows the new state in under 1 minute
- **Example:** A staff member starts moving 1 study room booking at the Central branch from one hour to another 1-hour start 2 days later. Pass if the booking shows the new hour in under 1 minute from the start of the change. Fail if it takes 1 minute or more, or the booking still shows the old hour.
- **Expectation:** E-03
- **Affects:** staff, the member who held the booking, other members

## Risks

### K-01 Whether the November desk log covers Central only
- **Kind:** fact
A person can check the November 2026 desk log now and see whether the 240 bookings, 22 in 100 empty rooms and 30 staff hours cover Central or all branches. The brief does not confirm which.

### K-02 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Payments for a study room booking, because the brief keeps the count of payments taken at 0.

## Open questions

### Q-01 When a member confirms arrival for a booked study room
- **Owner:** Head of library services
- **Options:** (a) In the first 15 minutes of the booked hour (b) Before the booked hour starts (c) At any time during the booked hour (d) Members do not confirm arrival; a staff member marks whether the member turned up
- **Recommendation:** (a) The brief bets that members confirm arrival, and confirming in the first minutes of the hour lets an unused room still be used in that hour.
- **Answer:** (a) The brief bets that members confirm arrival, and confirming in the first minutes of the hour lets an unused room still be used in that hour.

### Q-02 What happens if the member does not confirm arrival
- **Owner:** Head of library services
- **Options:** (a) The booking ends and the room is free for another member for the rest of that hour (b) The booking stays, and the room is counted empty after the hour ends (c) A staff member is asked to release the room by hand
- **Recommendation:** (a) The job is to have the booked room used, and staff now spend time releasing rooms by hand. Fines stay out of scope.
- **Answer:** (a) The job is to have the booked room used, and staff now spend time releasing rooms by hand. Fines stay out of scope.
