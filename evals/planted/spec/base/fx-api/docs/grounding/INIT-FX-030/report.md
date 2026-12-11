---
contract-version: 3
skill: ground-prd
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: drivestream-lab/fx-api
role: tech-lead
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
  "sources": [{"artifact": "prd", "repo": "fx-meta", "path": "docs/prd/INIT-FX-030.md", "commit": "HEAD", "status": "signed"}],
  "prd": "INIT-FX-030",
  "prd_source": {
    "repo": "drivestream-lab/fx-meta",
    "via": "clone",
    "sha": "3f8a1c2b4d5e6f708192a3b4c5d6e7f8091a2b3c"
  },
  "read": [
    "docs/grounding/INIT-FX-030/prd.md",
    "src/app/routes.py",
    "tests/unit/test_routes.py",
    ".harness/profile.yaml"
  ],
  "caps": [
    {
      "id": "CAP-01",
      "verdict": "in",
      "why": "this service owns the submit route"
    }
  ],
  "reqs": [
    {
      "id": "REQ-01",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [
        {
          "path": "src/app/routes.py",
          "symbol": "submit_name"
        }
      ]
    },
    {
      "id": "REQ-02",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "src/app"
      ]
    },
    {
      "id": "REQ-03",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "src/"
      ]
    }
  ],
  "contracts": [
    {
      "id": "CTR-01",
      "role": "provider",
      "evidence": [
        {
          "path": "src/app/routes.py",
          "symbol": "submit_name"
        }
      ]
    }
  ],
  "items": [
    {
      "id": "GRI-01",
      "route": "product",
      "refs": [
        "REQ-02"
      ],
      "text": "the refusal wording is not in the PRD",
      "q": "Q1",
      "changes_prd": false
    },
    {
      "id": "GRI-02",
      "route": "engineering",
      "refs": [
        "CTR-01"
      ],
      "text": "the error shape of CTR-01 is open",
      "for_spec": "choose the error body of CTR-01"
    },
    {
      "id": "GRI-03",
      "route": "product",
      "refs": [
        "OPQ-01"
      ],
      "text": "OPQ-01 is open in the PRD with a default of 90 days",
      "q": "Q2",
      "changes_prd": false
    }
  ],
  "programme_repos": [
    "fx-api",
    "fx-web"
  ],
  "harness": {
    "command": "pytest tests",
    "runs_acceptance": true
  },
  "verdict": "in",
  "handoff": {
    "stage": "ground-prd",
    "outcome": "pass"
  }
}
```
