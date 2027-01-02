+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 The 15-minute arrival window is stated as fact
- **Attribute:** PRD-J05
- **Weight:** must fix
- **Status:** open
- **Quote:** Confirm arrival from the start until 15 minutes after the start. A booking still unconfirmed when 15 minutes have passed is released.
- **Why:** The brief says members confirm arrival and that unused rooms should go back, but it never sets a 15-minute window. The programme context does not set one either. Q-01 and Q-02 do not decide it. A 5-minute window and a 30-minute window would both change when a member loses the room and whether the no-show target can be met, so this unconfirmed number cannot stand as fact.

### F-02 Opening hours and closed days are left undecided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** A booking is 1 or 2 whole hours, starts on the hour, and is at most 7 days ahead, in the 6 Central study rooms.
- **Why:** The programme context says Central is open to members Monday to Saturday, 09:00 to 18:00. The PRD never says which starts exist. A later lane could allow Sunday or 18:00–19:00, or refuse them. A member would notice either choice. That decision belongs in this paper, or as a risk or a question.

### F-03 Where arrival is confirmed is still only proposed
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** Arrival is confirmed at the branch.
- **Why:** B-07 is marked proposed. If arrival could be confirmed from anywhere, a member could keep a room on the record without coming in, and the no-show target of under 10% would be missed. An option on this proposed rule would change a target of the brief, so leaving it proposed is a gap.

### F-04 Whether a moved booking keeps the brief's limits is still only proposed
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** A moved booking keeps B-02.
- **Why:** B-05 is marked proposed. If a staff move did not have to keep B-02, a booking could be moved to a length other than 1 or 2 hours, more than 7 days ahead, or outside the 6 Central rooms. That would break a limit the brief set. An option on this proposed rule would change a limit of the brief, so leaving it proposed is a gap.

### F-05 Confirming arrival before the start has no stated result
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Status:** open
- **Quote:** Confirm arrival from the start until 15 minutes after the start.
- **Why:** A member can try to confirm before the booking starts. The Otherwise field covers a late confirm, a second confirm, the wrong member, and a slot with no whole hour left. It does not say what the member sees when they confirm too early. One builder could accept the early confirm and another could refuse it. The member would notice.

### F-06 Staff cancel or move of a booking that has started is undecided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** A member may cancel only before the booking starts. Staff may cancel or move any booking, with no time bound. A later lane could let staff take a room while the member is in it, or forbid that. The member in the room would notice. When staff may change a booking that has started is a user-visible decision and is not made here.
