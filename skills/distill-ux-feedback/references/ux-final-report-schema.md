# UX final report schema (`docs/reports/{id}-UX-{report_name}-{version}.md`)

The UX final report is the ux lane's cross-lane handoff paper: the one file the
next lane (the contract lane, `write-contract`; the spec lane when the item has
no contracts) reads to know what the UX lane delivered, from which PRD, in which
Figma version, what is still open, and what it assumes. It **extends** the
repo's report shape — the frontmatter stamp of every paper (`delivery-contract.yaml`
`stamp.fields`), the `sources` / `callouts` manifest fields of
`prayog-skills/references/sources.md`, the shared `## manifest` block of
`prayog-skills/references/manifest-core.md`, and the trailing `## handoff`
envelope of the meta repo's `prd/reports/` reports — and adds the seven
sections the next lane needs.

It does **not** replace the lane paper `docs/ux/{id}/validation-report.md`:
that stays the round-by-round feedback synthesis the PM decides from. The final
report summarises the lane's result for readers outside the lane.

## Path and naming

| Part | Rule |
|---|---|
| folder | `docs/reports/` in the meta repo |
| `{id}` | the item id, `INIT-{PRODUCT}-{NNN}` (e.g. `INIT-XXX-001`) |
| `UX` | the lane marker, always uppercase `UX` |
| `{report_name}` | lowercase kebab-case name of the report; default `handoff` (e.g. `validation` when it reports one validation round) |
| `{version}` | `v1`, `v2`, …; a new version is written when the report changes after the next lane has read it (an iterate round, a send-back); otherwise the current version is overwritten |
| example | `docs/reports/INIT-XXX-001-UX-handoff-v1.md` |

The contract declares it as artifact `ux-final-report`:
`docs/reports/{id}-UX-{report_name}-{version}.md`, `walk-time`, dropped at
`closure` — so it stays on the branch through the `ux` gate and every later
lane, and leaves only when the item closes.

## When it is written

| Moment | Who | What |
|---|---|---|
| `distill-ux-feedback` finishes a round | ux-researcher | writes the report; **Status** is `proposed-go`, `proposed-iterate` or `proposed-no-go`; the signoff rows stay `pending` |
| `review-ux` at `synthesis` / `gate` | ux-reviewer | checks it (`C36`); records its verdict in **Status & Signoff** only by reference to `docs/ux/{id}/review.md` — it never edits the report |
| the PM records the decision / signs the `ux` gate | product-manager | the signoff rows are filled from the PM's GitHub review (login, review link, date); status becomes `signed-go`, `signed-iterate` or `signed-no-go` |

The author never fills a signoff row itself.

## Frontmatter (the contract stamp, unchanged)

```yaml
---
contract-version: 3
skill: distill-ux-feedback
skill-version: 3.0.0-rc.10
kind: <item kind>
repo: <owner/name>
role: ux-researcher
lane: ux
act: author
actor: <from stamp.py>
actor-type: <human | agent>
contributors: []
model: <from stamp.py>
---
```

## Header (as the meta repo's `prd/reports/` reports)

```markdown
# UX Final Report — {id} — {report_name} {version}

**Initiative:** {id}
**Lane:** ux
**Report:** docs/reports/{id}-UX-{report_name}-{version}.md
**Report version:** {version} (previous: <path or none>)
**Generated on:** <YYYY-MM-DD>
**Used by:** the next lane (contract / spec)
```

## Sections

All seven sections are required, in this order, followed by `## callouts`,
`## manifest` and `## handoff`.

| Section | Holds |
|---|---|
| `## status-signoff` | **Status** (`proposed-go`, `proposed-iterate`, `proposed-no-go`, `signed-go`, `signed-iterate`, `signed-no-go`); round; table: role (ux-researcher author, ux-reviewer verdict, product-manager decision, design-decider `ux` gate sign), who (login), verdict, GitHub review link, date — signoff rows `pending` until the human acts |
| `## input-hashes` | table: input (PRD, companion PRD, impact map, outline), canonical path, commit SHA (full), SHA-256 of the file content (`sha256:<hex>`, as the solution-design repo's impact maps record `source_prd_digest`), status (`signed` / `unsigned` / `stale`) |
| `## figma-links` | table: design file URL, `fileKey`, unified single-page interactive prototype URL, `Customer Journey Flowcharts` page link, `Gaps & Assumptions` page link, pinned named version (title and version ID) |
| `## completed-flows` | table: `J-{nn}`, persona, screens (`SCR-{nn}`), states drawn, status (complete / partial); plus the End-to-End Persona Flow Review Gate results (unified page, reachable / total, dead ends, broken links, screenshot issues, personas traced) |
| `## open-issues` | table: `OQ-{nn}` or issue, `SCR-{nn}`, red note node link, owner, blocks (`J-{nn}` / `REQ-{nn}` / next lane), blocking (yes / no) |
| `## gaps` | table: gap or working assumption (mirrored from the Figma `Gaps & Assumptions` page), source (`OQ-{nn}`, PRD, validation), assumption made, impact on the next lane, status |
| `## handoff-envelope` | the next lane's reading of the envelope: next lane and step, what it may rely on, what it must not assume, pointers to the contract / spec inputs |
| `## callouts` | upstream not as it should be |
| `## manifest` | the json below (extends the validation report manifest fields) |
| `## handoff` | the yaml envelope below (the meta repo `prd/reports/` handoff shape, extended for the next lane) |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "report": "handoff",
  "report_version": "v1",
  "previous_report": null,
  "sources": [
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/{id}.md", "commit": "<full sha>", "sha256": "sha256:<hex>", "status": "signed"},
    {"artifact": "ux-validation", "repo": "<design-repo>", "path": "docs/ux/{id}/validation-report.md", "commit": "<full sha>", "status": "unsigned"},
    {"artifact": "ux-prototype", "repo": "<design-repo>", "path": "docs/ux/{id}/prototype-manifest.md", "commit": "<full sha>", "status": "unsigned"},
    {"artifact": "ux-review", "repo": "<design-repo>", "path": "docs/ux/{id}/review.md", "commit": "<full sha>", "status": "unsigned"}
  ],
  "callouts": [],
  "status": "proposed-go",
  "round": 1,
  "signoff": [
    {"role": "ux-reviewer", "who": null, "verdict": null, "review": null},
    {"role": "product-manager", "who": null, "verdict": null, "review": null},
    {"role": "design-decider", "who": null, "verdict": null, "review": null}
  ],
  "figma": {
    "file": "<design url>", "file_key": "<fileKey>", "prototype": "<unified prototype url>",
    "journey_page": "<node link>", "gaps_page": "<node link>",
    "version_title": "Lo-fi round 1", "version_id": "<named version id>"
  },
  "completed_flows": [{"j": "J-01", "persona": "<persona>", "screens": ["SCR-01"], "status": "complete"}],
  "persona_flow_gate": {"unified_page": true, "reachable": 23, "total": 23, "dead_ends": 0, "broken_links": 0, "personas_traced": ["<persona>"]},
  "open_issues": [{"id": "OQ-01", "scr": ["SCR-02"], "note": "<red note node link>", "owner": "<role>", "blocks": ["J-01"], "blocking": false}],
  "gaps": [{"gap": "<gap or assumption>", "source": "OQ-02", "assumption": "<working assumption>", "impact": "<next-lane impact>", "status": "open"}],
  "handoff": {"stage": "distill-ux-feedback", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `sources[].sha256` | required on every PRD, companion PRD and impact map row; `sha256:` + lowercase hex of the file bytes at `commit` |
| `status` | one of the six values in § Sections; `signed-*` only after the PM's GitHub review |
| `signoff[]` | `who`, `verdict` and `review` are `null` until that person acts; never filled by the author |
| `figma.version_id` | the pinned named version the next lane builds from |
| `completed_flows[]` | every PRD `J-{nn}`; a flow not completed is `partial` and appears in `open_issues` or `gaps` |
| `open_issues[]` | every unresolved `OQ-{nn}` and every red open-issue note still on a Figma screen |
| `gaps[]` | mirrors the Figma `Gaps & Assumptions` page |

## Handoff envelope (`## handoff`)

```yaml
handoff:
  stage: distill-ux-feedback
  outcome: pass
  artifact:
    path: docs/reports/{id}-UX-{report_name}-{version}.md
  status: proposed-go
  figma_version_id: "<named version id>"
  inputs:
    - path: docs/prd/{id}.md
      commit: "<full sha>"
      sha256: "sha256:<hex>"
  completed_flows: [J-01, J-02]
  open_issues: [OQ-01]
  gaps: 2
  next_lane: contract
  next_candidates:
    - write-contract
  blockers: []
  human_checkpoint: true
```

| Key | Rule |
|---|---|
| `outcome` | as the validation report: `blocked`, `needs-input` or `pass` |
| `status` | equals manifest `status` |
| `inputs` | the PRD and every companion PRD / impact map with commit and SHA-256 |
| `next_lane` | `contract`, or `spec` when the item has no contracts |
| `human_checkpoint` | `true` until the `ux` gate is signed |
