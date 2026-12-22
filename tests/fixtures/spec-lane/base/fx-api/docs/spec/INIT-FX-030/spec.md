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
BEH-01 (REQ-01): accept a submitted name. BEH-02 (REQ-02): refuse a name with a reason. BEH-03 (REQ-03): record refusals.

## interfaces
CTR-01 (provider): submit a name; errors use the typed body of SDC-02.

## data
No new store; refusals are counted in memory.

## decisions
SDC-01 (interface, spec-only): one error body for CTR-01. SDC-02 (adr, adr-required): typed error body, ADR-0001.

## acceptance-tests
ACT-01 (REQ-01), ACT-02 (REQ-02), ACT-03 (REQ-03): given / when / then in each test.

## waves
Wave 1: TSK-W1-01 then TSK-W1-02.

## manifest
```json
{
  "sources": [{"artifact": "grounding-report", "repo": "fx-api", "path": "docs/grounding/INIT-FX-030/report.md", "commit": "HEAD", "status": "signed"}, {"artifact": "solution", "repo": "fx-design", "path": "docs/solution/INIT-FX-030.md", "commit": "HEAD", "status": "signed"}],
  "prd": "INIT-FX-030",
  "grounding": "docs/grounding/INIT-FX-030/report.md",
  "read": [
    "../fx-meta/docs/prd/INIT-FX-030.md",
    "docs/grounding/INIT-FX-030/report.md",
    "src/app/routes.py"
  ],
  "behaviour": [
    {
      "id": "BEH-01",
      "req": "REQ-01"
    },
    {
      "id": "BEH-02",
      "req": "REQ-02"
    },
    {
      "id": "BEH-03",
      "req": "REQ-03"
    }
  ],
  "acceptance": [
    {
      "id": "ACT-01",
      "req": "REQ-01",
      "proof": "unit"
    },
    {
      "id": "ACT-02",
      "req": "REQ-02",
      "proof": "unit"
    },
    {
      "id": "ACT-03",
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
      "id": "SDC-01",
      "kind": "interface",
      "disposition": "spec-only",
      "refs": [
        "CTR-01"
      ],
      "resolves": [
        "GRI-02"
      ],
      "rationale": "one error body for CTR-01",
      "q": "Q2",
      "decision": "CTR-01 errors use the one typed error body of SDC-02"
    },
    {
      "id": "SDC-02",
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
        "BEH-01"
      ],
      "tasks": [
        "TSK-W1-01"
      ],
      "acceptance": [
        "ACT-01"
      ]
    },
    {
      "req": "REQ-02",
      "behaviour": [
        "BEH-02"
      ],
      "tasks": [
        "TSK-W1-01"
      ],
      "acceptance": [
        "ACT-02"
      ]
    },
    {
      "req": "REQ-03",
      "behaviour": [
        "BEH-03"
      ],
      "tasks": [
        "TSK-W1-02"
      ],
      "acceptance": [
        "ACT-03"
      ]
    }
  ],
  "review": {"cycle": 1, "status": "resolved", "entries": [], "comments": []},
  "handoff": {
    "stage": "write-spec",
    "outcome": "pass"
  },
  "round": 1
}
```
