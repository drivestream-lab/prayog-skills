# UX review checklist — Phase 1 (ux-review)

> **Agents:** read this file and follow it. In Phase 1 `ux-review` is applied as
> a manual checklist (lane PRD REQ-48); from Phase 2 it becomes the
> `review-ux` skill, the judge of the ux lane.

## Job

Find what is wrong with a Phase 1 UX paper before a human gate acts on it. The
reviewer **judges**; it does not fix the paper, and it does not decide the gate.

**Role.** `ux-reviewer` (judge). Run **in a fresh context**: a new chat or a
sub-agent given only the files. The author's reasoning must not reach the
reviewer.

## Inputs

| Stage under review | Papers read |
|---|---|
| `intake` | `docs/prd/{id}.md`, `docs/ux/{id}/ux-brief.md`, index `docs/ux/{id}.md` |
| `lofi` | the brief, `docs/ux/{id}/prototype-manifest.md`, the Figma lo-fi frames, the index |
| `plan-ux-validation` | the brief, the prototype manifest, `docs/ux/{id}/test-plan.md`, the index |
| `synthesis` | the test plan, `docs/ux/{id}/validation-report.md`, the UX final report `docs/reports/{id}-UX-{report_name}-{version}.md`, session notes (by code), the index |
| `gate` | the validation report PR and its reviews |

## Rows

Rate each applicable row **Pass**, **Partial** or **Fail**, with located
evidence (a quote, a frame name, a table row). A row that does not apply to the
stage is `n/a` with a reason.

| Row | Check | Stages | Pass when |
|---|---|---|---|
| C01 | Entry | intake | the brief was written from a signed PRD with a passing readiness verdict |
| C02 | Actors and journeys | intake | every actor and every `J-{nn}` of the PRD appears, with the PRD's ids |
| C03 | UI requirements | intake | every UI-affecting `REQ-{nn}` appears; every non-UI REQ has a reason |
| C04 | Screen traceability | intake, lofi | every screen row names at least one `J-{nn}` and one `REQ-{nn}` |
| C05 | State matrix | intake | every screen marks each of the six states `drawn` or `n/a` with a reason |
| C06 | Flows and IA | intake | flows exist for every `J-{nn}`, as customer journey flowcharts on the `Customer Journey Flowcharts` page of the Figma file, or Mermaid with a callout when Figma is unavailable |
| C07 | Open questions | intake, synthesis | every product gap is an `OQ-{nn}` with owner, blocks and default; nothing assumed |
| C08 | Field-dependence flags | intake | every screen says whether its flows depend on live data, maps or offline behaviour |
| C09 | Brief confirmation | lofi | the PM's approving GitHub review on the brief PR exists before lo-fi started |
| C10 | Inventory coverage | lofi | one lo-fi frame per inventory screen, named after it |
| C11 | Greyscale discipline | lofi | every fill and stroke of the UI surfaces has equal red, green and blue values; no brand colour or imagery. Red open-issue annotation notes (`#D32F2F` / `#B71C1C`) are exempt; red used as UI styling still fails |
| C12 | State coverage | lofi | one state frame per state marked `drawn` |
| C13 | Prototype wiring | lofi, plan-ux-validation | every test task has a start link that opens on its first screen |
| C14 | Manifest completeness | lofi | file link, node link per frame, named version `Lo-fi round <n>` |
| C15 | HTML fallback | lofi | any HTML draft was carried into Figma as editable text and shape layers, or is recorded pending |
| C16 | REQ-50 | lofi, plan-ux-validation | every flow depending on live data, maps or offline behaviour names a coded or data-backed prototype for field testing, with the reason |
| C17 | Plan completeness | plan-ux-validation | tasks have scenario, trigger, success criteria; no task says how to do it |
| C18 | Session types | plan-ux-validation | at least one PDT session and one field session, with participant roles |
| C19 | Field states | plan-ux-validation | each drawn field state has a task or observation |
| C20 | REQ-51 | plan-ux-validation, synthesis | the recorded walkthrough fallback is defined; fallback sessions and their findings are flagged in the report |
| C21 | Participant codes | plan-ux-validation, synthesis | participants appear by role and code (`PDT-{nn}`, `FT-{nn}`); no names or contact details |
| C22 | Data | lofi, plan-ux-validation | prototype and test data are synthetic or anonymised |
| C23 | Sessions collected | synthesis | every session, including Figma comments, appears in one report |
| C24 | Finding quality | synthesis | every finding names screen, severity, a `J-{nn}` or `REQ-{nn}`, and a proposed change |
| C25 | One proposed outcome | synthesis | exactly one of go, iterate, no-go, with reasons |
| C26 | Iterate rules | lofi, synthesis | an iterate changes and re-tests only affected screens and tasks; a third iterate is escalated to the PM |
| C27 | Gate decision | synthesis, gate | left empty by the author; recorded only as the PM's GitHub review |
| C28 | Index | all | `docs/ux/{id}.md` lists every paper written so far with path, round and status |
| C29 | Canonical paths | all | papers sit under `docs/ux/{id}/` at their canonical names (the UX final report under `docs/reports/`, C36); no `-2`, `-revN` or dated copies |
| C30 | Manifest and stamp | all | each paper ends with a `## manifest` json block; frontmatter stamp has `lane: ux` and the authoring role |
| C31 | Journey flowcharts before design | intake, lofi | the `Customer Journey Flowcharts` page exists in the Figma file with one flowchart per `J-{nn}`, completed before the lo-fi / final UX design started |
| C32 | Artefacts in Figma | intake, lofi | journey flowcharts, interactive prototype, red open-issue notes and the `Gaps & Assumptions` page all live in the Figma file itself, not only in markdown |
| C33 | Red open-issue notes | lofi, synthesis | every open issue / unresolved `OQ-{nn}`, blocker, unverified dependency or PRD conflict affecting a screen has a visible red annotation note on that Figma screen; resolved issues have their note removed or marked resolved |
| C34 | Gaps & Assumptions page | intake, lofi, synthesis | a dedicated `Gaps & Assumptions` page exists inside the Figma file and matches the tracked gaps, assumptions and `OQ-{nn}` |
| C35 | End-to-End Persona Flow Review Gate | lofi | all interactive prototype screens are on one unified Figma page; 100% reachable; 0 dead ends and 0 broken links; screenshots show no clipping or incomplete screens; every persona's complete end-to-end flow is traced |
| C36 | Cross-lane UX final report | synthesis, gate | `docs/reports/{id}-UX-{report_name}-{version}.md` exists (e.g. `docs/reports/INIT-XXX-001-UX-handoff-v1.md`), is listed in the index, and contains all seven sections: `status-signoff` (status, ux-reviewer verdict, PM / `ux` gate signer signoff, left `pending` by the author), `input-hashes` (PRD, companion PRDs and impact maps with path, commit SHA and SHA-256), `figma-links` (design file URL, `fileKey`, unified single-page prototype URL, `Customer Journey Flowcharts` page, `Gaps & Assumptions` page, pinned named version ID), `completed-flows` (every `J-{nn}` / persona flow and the End-to-End Persona Flow Review Gate results), `open-issues` (unresolved `OQ-{nn}` and red-note issues with `SCR-{nn}`, owner and blocking), `gaps` (mirrored from the Figma `Gaps & Assumptions` page) and `handoff-envelope` (the `## handoff` block for the next lane) |

## Outcome (derived, never chosen)

| Facts | Result |
|---|---|
| any applicable row Fails | not ready |
| no Fail, at least one Partial | ready with fixes |
| every applicable row Pass or n/a | ready |

## Output — `docs/ux/{id}/review.md`

~~~markdown
---
contract-version: 3
skill: review-ux
skill-version: 3.0.0-rc.9
kind: <item kind>
repo: <owner/name>
role: ux-reviewer
lane: ux
act: judge
actor: <from stamp.py>
actor-type: <human | agent>
model: <from stamp.py>
---

# UX review: {id} — {stage}

## rows
| Row | Verdict | Evidence | What fails |
|---|---|---|---|

## recommendation
Result: ready / ready with fixes / not ready
Reasons: <numbered>

## manifest
```json
{
  "item": "{id}",
  "stage": "<intake | lofi | plan-ux-validation | synthesis | gate>",
  "sources": [],
  "callouts": [],
  "rows": [{"id": "C01", "verdict": "PASS", "evidence": "<quote>"}],
  "recommend": {"action": "pass", "result": "ready"},
  "handoff": {"stage": "review-ux", "outcome": "pass"}
}
```
~~~

`recommend.action` is `pass` for ready, and `findings` for ready with fixes or
not ready. Review reports are walk-time papers, dropped at closure.

## NON-NEGOTIABLE

1. Write only `docs/ux/{id}/review.md`.
2. Fresh context only.
3. Every applicable row has a verdict and located evidence.
4. The result follows the outcome table; never choose it.
5. Never fix the paper, and never record a gate decision.
