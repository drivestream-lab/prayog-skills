# Prototype manifest schema (`docs/ux/{id}/prototype-manifest.md`)

The prototype manifest records where the lo-fi lives in Figma, every frame and
its node link, the named version of the round, the prototype start link per
test task, and which flows need a coded or data-backed prototype in field
testing (REQ-50).

## Sections

| Section | Holds |
|---|---|
| `## summary` | round number, screens drawn, states drawn, prototype route, open items |
| `## figma` | table: Figma file link, round, named version, `Customer Journey Flowcharts` page link, unified `Prototype` page link, `Gaps & Assumptions` page link, figma status (written / pending) |
| `## open-issue-notes` | table: issue (`OQ-{nn}` or name), `SCR-{nn}`, red note node link |
| `## persona-flow-gate` | table: unified page (yes/no), frames reachable / total, dead ends, broken links, screenshot issues found and fixed, persona flows traced end to end |
| `## frames` | table: SCR-nn, screen, state, frame name, node link, J-nn, REQ-nn |
| `## prototype-starts` | table: task, J-nn, start screen, prototype start link, opens on start screen |
| `## req-50` | table: SCR / flow, depends on, prototype for field testing (clickable Figma prototype, or coded / data-backed) |
| `## iterate-scope` | only on iterate: screens named by the validation report and what changed |
| `## callouts` | upstream not as it should be |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "ux-brief", "repo": "<design-repo>", "path": "docs/ux/{id}/ux-brief.md", "commit": "<full sha>", "status": "unsigned"}
  ],
  "callouts": [],
  "brief_confirmed_by": "<PM login, from the approving GitHub review>",
  "figma": {"file": "<link>", "round": 1, "version_title": "Lo-fi round 1", "status": "written"},
  "frames": [
    {"scr": "SCR-01", "state": "default", "node": "<node link>", "j": ["J-01"], "req": ["REQ-03"]},
    {"scr": "SCR-01", "state": "empty", "node": "<node link>", "j": ["J-01"], "req": ["REQ-03"]}
  ],
  "prototype_starts": [{"task": "T-01", "j": "J-01", "start": "SCR-01", "link": "<prototype link>", "verified": true}],
  "req50": [{"scr": "SCR-02", "depends_on": ["maps"], "prototype": "coded"}],
  "greyscale_checked": true,
  "data_synthetic": true,
  "handoff": {"stage": "build-lofi-wireframe", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `brief_confirmed_by` | the PM whose approving review confirmed the screen list |
| `figma.status` | `written`, or `pending` while an HTML draft waits for `html_to_figma` |
| `frames[]` | one per inventory screen (`default`) and one per `drawn` state |
| `prototype_starts[]` | one per test task; `verified: true` only after opening the link |
| `req50[]` | every flow the brief flags as live data, maps or offline; `prototype` is `coded` or `data-backed` |
| `handoff` | `blocked`, `needs-input` or `pass` as in SKILL.md § Outcome |
