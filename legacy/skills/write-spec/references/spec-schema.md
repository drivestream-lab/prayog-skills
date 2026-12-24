# Spec, manifest and work-manifest

`/write-spec` writes three things in `docs/spec/{id}/`: `spec.md` (prose and
its manifest), `manifest.yaml` (the work-manifest the build lane loads) and,
when engineering decisions need the tech lead's answer, `questions.md`. ADR
files go to the profile's `adr_dir` ([adr.md](adr.md)). Build every example
from **this** PRD, this grounding and this repo.

## spec.md sections

| Section | Content |
|---|---|
| `behaviour` | One entry per in-scope REQ (from the grounding): `BEH-nn`, the REQ id, the behaviour in this repo's terms, its negative paths from the PRD |
| `interfaces` | One entry per contract this repo provides or consumes (grounding `contracts`): operation, request and response shape, errors, versioning; existing interfaces it changes |
| `data` | Entities, fields, ownership and lifetime this initiative adds or changes; migrations; what is kept and for how long (from the PRD's data flows) |
| `decisions` | Every engineering decision (`SDC-nn`) with its kind, disposition and rationale; ADR links for `adr-required`; risk, default and trigger for `deferred-with-default` |
| `acceptance-tests` | `ACT-nn`: one or more per in-scope REQ — given / when / then, and its proof: how it is shown to hold, in the team's words |
| `waves` | The waves and their tasks in prose: why this order, what each wave proves |
| `manifest` | One fenced `json` block (below) |

## spec manifest

```json
{
  "prd": "<id>",
  "grounding": "docs/grounding/<id>/report.md",
  "round": 1,
  "read": ["../<meta>/docs/prd/<id>.md", "docs/grounding/<id>/report.md"],
  "behaviour": [{"id": "BEH-01", "req": "REQ-01"}],
  "acceptance": [{"id": "ACT-01", "req": "REQ-01", "proof": "unit"}],
  "interfaces": [{"ctr": "CTR-01", "role": "provider", "operation": "<operation>"}],
  "decisions": [
    {"id": "SDC-01", "kind": "interface", "disposition": "spec-only", "refs": ["CTR-01"],
     "resolves": ["GRI-02"], "decision": "<the decision itself>", "rationale": "<why>", "q": "Q1"},
    {"id": "SDC-02", "kind": "adr", "disposition": "adr-required", "refs": ["REQ-01"],
     "decision": "<the decision itself>", "adr": "<adr_dir>/adr-0001-<slug>.md", "q": "Q2"},
    {"id": "SDC-03", "kind": "test-policy", "disposition": "deferred-with-default", "refs": ["REQ-02"],
     "decision": "<the decision itself>",
     "risk": "<risk>", "default": "<safe default>", "trigger": "<observable trigger>"}
  ],
  "traces": [{"req": "REQ-01", "behaviour": ["BEH-01"], "tasks": ["TSK-W1-01"], "acceptance": ["ACT-01"]}],
  "handoff": {"stage": "write-spec", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `round` | 1 on the first draft; bumped by each revision after review findings (`references/escalation.md`) |
| `grounding` | the grounding report: verdict `in`, outcome `pass` (`ungrounded-solution`) |
| `behaviour[]`, `acceptance[]` | ids defined in their sections; every in-scope REQ has at least one of each (`untraced-req`); `proof` names how each is shown to hold |
| `interfaces[]` | one per grounding contract with role `provider` or `consumer` (`missing-interface`) |
| `decisions[]` | every decision states `decision` — the decision itself, never just a pointer to an ADR (`bad-decision`). `kind` is a spec-lane `decision_kinds` key (a PM kind here is `misrouted`); `disposition` an `adr_disposition`. Every grounding `engineering` item is in some decision's `resolves` (`unresolved-item`). `adr-required` names its ADR file (which passes `prayog lint adr`) and the answered question `q` the tech lead decided (`unasked-owner-decision`); a decision a fact triggers (a `CTR-*` in `refs`, kind `data-model`, or `interface` while the PRD declares untrusted input or personal data) names its answered `q` whatever its disposition (`unasked-disposition`); `deferred-with-default` names `risk`, `default`, `trigger`; `spec-only` names `rationale` |
| `traces[]` | one per in-scope REQ: its behaviour, the tasks that implement it, its acceptance tests — all defined (`untraced-req`) |
| `handoff` | `pass` → `write-tests` |

## migration plan

For the kinds the contract names on `artifacts.migration-plan.kinds`, `docs/migration/{id}.md` beside the spec,
in the team's words (`missing-migration-plan`):

| Section | Content |
|---|---|
| `steps` | the order the data changes in, and what runs each step |
| `undo` | how each step is undone, or why it cannot be and what stands in for it |
| `check` | how the result is shown to be right, and who looks |

## manifest.yaml (work-manifest)

Written as **JSON** (JSON is valid YAML), so stdlib tools read it:

```json
{
  "apiVersion": "prayog/v1",
  "kind": "WorkManifest",
  "initiative": "<id>",
  "stamp": {"contract-version": "3", "skill": "write-spec", "lane": "spec", "role": "tech-lead"},
  "work": [
    {"wave": 1, "tasks": [
      {"id": "TSK-W1-01", "title": "<title>", "kind": "<work kind>",
       "implements": ["REQ-01"],
       "files": [{"path": "<source_root>/<file>", "action": "modify"}],
       "context": {"prd-sections": ["requirements"], "spec-sections": ["behaviour", "interfaces"],
                   "adrs": [], "code-paths": ["<source_root>/<file>"]},
       "depends_on": [],
       "exit": {"criteria": ["<observable result>"],
                "proof": {"kind": "unit", "command": "<command>", "expected": "<result>"}}}
    ]}
  ]
}
```

| Field | Rule |
|---|---|
| identity | `apiVersion: prayog/v1`, `kind: WorkManifest`, `initiative` is this id; `stamp` carries the contract stamp fields |
| `estimate` | (optional) this repo's work, best effort, `prayog-skills/references/manifest-core.md` § Shared fields (`malformed-weeks`) |
| task `id` | `TSK-W{wave}-{nn}`, unique; the ticket key is `{initiative}/{id}` |
| `implements` | in-scope REQ ids |
| `files` | `action` is a contract `file_action`; `modify`, `delete` and `inspect` paths exist in this repo or an earlier task creates them (an earlier wave, or listed before it in the same wave); `create` paths do not exist yet (`bad-file-action`) |
| `context` | what the builder loads, and only that: `spec-sections` exist in `spec.md`, `prd-sections` in the PRD, `code-paths` and `adrs` in this repo, or created by this task or an earlier one (`thin-context`) |
| `assumptions` | (optional; empty when the lane raised none and was handed none) the register: every assumption this paper rests on and every one handed to this lane, in the shape and with the closes `prayog-skills/references/assumptions.md` defines (`bad-register`, `assumption-unregistered`; the spec gate refuses one still open, `assumption-open-at-gate`) |
| `depends_on` | task ids in this or an earlier wave; no cycles (`bad-dependency`) |
| `exit` | at least one observable criterion; `proof`: its `kind` and `expected` in the team's words, and a `command` to run it or, for evidence that runs elsewhere or later (a rig, a schedule, a store review), `where` it runs and by which gate its result is in (`no-proof`) |

No ticket state on the manifest; state lives on tickets. After the spec gate
the work-manifest is protected: changing it reopens the spec.
