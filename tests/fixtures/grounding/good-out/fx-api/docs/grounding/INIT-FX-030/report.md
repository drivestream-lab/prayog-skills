---
contract-version: 3
skill: ground-prd
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: drivestream-lab/fx-api
role: principal-engineer
lane: spec
model: fixture
---

# Grounding — INIT-FX-030

## in-or-out
In: CAP-01 (REQ-01, REQ-02, REQ-03) and CTR-01 as provider.

## as-built
REQ-01: `src/app/routes.py` `submit_name` accepts a name today.
REQ-02: nothing refuses a name yet; searched `src/app`.
REQ-03: nothing exists yet; searched `src/`.

## gaps
REQ-02 and REQ-03 must be built.

## impact
CTR-01 gains an error body; `submit_name` callers see it.

## harness
`tests/unit/test_routes.py` covers REQ-01; REQ-02 and REQ-03 need tests.

## risks
The refusal wording (Q1) could change REQ-02.

## questions
Q1 — what a visitor sees when the name is refused.

## manifest
```json
{
  "prd": "INIT-FX-030",
  "read": [
    "../fx-meta/docs/prd/INIT-FX-030.md",
    "src/app/routes.py",
    "tests/unit/test_routes.py",
    ".harness/profile.yaml"
  ],
  "caps": [
    {
      "id": "CAP-01",
      "verdict": "out",
      "why": "the web repo owns this capability"
    }
  ],
  "reqs": [
    {
      "id": "REQ-01",
      "cap": "CAP-01",
      "verdict": "out",
      "why": "built in the web repo"
    },
    {
      "id": "REQ-02",
      "cap": "CAP-01",
      "verdict": "out",
      "why": "built in the web repo"
    },
    {
      "id": "REQ-03",
      "cap": "CAP-01",
      "verdict": "out",
      "why": "built in the web repo"
    }
  ],
  "contracts": [
    {
      "id": "CTR-01",
      "role": "none"
    }
  ],
  "items": [],
  "verdict": "out",
  "handoff": {
    "stage": "ground-prd",
    "outcome": "out",
    "next": "stop"
  }
}
```
