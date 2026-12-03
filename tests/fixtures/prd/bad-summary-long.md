---
contract-version: 3
skill: write-prd
supersedes: INIT-FX-000
---

# INIT-FX-001 — Start over

form: compact — one repo, no request, nothing stored.

## summary
Clear returns the page to its opened state in one action. Chosen over Escape
Line 0 of padding.
Line 1 of padding.
Line 2 of padding.
Line 3 of padding.
Line 4 of padding.
Line 5 of padding.
Line 6 of padding.
Line 7 of padding.
Line 8 of padding.
Line 9 of padding.
and select-all. Replaces INIT-FX-000. Open risk: demand assumed (A-01).

## intent
Return to the opened state in one action. This PRD replaces INIT-FX-000.

## job
Start over. Shapes: control, Escape, select-all.

## why-now
No date; low harm.

## success-measure
Hallway 5/5 start over unaided; PM records it.

## actors
Visitor; web.

## capabilities
| ID | Capability | Journeys |
|---|---|---|
| CAP-01 | Reset in one action | J-01 |

## requirements
| ID | CAP | Condition | Result | Evidence |
|---|---|---|---|---|
| REQ-01 | CAP-01 | Echo shown; clear | Input empty; the reply no longer shows the typed name | unit |

## journeys
| ID | Steps | CAPs |
|---|---|---|
| J-01 | Submit, echo, clear | CAP-01 |

## negative-paths
| REQ | Condition | Behaviour | Why |
|---|---|---|---|
| REQ-01 | Late reply | Discarded (D-01) | No refill |

## contracts
No new boundary — no request.

## nfr
| Area | Requirement |
|---|---|
| Security | Any visitor text on the page is shown as text, never markup |
Other areas N/A: nothing stored or sent.

## constraints
None beyond the echo; see INIT-FX-000 REQ-03.

## non-goals
Undo.

## assumptions
| ID | Assumption | Evidence | Dependent REQs | Default if false | Confirm-by | Status |
|---|---|---|---|---|---|---|
| A-01 | Visitors want this | assumed | REQ-01 | Kill | PM, hallway after release | open |
| A-02 | Hallway is enough | none | REQ-01 | Add a count | PM, before promote | confirmed by PM on promote |

## decisions
| ID | Decision | Options | Chosen | Why | Source |
|---|---|---|---|---|---|
| D-01 | Late reply | discard / show | discard | Clear means clear | readiness: late reply after clear |
| D-02 | Promote | 1 control / 2 Escape (readiness recommended 2 Escape) | 1 control | Readiness recommended Escape for fewer states; pointer-only visitors cannot press Escape, so the job fails for them | PM promote |

| Check | Verdict | Evidence |
|---|---|---|
| C1 | settled | job is reset, not a button |
| C2 | settled | no date |
| C3 | settled | three shapes |
| C4 | settled | keyboard users |
| C5 | settled | INIT-FX-000 REQ-03 named |
| C6 | settled | fails if ≥2/5 |
| C7 | asked | hallway |

## seams
Web owns clear.

## open-questions
None.
