+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 R-03 treats a 15 minute arrival window as decided
- **Attribute:** PRD-J05
- **Weight:** must fix
- **Quote:** Confirm arrival for that booking from the start time until 15 minutes after the booking starts, and keep the room for the booked 1 or 2 hours.
- **Why:** The brief and the programme context never set how long after the start a member may confirm arrival. Q-01 still asks that question. Stating 15 minutes in R-03 treats an unconfirmed window as fact.
- **Status:** fixed

### F-02 R-04 treats a 15 minute release window as decided
- **Attribute:** PRD-J05
- **Weight:** must fix
- **Quote:** Lose that booking when nobody has confirmed arrival by 15 minutes after the booking starts, so the room is free without desk staff releasing it by hand.
- **Why:** The same unconfirmed window is stated as fact in R-04. The brief risk K-01 says members may not confirm arrival, but it does not set 15 minutes. Until Q-01 is confirmed, the release time belongs in a risk or an open question, not in the requirement.
- **Status:** fixed

### F-03 Q-01 records an answer nobody confirmed
- **Attribute:** PRD-J05
- **Weight:** must fix
- **Quote:** (b) 15 minutes after the booking starts, so a member who is a little late can still confirm, and most of a 1 hour booking can be used by someone else if nobody confirms.
- **Why:** Q-01 names the Head of library services as owner, then fills Answer with the same words as the recommendation. Neither the brief nor the programme context confirms that answer. An unconfirmed choice is still an open question, not a settled fact.
- **Status:** fixed
