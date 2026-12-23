---
skill: evaluate-prd
kind: initiative
lane: pm
act: judge
---

# Evaluation — INIT-FX-030

## comparison
| row | better | reason |
|---|---|---|
| E1 | 1 | both re-check a past name; candidate 1 keeps nothing on the device (REQ-01) |
| E2 | even | both build one capability on one surface |
| E3 | 1 | candidate 1 rests on one confirmed kill assumption (ASM-01); candidate 2 on an open one |
| E4 | 1 | browser suggestions are switched off with no data to migrate |
| E5 | even | readiness handed both over with no accepted rows |

## recommendation
Candidate 1: the same job with nothing kept on the device; the PM chose candidate 1 (Q2).

## manifest
```json
{
  "id": "INIT-FX-030",
  "read": [
    "docs/prd/INIT-FX-030/1.md",
    "docs/prd/INIT-FX-030/2.md",
    "docs/readiness/INIT-FX-030/report.md",
    "docs/readiness/INIT-FX-030/questions.md"
  ],
  "sources": [
    {
      "artifact": "prd-candidate",
      "repo": "fx-meta",
      "path": "docs/prd/INIT-FX-030/1.md",
      "commit": "HEAD",
      "status": "unsigned"
    },
    {
      "artifact": "prd-candidate",
      "repo": "fx-meta",
      "path": "docs/prd/INIT-FX-030/2.md",
      "commit": "HEAD",
      "status": "unsigned"
    },
    {
      "artifact": "readiness-report",
      "repo": "fx-meta",
      "path": "docs/readiness/INIT-FX-030/report.md",
      "commit": "HEAD",
      "status": "unsigned"
    }
  ],
  "candidates": [
    1,
    2
  ],
  "rows": [
    {
      "id": "E1",
      "better": 1,
      "reason": "both re-check a past name; candidate 1 keeps nothing on the device (REQ-01)"
    },
    {
      "id": "E2",
      "better": "even",
      "reason": "both build one capability on one surface"
    },
    {
      "id": "E3",
      "better": 1,
      "reason": "candidate 1 rests on one confirmed kill assumption (ASM-01); candidate 2 on an open one"
    },
    {
      "id": "E4",
      "better": 1,
      "reason": "browser suggestions are switched off with no data to migrate"
    },
    {
      "id": "E5",
      "better": "even",
      "reason": "readiness handed both over with no accepted rows"
    }
  ],
  "recommend": {
    "n": 1,
    "why": "the same job with nothing kept on the device and its kill assumption confirmed"
  },
  "promote_decision": {
    "q": "Q2",
    "chosen_n": 1,
    "why": "candidate 1, because the shared screen must stay clean"
  },
  "handoff": {
    "stage": "evaluate-prd",
    "outcome": "pass"
  }
}
```
