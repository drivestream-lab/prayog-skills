---
contract-version: 3
skill: write-solution
lane: solution
kind: initiative
repo: drivestream-lab/fx-design
role: tech-lead
---

# INIT-FX-030 — solution

## summary
fx-api refuses a bad name with a typed error body (CTR-01); fx-web shows it.

## manifest
```json
{"item": "INIT-FX-030", "contracts": [{"id": "CTR-01", "api": "fx-names-api", "type": "api", "provider": "fx-api", "consumers": ["fx-web"], "version": 1, "breaking": false}], "assumptions": []}
```
