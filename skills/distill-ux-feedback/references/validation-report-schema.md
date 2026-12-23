# Validation report schema (`docs/ux/{id}/validation-report.md`)

The validation report collects every session's feedback into one place and
proposes exactly one outcome for the PM to record on GitHub.

## Sections

| Section | Holds |
|---|---|
| `## summary` | round, sessions held, findings by severity, proposed outcome |
| `## sessions` | table: session type, codes with roles, tasks, prototype route, fallback used |
| `## findings` | table: UXF-nn, finding, severity, frequency, session type, SCR-nn, J-nn or REQ-nn, proposed change, evidence (by code), fallback |
| `## open-questions` | OQ-nn raised by scope mismatches, for the PM |
| `## coverage` | table: task / REQ-nn, observations, note |
| `## proposed-outcome` | **Proposed:** go, iterate or no-go; reasons citing findings; affected screens and tasks (iterate); iterate count before this round; escalation (third iterate) |
| `## gate-decision` | decision, recorded by, GitHub review link — left empty for the PM |
| `## callouts` | upstream not as it should be |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "test-plan", "repo": "<design-repo>", "path": "docs/ux/{id}/test-plan.md", "commit": "<full sha>", "status": "unsigned"}
  ],
  "callouts": [],
  "round": 1,
  "sessions": [{"type": "field", "codes": ["FT-01", "FT-02"], "fallback": false}],
  "findings": [
    {"id": "UXF-01", "severity": "major", "frequency": "2/3", "codes": ["FT-01", "FT-02"],
     "scr": ["SCR-02"], "affects": ["J-01"], "proposed_change": "<change>", "fallback": false}
  ],
  "open_questions": [],
  "proposed_outcome": "iterate",
  "affected_screens": ["SCR-02"],
  "affected_tasks": ["T-02"],
  "prior_iterates": 0,
  "escalated": false,
  "gate_decision": null,
  "handoff": {"stage": "distill-ux-feedback", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `findings[].severity` | `blocker`, `major`, `minor` or `note` |
| `findings[].affects` | at least one `J-{nn}` or `REQ-{nn}` |
| `findings[].codes` | participant codes only |
| `proposed_outcome` | exactly one of `go`, `iterate`, `no-go` |
| `escalated` | `true` when a third iterate would otherwise start |
| `gate_decision` | `null` until the PM's GitHub review; then `go`, `iterate` or `no-go`, recorded by the PM, never by the author |
| `handoff` | `blocked`, `needs-input` or `pass` as in SKILL.md ` Outcome |

## Cross-lane UX final report

This validation report is the lane paper the PM decides from. Alongside it,
`distill-ux-feedback` writes the cross-lane UX final report
`docs/reports/{id}-UX-{report_name}-{version}.md` for the next lane, to
[ux-final-report-schema.md](ux-final-report-schema.md): status and signoff,
PRD input hashes, Figma links, completed flows summary, open issues, gaps and
the handoff envelope. The final report summarises this report; it does not
replace it.
