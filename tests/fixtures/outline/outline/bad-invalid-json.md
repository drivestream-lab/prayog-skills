---
contract-version: 3
skill: write-outline
skill-version: 3.0.0-rc.6
role: product-manager
---

# INIT-FX-010 — Remember the last name

## job
Re-check a past name without retyping it. Shapes: fill on load, browser suggestions (chosen by the PM, Q1), no build.

## problem
Returning visitors retype the name.

## actors
Returning visitor; second person on a shared device sees past entries on focus (accepted, Q2).

## users
Same as actors.

## outcome
A returning visitor re-checks without typing.

## why-now
No trigger. Harm low.

## non-goals
Cross-device recall.

## out-of-scope
Same as non-goals.

## adjacent
INIT-FX-000 "No suggestions." is read as site-made suggestions only (Q2).

## kill-assumption
Fails if fewer than 5% of submits are picked in 30 days (Q3).

## success-measure
Submits picked from a suggestion / all submits; 15% in 30 days (Q3); lands in fx-api totals.

## challenge
| Check | Verdict | Q | Evidence |
|---|---|---|---|
| C1 | settled | — | Job is re-check without typing |
| C2 | settled | — | No trigger |
| C3 | asked | Q1 | Three shapes |
| C4 | asked | Q2 | Shared device |
| C5 | asked | Q2 | read-as INIT-FX-000 |
| C6 | asked | Q3 | Kill threshold |
| C7 | asked | Q3 | Success threshold |

## questions
Q1 shape → B browser suggestions. Q2 shared device + read-as → A accept both. Q3 thresholds → "use your number".

## states
saved — the last name this device submitted; moved by the visitor's submit (Q9). Lifecycle: create and change in, retire out, dependency lost n/a (Q9).

## budget
One repo, one wave (Q9).

## assumptions
Visitors return within 30 days (assumed, from Q9's recommendation).

## scope

Intent: the job above (brief). In scope: SCP-01 the job (brief). Out of scope: anything beyond it.

## manifest
```json
{ not json
```
