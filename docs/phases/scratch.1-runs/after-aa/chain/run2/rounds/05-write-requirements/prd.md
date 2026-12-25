+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "product"
+++

## Outcome

Members book a study room for a chosen hour without desk staff, and that booking is kept or released so the room is free for someone else.

Within 8 weeks of the first release, count study room bookings made without staff, as a share of all study room bookings. The target is 70%.

Within 8 weeks of the first release, count booked study rooms that sit empty because nobody turned up, as a share of booked rooms. The November 2026 baseline is 22%. The target is under 10%.

Count the time for staff to cancel or move one booking, from the start of that action until the booking record changes. The target is under a minute.

## Requirements

### R-01 A member sees which Central study rooms are free
- **Who:** A member
- **Can:** See which of the 6 study rooms at the Central branch are free for a chosen whole hour, at most 7 days ahead.
- **Example:** On 1 March 2027 a member asks which Central study rooms are free for 1 hour starting 3 March 2027 at 10:00. Room 3 is held for another member in that hour. Pass: the member sees that room 3 is not free and sees each of the other 5 Central study rooms as free or not free for that hour. Fail: the member must ask desk staff, or room 3 is shown as free.
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-02 A member books a free Central study room without staff
- **Who:** A member
- **Can:** Book 1 free study room at the Central branch for 1 or 2 whole hours, starting at most 7 days ahead, when that member holds fewer than 2 upcoming room bookings, with no payment.
- **Example:** On 1 March 2027 a member who holds 0 upcoming room bookings books Central study room 3 for 2 hours starting 3 March 2027 at 10:00. Pass: the booking is held for that member, room 3 is not free for another member from 10:00 to 12:00, and no payment is taken. Fail: desk staff must complete the booking, the room stays free, a payment is taken, or the booking is for 3 hours.
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-03 A member cannot take a booking the limits forbid
- **Who:** A member
- **Can:** Be refused a study room booking that is not 1 or 2 whole hours, starts more than 7 days ahead, is not at the Central branch, would be a third upcoming room booking, or asks for a payment.
- **Example:** On 1 March 2027 a member who already holds 2 upcoming room bookings tries to book Central study room 3 for 1 hour starting 3 March 2027 at 10:00. Pass: the booking is refused and the member still holds 2 upcoming room bookings. Fail: a third upcoming booking is held.
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-04 A member confirms arrival in the allowed window
- **Who:** A member
- **Can:** Confirm arrival for their own study room booking from 10 minutes before the start until 15 minutes after the start.
- **Example:** A member holds Central study room 3 starting 3 March 2027 at 10:00. The member confirms arrival at 09:50. Pass: arrival is confirmed for that booking. Fail: the member cannot confirm at 09:50, or a confirm at 09:49 or at 10:16 is accepted.
- **Expectation:** E-02
- **Affects:** the member, other members, desk staff

### R-05 A confirmed booking is kept for the booked length
- **Who:** A member who confirmed arrival
- **Can:** Keep the study room for the 1 or 2 hours booked, once arrival is confirmed in the allowed window.
- **Example:** A member holds Central study room 3 for 1 hour starting 3 March 2027 at 10:00 and confirms arrival at 09:55. Pass: at 10:20 room 3 is still held for that member and is not free for another member. Fail: the room is released at 10:15 even though arrival was confirmed.
- **Expectation:** E-02
- **Affects:** the member, other members, desk staff

### R-06 A room is released 15 minutes after the start if arrival is not confirmed
- **Who:** A member whose arrival is not confirmed
- **Can:** Hold the study room only until 15 minutes after the booking start; after that the room is free for another member, under the same 1 or 2 whole hour rules.
- **Example:** Member A holds Central study room 3 for 1 hour starting 3 March 2027 at 10:00 and does not confirm arrival. At 10:15 the booking is released. Member B books room 3 for 1 hour starting 3 March 2027 at 11:00. Pass: at 10:16 room 3 is not held for member A, and member B's 11:00 booking is held. Fail: room 3 is still held for member A at 10:16.
- **Expectation:** E-02
- **Affects:** the member, other members, desk staff

### R-07 A member cancels their own booking before the start
- **Who:** A member
- **Can:** Cancel their own study room booking any time before the booking start, so the room is free for another member.
- **Example:** A member holds Central study room 3 starting 3 March 2027 at 10:00 and cancels at 09:00 on 3 March 2027. Pass: the booking is released and another member can book room 3 for 1 hour starting 3 March 2027 at 10:00. Fail: the booking is still held after the cancel, or the member cannot cancel at 09:00.
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-08 Desk staff cancel or move a booking in under a minute
- **Who:** Desk staff
- **Can:** Cancel or move a member's study room booking, so the booking record changes in under 1 minute from the start of that action.
- **Example:** Desk staff start cancelling a member's booking of Central study room 3 for 1 hour starting 3 March 2027 at 10:00. Pass: within 1 minute the booking record shows the booking cancelled, and room 3 is free for another member for that hour. Fail: the record is unchanged after 1 minute, or the member must cancel it.
- **Expectation:** E-03
- **Affects:** desk staff, the member, other members

### R-09 Desk staff move a booking to another free hour
- **Who:** Desk staff
- **Can:** Move a member's study room booking to another free Central study room hour that still meets the 1 or 2 whole hour, 7 day, and 2 upcoming booking limits, so the booking record changes in under 1 minute from the start of that action.
- **Example:** Desk staff start moving a member's booking of Central study room 3 from 10:00 to 14:00 on 3 March 2027, both for 1 hour, when room 3 is free at 14:00. Pass: within 1 minute the booking record shows room 3 held for that member at 14:00 and free at 10:00. Fail: the record is unchanged after 1 minute.
- **Expectation:** E-03
- **Affects:** desk staff, the member, other members

## Risks

### K-01 Two desk staff leave in February
- **Kind:** fact
- **What is uncertain:** Whether the remaining desk can still take bookings that members do not make themselves. A person can check the February rota now.

### K-02 Members will confirm arrival
- **Kind:** bet
- **What is uncertain:** Whether members will confirm that they arrived.
- **Measure:** If fewer than 7 in 10 bookings have a confirmed arrival in the first month, this bet is false.

## Out of scope

- The event hall stays out because booking it needs a separate policy review.
- The other three branches stay out because extending beyond Central needs a separate policy review. The library has four branches. This release is the Central branch only, its 6 study rooms.
- Fines for no-shows stay out because they need a separate policy review.
- Payments for a study room booking stay out. The level is none.
- Member cancellations as a product block stay out. The guardrail is still counted: member cancellations per 100 study room bookings stay under 8 in 100.

## Open questions

### Q-01 When is a room released if the member does not turn up
- **Owner:** Head of library services
- **Options:** (a) 10 minutes after the booking start, if arrival is not confirmed (b) 15 minutes after the booking start, if arrival is not confirmed (c) 30 minutes after the booking start, if arrival is not confirmed (d) The room stays booked for the full booked length
- **Recommendation:** (b) Fifteen minutes frees the room for someone else while still giving a late member a short wait.
- **Answer:** (b). Answered by Head of library services on 2026-12-25.

### Q-02 By when must a member confirm arrival
- **Owner:** Head of library services
- **Options:** (a) From 10 minutes before the start until the no-show release time (b) From the booking start until the no-show release time (c) Any time on the day of the booking (d) Staff confirm arrival; the member does not
- **Recommendation:** (a) A short window around the start matches the bet that members will confirm they arrived.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-03 Until when may a member cancel their own booking
- **Owner:** Head of library services
- **Options:** (a) Any time before the booking start (b) Up to 1 hour before the booking start (c) Up to 1 day before the booking start
- **Recommendation:** (a) The booking must be kept or released so the room is free for someone else, and the brief already counts member cancellations.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.
