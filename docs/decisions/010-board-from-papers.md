# 010. The board is written from approved papers

Agreed: 24 December 2026.

## Choice

Tickets are seeded in steps as each paper is approved. The command decides the exact content of each ticket and PR. The plan is a computed record of what blocks what, recomputed when a spec is approved, and is never approved itself.

## Options tested

- Seed the board once, after planning.
- Seed in steps and compute the plan.

## Evidence

A simulation of 15 repos with specs taking 2 to 10 days showed that waiting for every spec costs about 53 repo-days of idle time. GitHub's ticket dependencies and sub-tickets across repos are read from its documentation and not yet tried.
