---
contract-version: 3
skill: write-spec
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: drivestream-lab/fx-api
role: tech-lead
lane: spec
model: fixture
---

# Spec — INIT-FX-030

## behaviour
B-01 (REQ-01): accept a submitted name. B-02 (REQ-02): refuse a name with a reason. B-03 (REQ-03): record refusals.

## interfaces
CTR-01 (provider): submit a name; errors use the typed body of SD-02.

## data
No new store; refusals are counted in memory.

## decisions
SD-01 (interface, tdd-only): one error body for CTR-01. SD-02 (adr, adr-required): typed error body, ADR-0001.

## acceptance-tests
AT-01 (REQ-01), AT-02 (REQ-02), AT-03 (REQ-03): given / when / then in each test.

## waves
Wave 1: TASK-W1-01 then TASK-W1-02.

## manifest
```json
{
  "prd": "INIT-FX-030",
  "grounding": "docs/grounding/INIT-FX-030/report.md",
  "read": [
    "../fx-meta/docs/prd/INIT-FX-030.md",
    "docs/grounding/INIT-FX-030/report.md",
    "src/app/routes.py"
  ],
  "behaviour": [
    {
      "id": "B-01",
      "req": "REQ-01"
    },
    {
      "id": "B-02",
      "req": "REQ-02"
    },
    {
      "id": "B-03",
      "req": "REQ-03"
    }
  ],
  "acceptance": [
    {
      "id": "AT-01",
      "req": "REQ-01",
      "proof": "unit"
    },
    {
      "id": "AT-02",
      "req": "REQ-02",
      "proof": "unit"
    },
    {
      "id": "AT-03",
      "req": "REQ-03",
      "proof": "unit"
    }
  ],
  "interfaces": [
    {
      "ctr": "CTR-01",
      "role": "provider",
      "operation": "submit a name"
    }
  ],
  "decisions": [
    {
      "id": "SD-01",
      "kind": "interface",
      "disposition": "tdd-only",
      "refs": [
        "CTR-01"
      ],
      "resolves": [
        "G-02"
      ],
      "rationale": "one error body for CTR-01",
      "q": "Q2",
      "decision": "CTR-01 errors use the one typed error body of SD-02"
    },
    {
      "id": "SD-02",
      "kind": "adr",
      "disposition": "adr-required",
      "refs": [
        "REQ-02",
        "CTR-01"
      ],
      "adr": "docs/specification/adr/adr-0001-typed-error-body.md",
      "q": "Q1",
      "decision": "every CTR-01 refusal returns a typed error body with a reason code"
    }
  ],
  "traces": [
    {
      "req": "REQ-01",
      "behaviour": [
        "B-01"
      ],
      "tasks": [
        "TASK-W1-01"
      ],
      "acceptance": [
        "AT-01"
      ]
    },
    {
      "req": "REQ-02",
      "behaviour": [
        "B-02"
      ],
      "tasks": [
        "TASK-W1-01"
      ],
      "acceptance": [
        "AT-02"
      ]
    },
    {
      "req": "REQ-03",
      "behaviour": [
        "B-03"
      ],
      "tasks": [
        "TASK-W1-02"
      ],
      "acceptance": [
        "AT-03"
      ]
    }
  ],
  "handoff": {
    "stage": "write-spec",
    "outcome": "pass",
    "next": "write-tests"
  },
  "round": 1
}
```
