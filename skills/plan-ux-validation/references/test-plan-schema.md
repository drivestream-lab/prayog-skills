# Test plan schema (`docs/ux/{id}/test-plan.md`)

The test plan defines, before any session, the task scenarios, success
conditions, participant types and field conditions for PDT validation and
field testing (REQ-13, REQ-14), the prototype route (REQ-50) and the recorded
walkthrough fallback (REQ-51).

## Sections

| Section | Holds |
|---|---|
| `## summary` | round, tasks, sessions, prototype route, fallback |
| `## tasks` | table: task, scenario and trigger, J-nn, REQ-nn, start link, success criteria; and UI-affecting REQ-nn coverage |
| `## sessions` | table: session type (PDT validation, field testing), goal, facilitator, participants, device / setting, recorded |
| `## field-states` | table: drawn field state, task or observation |
| `## participants` | table: code (PDT-nn, FT-nn), session type, role, status |
| `## prototype-route` | table: field session / flow, prototype type, reason when not clickable Figma, ready, arranged by |
| `## fallback` | recorded walkthrough protocol (REQ-51): when it applies, how it is prepared, how notes mark it, its limit |
| `## data-check` | synthetic / anonymised confirmation, or items to replace |
| `## callouts` | upstream not as it should be |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "prototype-manifest", "repo": "<design-repo>", "path": "docs/ux/{id}/prototype-manifest.md", "commit": "<full sha>", "status": "unsigned"},
    {"artifact": "ux-brief", "repo": "<design-repo>", "path": "docs/ux/{id}/ux-brief.md", "commit": "<full sha>", "status": "unsigned"},
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<full sha>", "status": "signed"}
  ],
  "callouts": [],
  "round": 1,
  "tasks": [{"id": "T-01", "j": ["J-01"], "req": ["REQ-03"], "start_link_verified": true}],
  "sessions": [{"type": "pdt", "participants": 2}, {"type": "field", "participants": 4}],
  "participants": [{"code": "PDT-01", "type": "pdt", "role": "<role>"}, {"code": "FT-01", "type": "field", "role": "<role>"}],
  "prototype_route": [
    {"session": "field", "task": "T-01", "prototype": "clickable-figma"},
    {"session": "field", "task": "T-02", "prototype": "coded", "reason": "flow depends on maps", "ready": false}
  ],
  "fallback": {"protocol": "recorded-walkthrough", "mark": "fallback: recorded-walkthrough"},
  "data_synthetic": true,
  "handoff": {"stage": "plan-ux-validation", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `tasks[]` | each has non-empty `j` and `req` and `start_link_verified: true` |
| `sessions[]` | at least one `pdt` and one `field` |
| `participants[].code` | `PDT-{nn}` or `FT-{nn}`; never a name |
| `prototype_route[]` | `clickable-figma`, `coded` or `data-backed`; a reason is required when not `clickable-figma` |
| `fallback.protocol` | `recorded-walkthrough` |
| `handoff` | `blocked`, `needs-input` or `pass` as in SKILL.md § Outcome |
