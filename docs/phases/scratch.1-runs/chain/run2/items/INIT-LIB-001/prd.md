+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Within 8 weeks of first release at Central, at least 70 in 100 study room bookings are made without staff. In those 8 weeks, booked Central rooms empty with no arrival fall under 10 in 100, from 22 in 100. Staff can cancel or move a study room booking in under a minute.

The measures are the brief's. Central bookings with no staff action, divided by all Central study room bookings, over those 8 weeks: at least 70 in 100. Central bookings with no recorded arrival and an empty room, divided by all Central bookings, over those 8 weeks: under 10 in 100. Seconds from start of a staff cancel or move until done, for 10 consecutive actions at Central: each under 60 seconds.

## Requirements

### R-01 A member books a free Central study room without staff
A member can take a free study room at Central without asking staff, within the booking limits of this item.
- **Who:** A member
- **Can:** book a free Central study room without staff
- **Example:** A member who holds 0 upcoming room bookings books 1 of Central's 6 study rooms for 2 hours, starting 3 days ahead. The booking is made with 0 staff actions.
- **Expectation:** E-01
- **Affects:** the member, other members who may want the same room, staff at the Central desk

### R-02 A member cannot book more than 7 days ahead
A member can try, and is refused, when the start is more than 7 days ahead.
- **Who:** A member
- **Can:** be refused a Central study room booking that starts more than 7 days ahead
- **Example:** A member who holds 0 upcoming room bookings tries to book 1 of Central's 6 study rooms for 1 hour, starting 8 days ahead. The booking is refused, and that try adds 0 bookings.
- **Expectation:** E-01
- **Affects:** the member, staff at the Central desk

### R-03 A member who holds 2 upcoming bookings cannot take a third
A member may hold at most 2 upcoming room bookings. A third upcoming booking is refused.
- **Who:** A member
- **Can:** be refused a further Central study room booking while holding 2 upcoming room bookings
- **Example:** A member who already holds 2 upcoming room bookings tries to book 1 of Central's 6 study rooms for 1 hour, starting 1 day ahead. The booking is refused, and the member still holds 2 upcoming room bookings.
- **Expectation:** E-01
- **Affects:** the member, other members who may want the same room, staff at the Central desk

### R-04 A booking is 1 or 2 whole hours
A study room booking is 1 or 2 whole hours. Other lengths are refused.
- **Who:** A member
- **Can:** book a Central study room for 1 or 2 whole hours, and be refused any other length
- **Example:** A member who holds 0 upcoming room bookings books 1 of Central's 6 study rooms for 1 hour, starting 2 days ahead, and that booking stands. The same member then tries a 3 hour booking of a free Central study room, starting 2 days ahead. The 3 hour try is refused.
- **Expectation:** E-01
- **Affects:** the member, staff at the Central desk

### R-05 A study room booking takes no payment
Study room bookings take no payments.
- **Who:** A member
- **Can:** complete a Central study room booking with 0 payment charges
- **Example:** A member who holds 0 upcoming room bookings books 1 of Central's 6 study rooms for 1 hour, starting 1 day ahead. Payment charges for that booking stay at 0.
- **Expectation:** E-01
- **Affects:** the member, staff at the Central desk

### R-06 First release covers only Central and its 6 study rooms
A member can book study rooms at Central. Other branches and the event hall are not offered in this release.
- **Who:** A member
- **Can:** book study rooms at Central only, from its 6 study rooms
- **Example:** A member who holds 0 upcoming room bookings sees 6 study rooms offered at Central and 0 study rooms offered at any other branch. The member books 1 of those 6 rooms for 1 hour, starting 1 day ahead.
- **Expectation:** E-01
- **Affects:** the member, staff at the Central desk, staff at other branches

### R-07 Staff can still book a room for a member
A member may still ask staff. Staff can make that booking for the member, under the same limits.
- **Who:** Staff at the Central desk
- **Can:** book a free Central study room for a member
- **Example:** A member who holds 0 upcoming room bookings asks staff for 1 of Central's 6 study rooms for 1 hour, starting 1 day ahead. Staff complete that booking. The member then holds 1 upcoming room booking.
- **Expectation:** E-01
- **Affects:** staff at the Central desk, the member, other members who may want the same room

### R-08 A member records arrival for their booking
A member can record arrival for a Central study room booking they hold.
- **Who:** A member
- **Can:** record arrival for their Central study room booking
- **Example:** A member holds 1 upcoming booking of 1 of Central's 6 study rooms for 1 hour. At the start of that hour the member records arrival. That booking then has 1 recorded arrival.
- **Expectation:** E-02
- **Affects:** the member, staff at the Central desk

### R-09 A booking with no recorded arrival is counted as an empty room
When a Central booking has no recorded arrival and the room sat empty, that booking counts toward the empty-room measure.
- **Who:** Staff at the Central desk
- **Can:** see that a Central booking had no recorded arrival and an empty room
- **Example:** A member holds 1 booking of 1 of Central's 6 study rooms for 1 hour and records 0 arrivals. After that hour, staff see that booking as 1 booking with no recorded arrival and an empty room.
- **Expectation:** E-02
- **Affects:** staff at the Central desk, the member who booked, other members who may want the room

### R-10 A member can cancel their own booking without staff
A member can cancel a Central study room booking they hold, without asking staff, so the room need not sit reserved.
- **Who:** A member
- **Can:** cancel their own Central study room booking without staff
- **Example:** A member holds 1 upcoming booking of 1 of Central's 6 study rooms for 1 hour, starting 2 days ahead. The member cancels that booking with 0 staff actions. The member then holds 0 upcoming room bookings.
- **Expectation:** E-02
- **Affects:** the member, staff at the Central desk, other members who may want the room

### R-11 After a booking is released, another member can book the room
A reserved room that is no longer held can go to someone else.
- **Who:** A member
- **Can:** book a Central study room whose earlier booking has been cancelled
- **Example:** Member A holds 1 booking of 1 of Central's 6 study rooms for 1 hour, starting 1 day ahead. That booking is cancelled. Member B, who holds 0 upcoming room bookings, then books the same room for the same 1 hour. Member B then holds 1 upcoming room booking.
- **Expectation:** E-02
- **Affects:** the member who books, the member whose booking was cancelled, staff at the Central desk

### R-12 Staff cancel a booking in under a minute
Staff can cancel a study room booking in under a minute.
- **Who:** Staff at the Central desk
- **Can:** cancel a Central study room booking in under 60 seconds
- **Example:** Staff start cancelling 1 Central study room booking. The cancel is done in 45 seconds, which is under 60 seconds. The member who held it then holds 0 upcoming room bookings from that booking.
- **Expectation:** E-03
- **Affects:** staff at the Central desk, the member whose booking is cancelled, other members who may want the room

### R-13 Staff move a booking in under a minute
Staff can move a study room booking in under a minute.
- **Who:** Staff at the Central desk
- **Can:** move a Central study room booking in under 60 seconds
- **Example:** Staff start moving 1 Central study room booking from one of the 6 rooms to another free room in the same 1 hour. The move is done in 50 seconds, which is under 60 seconds. The member still holds 1 upcoming room booking.
- **Expectation:** E-03
- **Affects:** staff at the Central desk, the member whose booking is moved, other members who may want either room

## Risks

### K-01 Members may not confirm arrival
Arrival confirmation is a bet settled by first-month use.
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 Central bookings in the first month have a confirmed arrival.

### K-02 Members may keep using staff
The 70 in 100 share without staff is a bet on member behaviour.
- **Kind:** bet
- **Measure:** Fewer than 70 in 100 Central bookings in those 8 weeks are made without staff.

### K-03 November no-show rate may have moved
The 22 in 100 rate is from the November 2026 desk log. Later logs can be checked now.
- **Kind:** fact

### K-04 Staff timing needs a working path
Cancel or move under a minute can be timed only after that path exists.
- **Kind:** code

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- Other branches stay out, because they need a separate policy review.
- Fines for no-shows stay out, because they need a separate policy review.
