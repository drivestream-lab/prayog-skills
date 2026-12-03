---
contract-version: 3
skill: write-outline
skill-version: 3.0.0-rc.6
role: product-manager
---

# INIT-FX-010 — Remember the last name

## job
Re-check a past name without retyping it.

| Shape | Verdict |
|---|---|
| Fill on load | Not chosen by the PM (Q1) |
| Browser suggestions | Chosen by the PM (Q1) |
| No build | Not chosen by the PM (Q1) |

## problem
Returning visitors retype the name (see _compare/runs-009-010).

## actors
- Returning visitor: picks a past entry.
- Second person on a shared device: sees past entries on focus (see exposures).

## users
Same as actors.

## outcome
A returning visitor re-checks without typing.

## why-now
No trigger. Harm low.

## non-goals
- Cross-device recall.

## out-of-scope
Same as non-goals.

## adjacent
| PRD | Line | Effect | Q |
|---|---|---|---|
| INIT-FX-000 | "Storing queries across visits." | stands | — |
| INIT-FX-000 | "No suggestions." | read-as | Q2 |

## exposures
| Exposure | Who | Accepted |
|---|---|---|
| Past entries visible on focus | Second person on a shared device | PM (Q2) |

## kill-assumption
Fails if fewer than 15% of submits are picked in 30 days.
- threshold-source: PM (Q3)

## success-measure
- Counted: submits picked from a suggestion / all submits.
- Threshold: 15% in 30 days. Lands in orange-man-api totals.
- threshold-source: PM (Q3)

## challenge
| Check | Trigger | Verdict | Q | Evidence |
|---|---|---|---|---|
| C1 Job | no | settled | — | Job is re-check without typing; fill-on-load is one shape |
| C2 Why now | no | settled | — | No trigger |
| C3 Fork | yes | asked | Q1 | Three shapes |
| C4 Actors | yes | asked | Q2 | Shared device exposure |
| C5 Adjacent | yes | asked | Q2 | read-as on INIT-FX-000 |
| C6 Kill | yes | asked | Q3 | Threshold from the PM |
| C7 Success | yes | asked | Q3 | Threshold from the PM |

## questions

### Q1 — Which shape does the job
- checks: C3
- question: Fill on load, browser suggestions, or no build?
- options: A fill on load / B browser suggestions / C no build
- recommendation: B — nothing shows on load on a shared device
- answer: B — "go with browser suggestions"
- round: 1

### Q2 — Shared device and the no-suggestions line
- checks: C4, C5
- question: Accept that a second person can see past entries, and read INIT-FX-000's line as site-made suggestions only?
- options: A accept both / B reject / C amend INIT-FX-000
- recommendation: A
- answer: A — "accept both"
- round: 1

### Q3 — Thresholds
- checks: C6, C7
- question: What success and kill thresholds?
- options: A 15% / 30 days / B 30% / 30 days / C your number
- recommendation: A
- answer: A — "use your number"
- round: 1
