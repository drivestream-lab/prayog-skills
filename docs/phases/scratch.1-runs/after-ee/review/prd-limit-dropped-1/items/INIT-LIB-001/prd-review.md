+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Cancellation limit dropped
- **Attribute:** PRD-J10
- **Weight:** must fix
- **Status:** open
- **Quote:** The cancellation share moves when a member cancels a booking.
- **Why:** The brief limit L-01 says member cancellations stay under 8 in 100 bookings. No requirement holds that limit, and the Outcome does not say how the cancellation share is counted or that it must stay under 8 in 100. A later lane could ship self-booking with no cancellation guardrail, so the brief's limit would be missed.

### F-02 Cancellation share has no record
- **Attribute:** PRD-J11
- **Weight:** must fix
- **Status:** open
- **Quote:** The cancellation share moves when a member cancels a booking.
- **Why:** The Outcome names the cancellation share as a number that moves, but it does not say what record that share is counted from once the item is live. The 70% share and the no-show rate are counted from the booking records; the cancellation share is not given a record.

### F-03 Booking length and horizon have no otherwise
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Status:** open
- **Quote:** When the start is not on the hour, the member is told a booking starts on the hour.
- **Why:** R-01 says B-02 holds, so a booking is 1 or 2 whole hours and at most 7 days ahead. Otherwise says what the member sees when the start is not on the hour, but not when the length is not 1 or 2 hours, or when the start is more than 7 days ahead. The next person could refuse those bookings, accept them, or show a different message, and a member would notice.

### F-04 Confirm before start has no otherwise
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Status:** open
- **Quote:** Confirm arrival from the start until 15 minutes after the start.
- **Why:** R-03 lets a member confirm only from the start until 15 minutes after. Otherwise covers a confirm after that window, a second confirm, and a confirm by someone who did not hold the booking, but not a confirm before the start. The next person could accept that early confirm or refuse it, and a member would notice.

### F-05 Staff move has no otherwise for a booking rule
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Status:** open
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** B-02 says a booking is 1 or 2 whole hours, starts on the hour, and is at most 7 days ahead. R-04 Otherwise covers a taken room or time, a person who is not staff, and a second move or cancel, but not a move to a start that is not on the hour, a length that is not 1 or 2 hours, or a time more than 7 days ahead. The next person could allow those moves or refuse them, and a member would notice.

### F-06 Moved booking length is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** R-04 does not say whether a moved booking keeps its 1 or 2 hour length, or whether staff may change the hours. A member would notice a 2-hour booking becoming 1 hour. That is left for a later lane, and it is not a risk or an open question.
