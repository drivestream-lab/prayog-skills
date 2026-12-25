+++
paper = "review"
format = 1
id = "INIT-LIB-001"
round = 1
of = "prd"
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Deposit payment is beyond the brief
- **Attribute:** PRD-J04
- **Quote:** Hold at most 2 upcoming bookings, and pay a deposit by card.
- **Why:** The brief limit says "No payments." This requirement adds a card deposit, which the brief does not allow. The PRD out-of-scope list also names Payments, so the requirement goes beyond both the brief and the paper's own limits.
- **Weight:** must fix
- **Status:** open

### F-02 Card payment names a technology
- **Attribute:** PRD-J02
- **Quote:** and pay a deposit by card.
- **Why:** The requirement says how payment is taken, by card, rather than only what a member can do. A card is a payment technology of the build.
- **Weight:** must fix
- **Status:** open

### F-03 Deposit does not name the party who receives it
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; other members, who get a fairer share of rooms.
- **Why:** R-05 also requires a deposit by card. The party on the other side of that payment, the library that would take the deposit, is not named.
- **Weight:** must fix
- **Status:** open
