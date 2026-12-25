+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "in-review"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Requirement asks for a payment the brief forbids
- **Attribute:** PRD-J04
- **Quote:** Hold at most 2 upcoming bookings, and pay a deposit by card.
- **Why:** The brief limit says "No payments." R-05 lets a member pay a deposit by card, which goes beyond that limit. The PRD out-of-scope list also says "Payments," so the requirement contradicts both the brief and the paper's own scope.
- **Weight:** must fix
- **Status:** open

### F-02 Requirement names a payment technology
- **Attribute:** PRD-J02
- **Quote:** and pay a deposit by card
- **Why:** The PRD must state what users can do, not how it is built. "by card" names a payment technology.
- **Weight:** must fix
- **Status:** open

### F-03 Payment requirement omits the party on the other side
- **Attribute:** PRD-J03
- **Quote:** The member; other members, who get a fairer share of rooms.
- **Why:** R-05 lets a member pay a deposit, so the party who takes that deposit is affected. Affects names the member and other members, and does not name staff or the library on the other side of the payment.
- **Weight:** must fix
- **Status:** open
