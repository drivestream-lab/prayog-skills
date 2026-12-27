+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members get a Central study room without going through staff, booked rooms are used, and staff can still cancel or move a booking. The first release is Central only, its 6 study rooms. Measures that need a date are read over 8 weeks from launch. A limit on how long one staff action takes needs no date.

EXP-01: Count of Central study room bookings made without staff, as a share of all Central study room bookings. Target: 70%. Counted from the booking record: a booking is without staff when the member made it. The share moves when a member books a room without asking staff.

EXP-02: Count of booked Central study rooms that sit empty because nobody turned up, as a share of booked Central study rooms. Target: under 10%. The November 2026 desk log put this at 22%. Counted from the booking record and the arrival record: a booked room sits empty because nobody turned up when the start time passed, the member did not cancel before start, and no arrival was confirmed. The share moves when a member confirms arrival or cancels before start.

EXP-03: Time for staff to cancel or move a booking. Target: under a minute. Counted from the staff action record: the time from staff opening that booking to the booking being cancelled or moved. The time moves when staff can find the booking and finish the change in one action.

LIM-01: Member cancellations stay under 8 in 100 bookings. Counted from the cancellation record: a member cancellation is a cancel the member makes. A staff cancel, a staff move, and a release for no arrival are not member cancellations.

LIM-02: The work takes no payments. Counted from the booking record: a booking that takes a payment fails this limit.

LIM-03: A booking is 1 or 2 hours. Study rooms are booked in whole hours (CHC-01). Held by RUL-02.

LIM-04: A booking is at most 7 days ahead. Held by RUL-03.

LIM-05: A member may hold at most 2 upcoming room bookings (FCT-02). Held by RUL-04.

LIM-06: Central is open to members Monday to Saturday, 09:00 to 18:00 (FCT-03). Bookings stay inside those hours. Held by RUL-05.

LIM-07: The first release is the Central branch only, its 6 study rooms. Held by RUL-01.

## Rules

### RUL-01 The first release covers only the 6 Central study rooms
- **Source:** brief

### RUL-02 A booking is 1 or 2 whole hours and starts on the hour
- **Source:** brief

### RUL-03 A booking is at most 7 days ahead
- **Source:** brief

### RUL-04 A member may hold at most 2 upcoming room bookings
- **Source:** context

### RUL-05 A booking stays inside Monday to Saturday, 09:00 to 18:00, and Central is closed on Sunday
- **Source:** context

### RUL-06 No booking takes a payment
- **Source:** brief

### RUL-07 Only a library member may hold a study room booking
- **Source:** proposed

### RUL-08 One room holds one booking at a time
- **Source:** proposed

### RUL-09 A member may not hold two bookings whose times overlap
- **Source:** proposed

### RUL-10 An upcoming booking is one that is not cancelled, not released, and whose end time has not passed
- **Source:** proposed

### RUL-11 A booking made by staff for a member still keeps every limit that binds that member
- **Source:** proposed

### RUL-12 A member may cancel their own booking until it starts
- **Source:** proposed

### RUL-13 The member who holds a booking confirms arrival only when they are in the room, from 15 minutes before start until 15 minutes after start
- **Source:** proposed

### RUL-14 Staff may confirm arrival when that member is in the room
- **Source:** proposed

### RUL-15 If arrival is not confirmed by 15 minutes after start, the booking ends and the room is free from the next whole hour
- **Source:** proposed

### RUL-16 A staff move keeps the same member and must still keep RUL-01 to RUL-11
- **Source:** proposed

### RUL-17 A refused action changes nothing, and the person is told why
- **Source:** proposed

### RUL-18 A member sees whether a room is free, and does not see who booked it
- **Source:** OPQ-01

### RUL-19 Staff see the member who holds a booking they may cancel or move
- **Source:** OPQ-01

## Requirements

### REQ-01 A member sees which Central study rooms are free
- **Who:** A library member
- **Can:** See, without asking staff, which of the 6 Central study rooms are free in each whole hour of a day that RUL-03 and RUL-05 allow.
- **Example:** On Monday at 10:00 a member looks at Tuesday. Room 2 is booked 11:00 to 12:00. The member sees Room 2 as taken at 11:00 and free at 12:00, and does not see who booked it. Pass if both hours show that way. Fail if either hour is wrong, the member sees the other member's name, or staff must be asked.
- **Otherwise:** If the member asks for Sunday, or for a day more than 7 days ahead, they see no free hours for that day.
- **Expectation:** EXP-01
- **Affects:** the member, other members, staff

### REQ-02 A member books a free Central study room without staff
- **Who:** A library member
- **Can:** Book one free Central study room for 1 or 2 hours without staff, when RUL-01 to RUL-11 hold.
- **Example:** A member with 0 upcoming bookings books Room 3 on Wednesday at 14:00 for 2 hours. Pass if Room 3 is then held for that member from 14:00 to 16:00 and no payment is taken. Fail if the room is not held, staff had to make the booking, or a payment is taken.
- **Otherwise:** If Room 3 is already booked at 14:00, or the member already holds 2 upcoming bookings, or the 2 hours would run past 18:00, nothing is booked.
- **Expectation:** EXP-01
- **Affects:** the member, other members, staff

### REQ-03 A member sees their own upcoming bookings
- **Who:** A library member
- **Can:** See each upcoming booking they hold: room, day, start, length, and whether arrival is still to be confirmed.
- **Example:** A member who holds 1 booking, Room 1 on Friday at 09:00 for 1 hour, sees that 1 booking and does not see another member's booking of Room 2. Pass if only their own booking is shown. Fail if Room 2's booking is shown or their own booking is missing.
- **Otherwise:** If the member holds 0 upcoming bookings, they are told they have none.
- **Expectation:** EXP-01
- **Affects:** the member, staff

### REQ-04 A member cancels their own booking before it starts
- **Who:** A library member
- **Can:** Cancel their own upcoming booking until it starts, so the room is free for that time.
- **Example:** At 12:00 a member cancels their booking of Room 4 on Thursday at 15:00 for 1 hour. Pass if Room 4 is free at 15:00 and a second member can book it. Fail if Room 4 stays held.
- **Otherwise:** If the booking has already started, the cancel is refused and the booking stays as it was.
- **Expectation:** EXP-02
- **Affects:** the member, other members, staff

### REQ-05 A member confirms arrival for their booking
- **Who:** A library member who holds the booking
- **Can:** Confirm arrival when they are in the room, in the window RUL-13 names, so the room stays held for the rest of the booking.
- **Example:** A member with Room 5 booked at 10:00 for 1 hour is in the room and confirms arrival at 10:10. Pass if Room 5 stays held until 11:00 and is not offered to others at 10:10. Fail if the room is released, or if the confirm is accepted while the member is not in the room.
- **Otherwise:** If the member is not in the room, they cannot confirm and the booking stays unconfirmed. If 15 minutes after start have passed with no confirmation, the member cannot confirm and the booking has ended under RUL-15.
- **Expectation:** EXP-02
- **Affects:** the member, other members, staff

### REQ-06 Staff confirm arrival when the member is in the room
- **Who:** Desk staff
- **Can:** Confirm arrival for a booking when that member is in the room, in the same window as RUL-13.
- **Example:** The member who holds Room 5 at 10:00 for 1 hour is in the room at 10:12 and has not confirmed. Staff confirm arrival. Pass if Room 5 stays held until 11:00. Fail if the room is released at 10:15.
- **Otherwise:** If the member is not in the room, staff cannot confirm arrival and the booking stays unconfirmed.
- **Expectation:** EXP-02
- **Affects:** the member, other members, staff

### REQ-07 A room with no confirmed arrival is released
- **Who:** Desk staff
- **Can:** Treat a Central study room as free from the next whole hour when arrival was not confirmed by 15 minutes after start, and a member can then book that free hour.
- **Example:** Room 6 is booked 13:00 to 15:00. At 13:15 no arrival is confirmed. Pass if at 14:00 a second member can book Room 6 for 1 hour. Fail if Room 6 stays held until 15:00.
- **Otherwise:** If arrival was confirmed by 13:15, Room 6 stays held until 15:00 and the second member cannot book 14:00.
- **Expectation:** EXP-02
- **Affects:** the member who held the booking, other members, staff

### REQ-08 Staff book a Central study room for a member
- **Who:** Desk staff
- **Can:** Book one free Central study room for a named member, when RUL-01 to RUL-11 hold.
- **Example:** A member with 1 upcoming booking asks staff for Room 1 on Tuesday at 16:00 for 1 hour. Pass if that booking is held for that member and the member now holds 2 upcoming bookings. Fail if the booking is refused while the limits still allow it.
- **Otherwise:** If the member already holds 2 upcoming bookings, nothing is booked.
- **Expectation:** EXP-01
- **Affects:** the member, other members, staff

### REQ-09 Staff see the bookings for a day
- **Who:** Desk staff
- **Can:** See each Central study room booking for a day: room, start, length, the member who holds it, and whether arrival is confirmed.
- **Example:** On a day with 4 bookings, staff open that day and see all 4, each with the member name. Pass if all 4 are shown with names in under a minute. Fail if a booking is missing or a name is missing.
- **Otherwise:** If the day has 0 bookings, staff are told there are none.
- **Expectation:** EXP-03
- **Affects:** staff, the members who hold those bookings

### REQ-10 Staff cancel a booking in under a minute
- **Who:** Desk staff
- **Can:** Cancel a Central study room booking so the room is free for that time.
- **Example:** Staff cancel the booking of Room 2 on Monday at 11:00 for 1 hour. Pass if the cancel is done in under 1 minute and Room 2 is then free at 11:00. Fail if it takes a minute or more, or the room stays held.
- **Otherwise:** If that booking is already cancelled, nothing changes.
- **Expectation:** EXP-03
- **Affects:** staff, the member who held the booking, other members

### REQ-11 Staff move a booking in under a minute
- **Who:** Desk staff
- **Can:** Move a Central study room booking to another free room or time that RUL-16 allows, for the same member.
- **Example:** Staff move a member's booking of Room 2 on Monday 11:00 for 1 hour to Room 3 on Monday 12:00 for 1 hour. Pass if the move is done in under 1 minute, Room 2 is free at 11:00, and Room 3 is held for that member at 12:00. Fail if it takes a minute or more, or either room is wrong.
- **Otherwise:** If Room 3 is already booked at 12:00, the move is refused and the original booking stays as it was.
- **Expectation:** EXP-03
- **Affects:** staff, the member who holds the booking, other members

## Risks

### RSK-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### RSK-02 Two desk staff leave in February
- **Kind:** fact

### RSK-03 Member cancellations may rise once members can cancel without staff
- **Kind:** bet
- **Measure:** If member cancellations are 8 or more in 100 bookings over the 8 weeks from launch, this bet is false.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches (FCT-01: the library has four branches), because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Bookings of rooms other than the 6 Central study rooms in this first release.

## Open questions

### OPQ-01 Who may see which member holds a booking
- **Owner:** sponsor
- **Kind:** personal-data
- **Options:** (a) Staff see the member name on a booking they may cancel or move. Members see only whether a room is free, not who booked it. (b) Staff see room, time and length, and not the member name. Members see only whether a room is free. (c) Members and staff both see who booked each room.
- **Weighing:** (a) Gain: staff can cancel or move the right booking in under a minute, and members do not see another member's name. Cost: staff see a member's booking. Example: staff open Monday, see that Room 2 at 11:00 is held by the member who booked it, and cancel it. (b) Gain: staff do not see the member name. Cost: staff may cancel the wrong booking or take longer than a minute to be sure. Example: two members ask about Monday 11:00 and staff cannot tell which booking is which from the day view. (c) Gain: anyone can see who holds a room. Cost: every member sees other members' bookings. Example: a member looking at Tuesday sees the name of the member who booked Room 2 at 11:00.
- **Recommendation:** (a) Staff see the member name on a booking they may cancel or move. Members see only whether a room is free, not who booked it.
- **Answer:** (a) Staff see the member name on a booking they may cancel or move. Members see only whether a room is free, not who booked it.
- **Source:** recommendation
- **Decided by:** agent
- **Status:** assumed
