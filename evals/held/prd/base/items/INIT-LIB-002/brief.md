+++
paper = "brief"
format = 1
id = "INIT-LIB-002"
status = "approved"
sponsor = "Head of library services"
+++

## Problem

Members can renew a loan only at the desk, and 18% of loans become overdue because the member could not reach the desk in time (desk log, November 2026). The desk takes about 900 renewals a month, and staff spend about 45 hours a month on them (desk log, November 2026). The desk closes at 17:00 on weekdays. This has to change before the January term starts, when more members borrow and the desk cannot take a longer renewal queue.

## Expectations

### EXP-01 Members renew a loan themselves
- **Measure:** 60% of renewals are made by members without staff, read 8 weeks after launch.
- **Hold:** must

### EXP-02 Fewer loans become overdue
- **Measure:** the overdue rate falls from 18% to under 10%, read 8 weeks after launch.
- **Hold:** must

### EXP-03 Staff can still step in
- **Measure:** a staff member can renew or refuse any loan in under 1 minute.
- **Hold:** may flex

## Appetite

### APP-01 Worth
- **Time:** 4 weeks
- **Cost:** not stated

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

- DVD loans and inter-branch loans, because those need a separate policy review.
