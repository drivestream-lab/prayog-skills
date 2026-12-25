+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Most Central branch study room bookings are made without staff. Measure: share of Central branch study room bookings made without staff, counted from booking records over the 8 weeks after launch. Target: 70%.

Fewer booked Central branch rooms sit empty. Measure: share of booked Central branch study rooms that sit empty because nobody turned up, counted from the desk log over the 8 weeks after launch. Target: under 10%. The November 2026 desk log gives 22% with no branch named, so that figure is not used as a Central baseline.

Staff can still cancel or move a booking quickly. Measure: time for a staff member to cancel or move a booking, counted in a timed trial. Target: under a minute.

## Requirements

### R-01 A member books a Central study room without staff
- **Who:** A member
- **Can:** Book 1 of the 6 Central branch study rooms without asking staff, for 1 or 2 whole hours, starting at most 7 days ahead, while holding at most 2 upcoming room bookings, with 0 payments taken.
- **Example:** A member who holds 0 upcoming room bookings books 1 Central study room for 2 whole hours starting 3 days ahead, and pays 0. Pass if the booking is held and no staff member takes part. Fail if staff must complete it, if a 3 hour booking is accepted, if a booking 8 days ahead is accepted, if a third upcoming booking is accepted, or if any payment is taken.
- **Expectation:** E-01
- **Affects:** The member, staff, other members

### R-02 A member cancels their own upcoming booking
- **Who:** A member
- **Can:** Cancel 1 upcoming Central study room booking they hold, without asking staff, so that the room can be booked again.
- **Example:** A member who holds 1 upcoming booking cancels it. Pass if that booking is no longer held, the member then holds 0 upcoming bookings, and another member can book that room. Fail if the booking stays held or staff must cancel it.
- **Expectation:** E-01
- **Affects:** The member, staff, other members

### R-03 A member confirms arrival for a booking they hold
- **Who:** A member
- **Can:** Confirm arrival for 1 Central study room booking they hold, so that a booked room is not treated as empty when the member turned up.
- **Example:** A member holds 1 booking that starts at 10:00 and confirms arrival at 10:05. Pass if that booking is recorded as arrived. Fail if the member cannot confirm, or if the booking is still treated as a no-show after they confirmed.
- **Expectation:** E-02
- **Affects:** The member, staff, other members

### R-04 Staff cancel a booking
- **Who:** A staff member
- **Can:** Cancel 1 Central study room booking in under 1 minute, so that the room can be booked again.
- **Example:** In a timed trial, a staff member cancels 1 booking. Pass if the booking is no longer held and the trial takes under 1 minute. Fail if the booking stays held or the trial takes 1 minute or more.
- **Expectation:** E-03
- **Affects:** The member, staff, other members

### R-05 Staff move a booking
- **Who:** A staff member
- **Can:** Move 1 Central study room booking to another free time of 1 or 2 whole hours, starting at most 7 days ahead, in under 1 minute.
- **Example:** In a timed trial, a staff member moves 1 booking from a 1 hour slot to another free 1 hour slot 2 days ahead. Pass if the old time is free, the new time is held, and the trial takes under 1 minute. Fail if either time is wrong or the trial takes 1 minute or more.
- **Expectation:** E-03
- **Affects:** The member, staff, other members

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** Share of members who confirm arrival in the first month. The bet is false if that share is fewer than 7 in 10.

### K-02 Two desk staff leave in February
- **Kind:** fact
- **Check:** Ask the Head of library services whether two desk staff still leave in February.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Study rooms at branches other than Central in this first release, which covers Central and its 6 study rooms only.
