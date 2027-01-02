+++
paper = "brief"
format = 1
id = "INIT-LIB-002"
status = "approved"
+++

## Problem

Members can renew a loan only at the desk, and 18% of loans become overdue because the member could not reach the desk in time (desk log, November 2026). The desk takes about 900 renewals a month, and staff spend about 45 hours a month on them (desk log, November 2026). The desk closes at 17:00 on weekdays. This has to change before the January term starts, when more members borrow and the desk cannot take a longer renewal queue.

## Expectations

### EXP-01 Members renew a loan themselves
- **Measure:** 60% of renewals are made by members without staff, read 8 weeks after launch.
- **Hold:** must
- **Sum:** Today 0 in 100 renewals are made without staff, because every renewal goes through the desk. The target is 60 in 100, read 8 weeks after launch, so about 540 of 900 renewals a month move to members. LIM-01 allows fewer than 45 refused renewals in 900 attempts a month. How many are refused today is not known, and it is counted from the first day.
- **Rests on:** intake
- **Met while the goal fails when:** Staff renew in the member's name, so the count of renewals made without staff rises while members still have to reach the desk. Guard: a renewal counts only when the member made it.

### EXP-02 Fewer loans become overdue
- **Measure:** the overdue rate falls from 18% to under 10%, read 8 weeks after launch.
- **Hold:** must
- **Sum:** Today 18 in 100 loans become overdue because the member could not reach the desk in time. The target is under 10 in 100, read 8 weeks after launch, so more than 8 in every 100 loans have to be renewed or returned in time that are not today. A refused renewal can still end overdue, and LIM-01 keeps those under 5 in 100 attempts.
- **Rests on:** intake
- **Met while the goal fails when:** Every loan gets a longer period from the start, so fewer become overdue while members still cannot renew one. Guard: a renewal adds 21 days, at most twice per loan, and no other date is moved.

### EXP-03 Staff can still step in
- **Measure:** a staff member can renew or refuse any loan in under 1 minute.
- **Hold:** may flex
- **Sum:** Today the desk spends about 45 hours a month on about 900 renewals, so about 3 minutes each. The target is under 1 minute. LIM-01 is not moved by this.
- **Rests on:** intake
- **Met while the goal fails when:** Staff refuse a renewal in under 1 minute and the member does not learn it, so the target is met while the member still brings the book back late. Guard: the member sees the due day that holds after staff renewed or refused.

## Appetite

### APP-01 Worth
- **Time:** 4 weeks
- **Cost:** not given

## Limits

### LIM-01 Renewals
- **Guardrail:** Refused renewals stay under 5 in 100 attempts.

- The first release covers loans of books only.
- A renewal adds 21 days, at most twice per loan.
- No payments.

## Risks

### RSK-01 Members renew before the due day
- **Kind:** bet
- **Measure:** Fewer than 6 in 10 members renew before the due day in the first month shows it false.

## Out of scope

### OUT-01 DVD loans and inter-branch loans,
- **Why:** because those need a separate policy review.
- **Leaves:** nothing
- **Before go-live:** not said
