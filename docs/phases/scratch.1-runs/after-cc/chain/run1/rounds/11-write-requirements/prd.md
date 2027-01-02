+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

A member who needs a study room can book one at the Central branch without asking staff.

- Share of study room bookings made without staff, counted over the 8 weeks after launch from the booking record of every study room booking at the Central branch. Target: 70%. What moves this number: a member can see free rooms and book without staff, and staff can still make a booking when a member asks.
- No-show rate of booked study rooms, counted over the 8 weeks after launch from that same booking record. Target: under 10%, from 22%. What moves this number: a member who booked confirms arrival at the room within 10 minutes after the start time, or the booking is a no-show and the room is free; a member can cancel or move their own booking before the start time.
- Time for a staff member to cancel or move a booking, counted from the staff time record. Target: under 1 minute. What moves this number: a staff member can cancel a booking, or move a booking that has not started, in one action, without remaking the booking.

This item stays at the 6 study rooms at the Central branch. A booking lasts 1 or 2 hours, starts on the hour, and starts at most 7 days ahead. No payments are taken. A member holds at most 2 upcoming room bookings, counted from the booking record. A booking counts as upcoming from when it is made until its start time; after the start, or if it is cancelled or a no-show, it does not count. Member cancellations stay under 8 in 100 bookings, counted from the booking record. A member cancellation is a cancel by the member who holds the booking. A move, a staff cancel, and a no-show are not member cancellations.

## Requirements

### R-01 A member sees which study rooms are free or booked
- **Who:** A member
- **Can:** See, for each of the 6 study rooms at the Central branch, whether it is free or booked, on a day the branch is open, without seeing which member holds a booking.
- **Example:** On a day the Central branch is open, study room 2 is booked from 10:00 for 2 hours. A member who did not make that booking sees study room 2 as booked for those 2 hours, sees the other 5 rooms, and does not see the name of the member who booked.
- **Otherwise:** If the Central branch is closed that day, the member sees that no study room can be booked that day. If the person is not a member, they see that they cannot view study room bookings. If 2 members look at the same time, each sees the same free and booked rooms.
- **Expectation:** E-01
- **Affects:** the member looking, the member who holds a booking, staff

### R-02 A member books a study room without staff
- **Who:** A member
- **Can:** Book 1 of the 6 study rooms at the Central branch, choosing the room, the date, the start time on the hour, and a length of 1 or 2 whole hours, without asking staff, when the start is still ahead, the start is on a day the branch is open, the booked hours fall inside that day's opening hours, the start is at most 7 days ahead, the room is free for those hours, and the member holds fewer than 2 upcoming room bookings. No payment is taken.
- **Example:** A member who holds 0 upcoming room bookings books study room 3 at the Central branch for 2 hours starting at 14:00, 3 days ahead, on a day the branch is open. The booking is made, no staff member takes part, no payment is taken, and the member then holds 1 upcoming room booking.
- **Otherwise:** If the person is not a member, they see that they cannot book a study room and the booking is not made. If the room is already booked for any of those hours, the member sees that the room is not free and the booking is not made. If the length is not 1 or 2 hours, or the start is not on the hour, or the start is not still ahead, or the start is more than 7 days ahead, or the hours fall outside opening hours, or the branch is closed that day, the member sees that the booking cannot be made and why. If the member already holds 2 upcoming room bookings, the member sees that they cannot hold another and the booking is not made. If 2 members book the same room for the same hours at the same time, 1 booking is made and the other member sees that the room is not free. If the member tries to book a room at another branch, or the event hall, the member sees that this booking is not offered.
- **Expectation:** E-01
- **Affects:** the member booking, other members who want that room, staff

### R-03 Staff can still make a study room booking for a member
- **Who:** A staff member
- **Can:** Make a study room booking for a member at the Central branch when the member asks, under the same limits as a booking the member makes: 1 of the 6 rooms, a start on the hour, 1 or 2 whole hours, a start that is still ahead, a day the branch is open, hours inside opening hours, at most 7 days ahead, the room free, the member holding fewer than 2 upcoming room bookings, and no payment taken.
- **Example:** A member who holds 1 upcoming room booking asks staff to book study room 1 for 1 hour starting at 11:00 tomorrow. A staff member makes that booking. The booking record shows that staff made it, and the member then holds 2 upcoming room bookings.
- **Otherwise:** If the member did not ask for the booking, staff see that they cannot make it and no booking is made. If a person who is not staff tries to make a booking for a member, they see that they cannot. If the room is not free, or a limit is not met, staff see that the booking cannot be made and why, and the member is told the same. If the start is not still ahead, or the start is not on the hour, staff see that the booking cannot be made and why. If the member already holds 2 upcoming room bookings, staff see that the member cannot hold another. If 2 staff members book the same room for the same hours at the same time, 1 booking is made and the other staff member sees that the room is not free.
- **Expectation:** E-01
- **Affects:** staff, the member, other members who want that room

### R-04 The member who booked and staff can see who holds a booking
- **Who:** The member who holds a booking, and a staff member
- **Can:** The member who holds a booking can see that booking: the room, the date, the start, the length, and whether arrival is confirmed. A staff member can see which member holds each study room booking at the Central branch, and whether arrival is confirmed or the booking is a no-show. Any other member cannot see which member holds a booking.
- **Example:** Member A holds a booking of study room 2 for 1 hour starting at 09:00. Member A sees that booking. A staff member sees that Member A holds it. Member B sees that study room 2 is booked at 09:00 for 1 hour and does not see that Member A holds it.
- **Otherwise:** If the booking has been cancelled, Member A sees that it is cancelled. If Member B asks who holds the booking, Member B sees that this is not shown. If the booking is a no-show, Member A sees that it is a no-show and that they no longer hold the room. If the booking has been moved, Member A and staff see the room, date, start and length as they now stand.
- **Expectation:** E-01
- **Affects:** the member who booked, other members, staff

### R-05 A member cancels their own booking before the start time
- **Who:** A member
- **Can:** Cancel their own study room booking at any time before the start time. After the start time they cannot cancel. A cancel frees the room for those hours. The cancel counts as 1 member cancellation.
- **Example:** A member holds 1 upcoming booking that starts in 5 hours. The member cancels it. The booking is cancelled, the room is free for those hours, the member then holds 0 upcoming room bookings, and the booking record counts 1 member cancellation.
- **Otherwise:** If the start time has passed, the member sees that they cannot cancel and the booking stays as it is. If the booking is already cancelled, the member sees that it is already cancelled. If the member tries to cancel another member's booking, they see that they cannot. If staff cancel the same booking at the same time, the booking is cancelled once and the member sees that it is cancelled.
- **Expectation:** E-02
- **Affects:** the member, other members who want that room, staff

### R-06 A member confirms arrival at the room
- **Who:** A member who holds a study room booking
- **Can:** Confirm arrival at the room from the start time until 10 minutes after the start time.
- **Example:** A member holds a booking that starts at 16:00. At 16:07 the member is at the room and confirms arrival. The booking shows arrival confirmed, and it is not a no-show.
- **Otherwise:** If the member tries to confirm before the start time, they see that they cannot confirm yet. If more than 10 minutes have passed since the start time, they see that the booking is a no-show and they cannot confirm. If they try to confirm when they are not at the room, they see that arrival is confirmed at the room. If they confirm a second time, the booking stays arrival confirmed. If another member tries to confirm this booking, they see that they cannot. If a staff member tries to confirm arrival for the member, staff see that the member confirms arrival at the room.
- **Expectation:** E-02
- **Affects:** the member who booked, staff, other members who want that room

### R-07 A booking with no arrival confirmation is a no-show and the room is free
- **Who:** A member who holds a study room booking, and any other member
- **Can:** The member who booked sees that the booking is a no-show if they have not confirmed arrival by 10 minutes after the start time, and that they no longer hold the room. As soon as the booking is a no-show, the room is free and the booking no longer counts as upcoming. Another member can then book that room under the same limits as any other booking, for 1 or 2 hours that start on the hour and still fit in the time that is free.
- **Example:** A member holds a 2 hour booking of study room 4 starting at 13:00 and does not confirm arrival. At 13:10 the booking is a no-show and study room 4 is free. At 13:11 another member who holds 0 upcoming room bookings books study room 4 for 1 hour starting at 14:00. That booking is made.
- **Otherwise:** If the member confirmed arrival by 10 minutes after the start time, the booking is not a no-show and the room stays held for the booked hours. If fewer than 1 hour remains after the no-show, or the next start on the hour does not leave 1 whole hour, another member sees that a 1 hour booking cannot be made in the remaining time. If 2 members book the freed room for the same hours at the same time, 1 booking is made and the other member sees that the room is not free. Staff do not need to free the room by hand.
- **Expectation:** E-02
- **Affects:** the member who booked, other members who want that room, staff

### R-08 Staff cancel a booking
- **Who:** A staff member
- **Can:** Cancel a study room booking at the Central branch that is not already cancelled and has not ended. The member who held it sees that it is cancelled, and the room is free for those hours. A staff cancel is not a member cancellation.
- **Example:** A staff member cancels a member's booking of study room 4 that starts in 2 hours. The booking is cancelled, the room is free, the member sees that the booking is cancelled, the cancel takes under 1 minute, and the booking record does not count a member cancellation.
- **Otherwise:** If a person who is not staff tries to cancel a booking as staff, they see that they cannot. If the booking is already cancelled, staff see that it is already cancelled. If the booking has ended, staff see that it cannot be cancelled. If 2 staff members cancel the same booking at the same time, it is cancelled once. If there is no such booking, staff see that there is no such booking. If the member tries to cancel after the start time, the member still cannot; only staff can cancel then.
- **Expectation:** E-03
- **Affects:** staff, the member who held the booking, other members who want that room

### R-09 Staff move a booking
- **Who:** A staff member
- **Can:** Move a study room booking that has not started by changing the room, the date, the start time on the hour, or the length of 1 or 2 hours, within the same limits as a new booking. A move does not add a booking, so the cap of 2 upcoming room bookings does not block it. A move is not a member cancellation.
- **Example:** A staff member moves a booking from study room 1 at 10:00 for 1 hour to study room 5 at 15:00 for 2 hours, 2 days ahead, on a day the branch is open. The member sees the new room, time and length. Study room 1 is free at 10:00. The move takes under 1 minute.
- **Otherwise:** If a person who is not staff tries to move a booking, they see that they cannot. If the booking is cancelled or is a no-show, staff see that it cannot be moved. If the new room or hours are not free, or a limit is not met, or the new start is not on the hour, staff see that the move cannot be made and why, and the booking stays as it was. If the booking has already started, staff see that it cannot be moved. If 2 staff members move the same booking at the same time, 1 move is kept and the other staff member sees the booking as it now stands. If the target hours are held by another member, staff see that the room is not free and that other member keeps their booking.
- **Expectation:** E-03
- **Affects:** staff, the member who holds the booking, other members who want the old or the new room and hours

### R-10 A member moves their own booking before the start time
- **Who:** A member who holds a study room booking
- **Can:** Move their own booking that has not started by changing the room, the date, the start time on the hour, or the length of 1 or 2 hours, within the same limits as a new booking, without asking staff. A move does not add a booking, so the cap of 2 upcoming room bookings does not block it. A move is not a member cancellation. Staff may still move the booking.
- **Example:** A member holds 1 upcoming booking of study room 1 at 10:00 for 1 hour, 2 days ahead. The member moves it to study room 5 at 15:00 for 2 hours, still 2 days ahead, on a day the branch is open. The member sees the new room, time and length. Study room 1 is free at 10:00. The member still holds 1 upcoming room booking, and the booking record does not count a member cancellation.
- **Otherwise:** If the start time has passed, the member sees that they cannot move the booking and it stays as it is. If the booking is cancelled or is a no-show, the member sees that it cannot be moved. If the member tries to move another member's booking, they see that they cannot. If the new room or hours are not free, or a limit is not met, or the new start is not on the hour, the member sees that the move cannot be made and why, and the booking stays as it was. If staff move the same booking at the same time, 1 move is kept and the member sees the booking as it now stands. If the target hours are held by another member, the member sees that the room is not free and that other member keeps their booking.
- **Expectation:** E-01
- **Affects:** the member who holds the booking, staff, other members who want the old or the new room and hours

### R-11 When the booked hours end, the room is free
- **Who:** The member who holds a study room booking, and any other member
- **Can:** When a booking's hours end, the member who held it no longer holds the room, and the room is free. Another member can then book that room under the same limits as any other booking.
- **Example:** A member holds a booking of study room 2 from 10:00 for 2 hours and confirmed arrival. At 12:00 the booking ends, study room 2 is free, and another member who holds 0 upcoming room bookings books study room 2 for 1 hour starting at 12:00. That booking is made.
- **Otherwise:** If arrival was confirmed, the room stays held until the booked hours end. If the booking was cancelled or is a no-show, the room is already free under those rules. If fewer than 1 hour remains in the day after the booking ends, another member sees that a 1 hour booking cannot be made. Staff do not need to free the room by hand.
- **Expectation:** E-01
- **Affects:** the member who held the booking, other members who want that room, staff

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** After launch, a member who booked a study room confirms arrival for that booking. Count the share of members with a study room booking in the first month after launch who confirm arrival for that booking, from the booking record. The bet is false if fewer than 7 in 10 of those members confirm.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Payments of any kind.

## Open questions

### Q-01 How a member confirms arrival, and when a booking is a no-show
- **Owner:** Head of library services
- **Options:** (a) The member confirms arrival at the desk at or before the start time. If they have not confirmed by the start time, the booking is a no-show. (b) The member confirms arrival at the room within 10 minutes after the start time. If they have not confirmed by then, the booking is a no-show. (c) Staff mark the member as arrived when the member comes to the desk. If staff have not marked arrival by 10 minutes after the start time, the booking is a no-show. (d) A booking is a no-show only if the member never uses the room during the booked hours. Arrival confirmation is a separate act the member does at the room when they arrive.
- **Recommendation:** (b) The member confirms at the room, so arrival does not send them back to the desk. A short window after the start still lets a late arriver confirm before the booking is a no-show.
- **Answer:** (b). Answered by Head of library services on 2026-12-25.

### Q-02 What happens to the room after a no-show
- **Owner:** Head of library services
- **Options:** (a) The room stays held until the booked end time. Nobody else can take it. (b) As soon as the booking is a no-show, the room is free and another member can book the remaining time. (c) Staff free the room by hand after a no-show, as they do today. (d) Staff may free the room after a no-show; if they have not done so within 15 minutes, the room is then free.
- **Recommendation:** (b) The problem is booked rooms sitting empty, and staff now spend time releasing rooms by hand. Freeing the room at no-show lets another member use it and takes that release off the desk.
- **Answer:** (b). Answered by Head of library services on 2026-12-25.

### Q-03 Whether a member can cancel their own booking, and until when
- **Owner:** Head of library services
- **Options:** (a) A member can cancel their own booking at any time before the start time. After the start time they cannot cancel. (b) A member can cancel their own booking until 1 hour before the start time. (c) Only staff can cancel a booking. A member asks staff to cancel. (d) A member can cancel their own booking at any time, including after the start time, which frees the rest of the slot.
- **Recommendation:** (a) A member who can book without staff can also undo that booking before it starts. A cancel after the start would hide a no-show.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-04 Which record counts each live measure and counted limit
- **Owner:** Head of library services
- **Options:** (a) A booking record of every study room booking at the Central branch: who booked, whether staff made it, start, length, cancel, arrival confirmation, and no-show. (b) The desk log used in November 2026. (c) A staff tally kept at the end of each day. (d) Two records: the booking record for bookings, cancellations, arrival and no-shows, and a staff time record for how long a cancel or move takes.
- **Recommendation:** (d) The share booked without staff, the no-show rate, member cancellations, and the cap on upcoming bookings are counts of bookings. Staff time to cancel or move is a time. The desk log cannot see a booking made without staff.
- **Answer:** (d). Answered by Head of library services on 2026-12-25.

### Q-05 On which days and in which hours a study room can be booked
- **Owner:** Head of library services
- **Options:** (a) On any day the Central branch is open, for whole hours that fall inside opening hours, starting at most 7 days ahead. (b) Every day of the week, from 08:00 to 20:00, in whole hours. (c) Monday to Friday only, during opening hours. (d) The same hours in which staff now take study room bookings at the desk.
- **Recommendation:** (a) A member cannot use a room when the branch is closed. The brief already limits a booking to 1 or 2 whole hours and to at most 7 days ahead.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-06 Whether the member chooses a specific room
- **Owner:** Head of library services
- **Options:** (a) The member chooses one of the 6 study rooms at the Central branch. (b) The member chooses a time and a length; a free room of the 6 is assigned. (c) The member chooses a time and a length and may name a preferred room; if that room is taken, another free room is assigned. (d) Staff assign the room after the member books a time.
- **Recommendation:** (a) A member who books without staff can see and choose the room, the same choice they now ask staff to make.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-07 What staff may change when they move a booking
- **Owner:** Head of library services
- **Options:** (a) Staff may change the room, the date, the start time, and the length of 1 or 2 hours, within the same limits as a new booking. (b) Staff may change only the date and the start time. (c) Staff may change only the room. (d) Staff cancel the booking and make a new one; there is no separate move.
- **Recommendation:** (a) The brief asks that staff can move a booking in under 1 minute. A move that cannot change room, time, or length would send staff back to cancel and book again.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-08 Who can see that a room is booked, and who can see which member booked it
- **Owner:** Head of library services
- **Options:** (a) Any member can see which rooms are free or booked. Only the member who booked and staff can see which member holds a booking. (b) Any member can see which rooms are free or booked and which member holds each booking. (c) Only staff can see bookings. A member sees only their own bookings. (d) Any member can see which rooms are free or booked. Only staff can see which member holds a booking.
- **Recommendation:** (a) A member needs to see free rooms to book without staff. The name of the member who booked is needed by that member and by staff, not by every other member.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-09 What is meant to bring the no-show rate from 22% to under 10%
- **Owner:** Head of library services
- **Options:** (a) Members book for themselves, so they are more likely to turn up. Arrival confirmation is counted and does not change the booking. (b) A member who does not confirm arrival loses the booking, and that is expected to make more members turn up or cancel before the start. (c) Members are reminded before the booking. Arrival confirmation is counted separately. (d) The under 10% target stands only if the arrival-confirmation bet in the brief holds. No other action is in this item.
- **Recommendation:** (b) The brief already bets that members will confirm arrival. Tying the room to that confirmation gives a member a reason to confirm or to cancel in time, which can cut both empty rooms and no-shows.
- **Answer:** (b). Answered by Head of library services on 2026-12-25.

### Q-10 When a booking stops counting as upcoming
- **Owner:** Head of library services
- **Options:** (a) A booking counts as upcoming from when it is made until its start time. After the start, or if it is cancelled or a no-show, it does not count. (b) A booking counts as upcoming until it ends, is cancelled, or is a no-show. A booking that has started and is still in progress still counts. (c) A booking counts as upcoming until it is cancelled. A booking that has started, been confirmed, ended, or become a no-show still counts until it is cancelled. (d) A booking counts as upcoming until the member confirms arrival. After arrival is confirmed it no longer counts, even before the booked hours end.
- **Recommendation:** (a) The cap is on upcoming bookings. Once the start has passed, the member is using the room or has lost it. Counting that booking against the cap would block a later booking the member can still use. A cancel already drops the count.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-11 Whether a member may move their own booking
- **Owner:** Head of library services
- **Options:** (a) The member who holds a booking that has not started may move it, under the same limits as a new booking. Staff may still move it. (b) Only staff may move a booking. A member who wants a change cancels and books again. (c) The member may change only the start time or the length, not the room. Staff may change the room, the date, the start time and the length. (d) The member may move the booking until 1 hour before the start time. After that only staff may move it.
- **Recommendation:** (a) A member who can book without staff can also change that booking before it starts. If the member must cancel and book again, each change counts as a member cancellation, and the brief keeps those under 8 in 100 bookings.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-12 Whether a booking must start on the hour
- **Owner:** Head of library services
- **Options:** (a) A booking starts on the hour. 10:00 is allowed; 10:30 is not. (b) A booking may start at any minute. 10:30 for 1 hour is allowed. (c) A booking starts on the hour or the half hour. (d) A booking starts at the same times staff now offer at the desk.
- **Recommendation:** (a) A booking lasts 1 or 2 whole hours. Hour starts keep one booking from leaving a leftover gap that is too short to book. The programme already says study rooms are booked in whole hours.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.
