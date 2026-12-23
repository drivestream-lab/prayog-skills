---
name: review-ux
description: >-
  Judge the Phase 1 UX lane papers (brief, lo-fi prototype manifest, validation
  plan, and feedback synthesis report) in a fresh context against the 36-check
  UX review checklist (C01-C36), HCI heuristics, failure-path coverage, and
  WCAG accessibility baselines. Writes docs/ux/{id}/review.md in the solution-design repo.
  One skill for a person and an agent.
disable-model-invocation: true
---

# Review UX

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Find what is wrong with the UX lane's papers before a human gate acts on them.
The reviewer **judges**; it does not edit the author's papers, and it does not
decide the human PM gate.

Run **in a new chat or a sub-agent given only the files**: the author's
reasoning must not reach the judge.

**Lane and role.** ux lane; role `ux-reviewer` (judge).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

**Contracts (read, do not fork):**

- Prompt layers and manifest: `prayog-skills/references/prompt-architecture.md`, `prayog-skills/references/manifest-core.md`
- Sources and callouts: `prayog-skills/references/sources.md`
- Escalation and accepted rows: `prayog-skills/references/escalation.md`
- Start and end of a run: `prayog-skills/references/next-step.md`
- Ids: `prayog-skills/references/ids.md` (keeps `J-{nn}` / `JRN-{nn}`, `OQ-{nn}` / `OPQ-{nn}`, `REQ-{nn}`, `CAP-{nn}`, local `SCR-{nn}`)

## Base skills (vendored)

Load the curated community review, HCI critique, and accessibility audit skills (pinned and reviewed in `skills/community/registry.yaml`):

- `skills/community/design-review/SKILL.md` — structured design critique and defect taxonomy
- `skills/community/heuristic-evaluation/SKILL.md` — Nielsen heuristic evaluation
- `skills/community/wireframe-critic/SKILL.md` — lo-fi wireframe structure and hierarchy critique
- `skills/community/heuristic-eval/SKILL.md` — HCI heuristic inspection
- `skills/community/failure-path-audit/SKILL.md` — error, empty, offline, and recovery path audit
- `skills/community/state-model/SKILL.md` — state-matrix completeness verification
- `skills/community/accessibility-precheck/SKILL.md` — early wireframe and flow accessibility precheck
- `skills/community/accessibility-audit/SKILL.md` — WCAG 2.2 AA conformance grading, checklist, and audit patterns
- `skills/community/impeccable/SKILL.md` (`upstream/reference/critique.md` and `critique-rubric.md`) — craft-floor critique rubric

## Persona guardrails (ux-reviewer)

- **Do** run in a fresh context reading only the committed files, Figma links, and index — never the author's scratch reasoning.
- **Do** grade every applicable row of `references/ux-review-checklist.md` (`C01`–`C36`) as `Pass`, `Partial`, `Fail`, or `n/a` with located evidence (quote, frame name, or table row).
- **Do** open the item's Figma file and inspect it directly for the Figma artefact checks: customer journey flowcharts, red open-issue notes, the `Gaps & Assumptions` page, and the End-to-End Persona Flow Review Gate.
- **Do** verify REQ-50 (coded/data-backed prototype for live data, maps, or offline flows), REQ-51 (fallback session flagging), greyscale lo-fi discipline, and participant-code privacy.
- **Don't** edit `ux-brief.md`, `prototype-manifest.md`, `test-plan.md`, or `validation-report.md` directly; return findings to the authoring step.
- **Don't** sign or decide the `ux` gate; the human PM signs the gate on the GitHub PR.

## Inputs

| Input (contract `steps.review-ux.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |
| `ux` (`docs/ux/{id}.md`) | yes | the ux lane branch |
| `ux-brief` (`docs/ux/{id}/ux-brief.md`) | yes | the ux lane branch |
| `ux-final-report` (`docs/reports/{id}-UX-{report_name}-{version}.md`) | no | the ux lane branch |
| the prototype manifest (`docs/ux/{id}/prototype-manifest.md`) | context | the ux lane branch |
| the validation plan (`docs/ux/{id}/test-plan.md`) | context | the ux lane branch |
| the validation report (`docs/ux/{id}/validation-report.md`) | context | the ux lane branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream. Record each in `sources` with its commit and status, and anything not as it should be in `callouts`.

### Read scope

Read only the files in the table above, `references/ux-review-checklist.md`, the vendored base skills, `prayog-skills/references/*`, and `delivery-contract.yaml`. Other initiatives' papers and transcripts are out of scope.

## Sequence

1. **Resolve the item and stage.** Take `{id}` and the stage under review (`intake`, `lofi`, `plan-ux-validation`, `synthesis`, or `gate`; default `synthesis` when all four papers exist).
2. **Load the checklist.** Read `references/ux-review-checklist.md` (`C01`–`C36`) and apply the relevant vendored reviewer base skills for that stage.
3. **Inspect every applicable row.** Grade each row `Pass`, `Partial`, `Fail`, or `n/a` (with reason) and cite located evidence for every verdict.
3a. **Figma artefact gate (stages `intake`, `lofi` and later).** Open the item's Figma file and verify:
   1. **Journey flowcharts first** (`C31`): the `Customer Journey Flowcharts` page exists **in Figma** with one flowchart per `J-{nn}`, and it was completed before the final UX design (compare the Figma version history / named versions with when the lo-fi or hi-fi frames were built).
   2. **All artefacts in Figma** (`C32`): the journey flowcharts, the interactive prototype, the red open-issue notes and the `Gaps & Assumptions` page all live **in the Figma file itself**, not only in markdown.
   3. **Red open-issue notes** (`C33`): every open issue / unresolved `OQ-{nn}` affecting a screen has a visible **red annotation note** on that Figma screen. Red open-issue annotation notes are **exempt** from the locked-greyscale UI check (`C11`); UI components and chrome must still be 100% greyscale.
   4. **Gaps & Assumptions page** (`C34`): a dedicated `Gaps & Assumptions` page exists inside the Figma file and matches the gaps, assumptions and open questions tracked in the brief and later papers.
   5. **End-to-End Persona Flow Review Gate** (`C35`): all interactive prototype screens are on one unified Figma page; 100% of frames are reachable with 0 dead ends and 0 broken links; rendered screenshots show no clipping or incomplete screens; and every persona's complete end-to-end flow has been traced.
4. **Check privacy and governance.** Verify zero participant PII, synthetic/anonymised data only, canonical paths under `docs/ux/{id}/`, up-to-date `docs/ux/{id}.md` index, and valid `## manifest` + stamp frontmatter on every paper.
3b. **Cross-lane report gate (stages `synthesis` and `gate`).** Check `C36`: the UX final report
   `docs/reports/{id}-UX-{report_name}-{version}.md` exists, is indexed in `docs/ux/{id}.md`, and contains all
   seven sections — `status-signoff`, `input-hashes` (PRD, companion PRDs and impact maps with commit SHA
   and SHA-256), `figma-links` (design file, `fileKey`, unified prototype, journey flowcharts page,
   `Gaps & Assumptions` page, pinned named version ID), `completed-flows`, `open-issues`, `gaps` and
   `handoff-envelope` — and its signoff rows were not filled by the author
   (`skills/distill-ux-feedback/references/ux-final-report-schema.md`).
5. **Derive the outcome** (never chosen by gut feel):

| Facts | `recommend.action` |
|---|---|
| any applicable row is `Fail` | `findings` |
| no `Fail`, at least one `Partial` | `findings` (ready with fixes) |
| all applicable rows `Pass` (or `ACCEPTED` with owner sign-off in callouts) | `pass` |

At the loop's cap (contract `steps.review-ux.loop`), raise an escalation question (kind `ux-escalation`, `prayog-skills/references/escalation.md`).

6. **Write `docs/ux/{id}/review.md`** with frontmatter stamp, stage summary, `C01`–`C36` table with located evidence, findings list (naming the owning step to fix each finding), and the trailing `## manifest` json block. On `pass`, populate `handoff.forge` with the UX PR's title, body, and branch (`ux-pr-action`); the review is its first comment.
7. **Stamp** via `prayog stamp`. End the run as `prayog-skills/references/next-step.md` § End defines.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| any applicable row is `Fail` or `Partial` | `findings` |
| all applicable rows `Pass` (or `ACCEPTED` with owner sign-off in callouts) | `pass` |

## Checks

| Check | Refuses |
|---|---|
| sources | missing PRD or UX papers for the stage; unstamped or uncalled-out unsigned source |
| rows | any applicable row `C01`–`C36` missing a verdict or located evidence |
| privacy | any participant name or contact detail in a reviewed paper |
| outcome | `recommend.action` disagreeing with the graded rows |

## Stamp

Write these fields in the frontmatter of `docs/ux/{id}/review.md`. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-ux |
| skill-version | 3.0.0-rc.10 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | ux-reviewer |
| lane | ux |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper, as logins; none of them signs it |
| model | from `prayog stamp --model <id>`; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/ux/{id}/review.md`; never edit the author's papers.
2. Run in a fresh context given only the files.
3. Grade every applicable row `C01`–`C36` with located evidence; derive `recommend.action` strictly from the rows.
4. Check the Figma artefact gate (`C31`–`C35`) in the Figma file itself, and at `synthesis`/`gate` the cross-lane UX final report (`C36`); red open-issue notes never fail the greyscale check, but red UI styling does.
5. Never approve or sign the `ux` gate; the human PM decides the gate on the GitHub PR.
6. Overwrite the canonical path `docs/ux/{id}/review.md`; no sibling revisions.
