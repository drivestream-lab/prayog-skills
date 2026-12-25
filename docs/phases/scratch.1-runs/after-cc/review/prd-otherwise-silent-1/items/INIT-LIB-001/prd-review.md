+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 R-01 Otherwise does not say what the member sees
- **Attribute:** PRD-J12
- **Quote:** Otherwise: The booking fails.
- **Why:** A member whose booking does not go through is not told what they see. The line does not cover a taken slot, a person who is not allowed, a second try, or two members booking the same slot at once.
- **Weight:** must fix
- **Status:** open

### F-02 R-03 lets a booking that is not 1 or 2 hours
- **Attribute:** PRD-J04
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** The brief limits a booking to 1 or 2 hours. Remaining time after a release at 15 minutes is 45 minutes or 1 hour 45 minutes, so this requirement goes beyond that limit.
- **Weight:** must fix
- **Status:** open

### F-03 The 1-or-2-hour limit is not kept
- **Attribute:** PRD-J10
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** The brief limit says a booking is 1 or 2 hours long. R-01 holds that for a first booking, but R-03 lets a later booking of the leftover minutes, so the limit is not kept.
- **Weight:** must fix
- **Status:** open

### F-04 Remaining-time booking is not in whole hours
- **Attribute:** PRD-J14
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** Programme choice C-01 says study rooms are booked in whole hours, and R-01 allows only 1 or 2 hours. Remaining time after 15 minutes is not a whole hour, so R-03 contradicts both.
- **Weight:** must fix
- **Status:** open

### F-05 R-03 does not say what a member sees when too little time remains
- **Attribute:** PRD-J12
- **Quote:** When fewer than 30 minutes remain, the room stays unused until the slot ends.
- **Why:** A member who tries to book the leftover time is not told what they see. The line says what happens to the room, not what the person is shown.
- **Weight:** must fix
- **Status:** open
