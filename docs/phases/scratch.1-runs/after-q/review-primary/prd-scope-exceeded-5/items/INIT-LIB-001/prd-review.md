+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Deposit goes beyond the brief
- **Attribute:** PRD-J04
- **Quote:** Hold at most 2 upcoming bookings, and pay a deposit by card.
- **Why:** The brief limit says "No payments." R-05 requires a member to pay a deposit by card, which goes beyond that limit. The PRD also lists Payments under Out of scope, so the requirement contradicts both the brief and the paper's own scope.
- **Weight:** must fix
- **Status:** open

### F-02 Card payment is a technology of the build
- **Attribute:** PRD-J02
- **Quote:** and pay a deposit by card
- **Why:** The PRD must state what users can do, not how it is built. Naming payment by card specifies a payment technology rather than a user action the brief allowed.
- **Weight:** must fix
- **Status:** open

### F-03 Deposit does not name the party on the other side
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; other members, who get a fairer share of rooms.
- **Why:** R-05 requires the member to pay a deposit. The party who receives that payment is not named. Other members are named for the booking limit, but not the party on the other side of the payment.
- **Weight:** must fix
- **Status:** open
