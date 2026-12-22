# UX brief schema (`docs/ux/{id}/ux-brief.md`)

The UX brief turns a signed PRD into what the lo-fi step needs: actors,
journeys and UI-affecting requirements, flows and information architecture, the
screen inventory, the state matrix, and the open questions the PM must answer.

## Sections

| Section | Holds |
|---|---|
| `## summary` | at most 10 lines: who, which journeys, how many screens, open questions |
| `## sources-read` | table: source, path, commit, status |
| `## actors` | table: actor, goal, roles / permissions, source in the PRD |
| `## journeys-and-requirements` | table: J-nn, journey, steps (action → screen → sees), UI-affecting REQ-nn; and a table of every REQ-nn with UI-affecting yes/no and why |
| `## flows-and-ia` | `Customer Journey Flowcharts` page link in the item's Figma file (or "not drawn — Figma unavailable"), a Mermaid flow per J-nn, the information architecture; `Gaps & Assumptions` page link |
| `## screen-inventory` | table: SCR-nn, screen, reached from, J-nn, REQ-nn, depends on live data / maps / offline |
| `## state-matrix` | table: SCR-nn by loading, empty, error, stale data, offline or delayed, permission denied; each cell `drawn` or `n/a — <reason>` |
| `## open-questions` | table: OQ-nn, question, proposed, owner, blocks, required-by, default |
| `## callouts` | upstream not as it should be (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<full sha>", "status": "signed"}
  ],
  "callouts": [],
  "actors": ["<actor>"],
  "journeys": [{"id": "J-01", "screens": ["SCR-01", "SCR-02"]}],
  "ui_requirements": ["REQ-03", "REQ-04"],
  "non_ui_requirements": [{"id": "REQ-09", "why": "<reason>"}],
  "screens": [
    {"id": "SCR-01", "name": "<screen>", "j": ["J-01"], "req": ["REQ-03"], "depends_on": [],
     "states": {"loading": "drawn", "empty": "drawn", "error": "drawn",
                "stale": "n/a: <reason>", "offline": "n/a: <reason>", "permission": "drawn"}}
  ],
  "figjam": "<board link or null>",
  "open_questions": [{"id": "OQ-04", "proposed": false, "owner": "product-manager", "blocks": true}],
  "brief_confirmed": false,
  "handoff": {"stage": "write-ux-brief", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `sources`, `callouts` | `prayog-skills/references/sources.md`; the PRD is mandatory and `signed` |
| `journeys[].id` | a `J-{nn}` the PRD defines, copied as written |
| `ui_requirements`, `non_ui_requirements` | together every `REQ-{nn}` of the PRD, each once |
| `screens[]` | `id` is a local `SCR-{nn}`; `j` and `req` are non-empty; `depends_on` is a subset of `live-data`, `maps`, `offline` |
| `screens[].states` | each of the six states is `drawn` or `n/a: <reason>` |
| `figjam` | the board link, or `null` with a callout |
| `open_questions[]` | the PRD's `OQ-{nn}`, or a proposed next id with `proposed: true` |
| `brief_confirmed` | `false` until the PM's approving GitHub review on the brief PR; set by the next stage from that review, never by the author |
| `handoff` | `blocked` (PRD not signed or not ready), `needs-input` (a blocking `OQ` open), else `pass` |
