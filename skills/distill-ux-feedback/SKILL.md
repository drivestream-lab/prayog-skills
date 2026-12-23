---
name: distill-ux-feedback
description: >-
  Turn PDT validation and field-testing notes and Figma comments into one
  validation report: findings by severity and frequency, cited by participant
  code, each naming its screen, the J-nn or REQ-nn it affects and a proposed
  change, with REQ-51 fallback sessions flagged, and exactly one proposed
  outcome (go, iterate or no-go) for the PM to decide on the GitHub PR.
  Writes docs/ux/{id}/validation-report.md, the cross-lane UX final report
  docs/reports/{id}-UX-{report_name}-{version}.md for the next lane, and
  updates the UX index docs/ux/{id}.md. Never records the gate decision itself and never invents
  findings. One skill for a person and an agent.
disable-model-invocation: true
---

# Feedback synthesis

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn raw session notes into a report the PM can decide from: what broke, how
often, for whom (by code), on which screen, which journey or requirement it
affects, and **exactly one proposed outcome** with its reasons. The PM decides
on GitHub; this skill proposes.

**Lane and role.** ux lane; role `ux-researcher` (author).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

**Contracts (read, do not fork):** `prayog-skills/references/manifest-core.md`,
`sources.md`, `next-step.md`; the lane PRD's ids `J-{nn}`, `OQ-{nn}`,
`REQ-{nn}`; local labels `SCR-{nn}` (screens) and `UXF-{nn}` (findings).

## Base skills (vendored)

Load the curated community research-synthesis and usability-analysis skills (pinned and reviewed in `skills/community/registry.yaml`):

- `skills/community/usability-test-analysis/SKILL.md` — severity grading, task metrics, and evidence-backed findings
- `skills/community/discovery-research-synthesis/SKILL.md` — cross-session clustering and recommendation framing

## Persona guardrails (ux-researcher)

- **Do** back every finding with participant codes, located evidence, screen id, severity, `J-{nn}` or `REQ-{nn}`, and a proposed change.
- **Do** flag all REQ-51 recorded-walkthrough fallback sessions and findings (`fallback: true`) so their evidence weight stays explicit.
- **Do** recommend exactly one outcome (`go`, `iterate`, or `no-go`) with reasons, leaving the gate decision empty for the human PM GitHub review.
- **Don't** include participant names/contact details, invent sessions or quotes, or silently loop past a second iterate (a third iterate escalates to the PM).

## Inputs

| Input (contract `steps.distill-ux-feedback.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |
| `ux-brief` (`docs/ux/{id}/ux-brief.md`) | yes | the ux lane branch |
| `ux-prototype` (`docs/ux/{id}/prototype-manifest.md`) | yes | the ux lane branch |
| `ux-test-plan` (`docs/ux/{id}/test-plan.md`) | yes | the ux lane branch |
| PDT and field session notes (files the owner or facilitator points to) | context | as given |
| Figma comments on the lo-fi prototype (`get_comments`), when any | context | Figma |
| earlier `docs/ux/{id}/validation-report.md` rounds (to count iterates) | context | the ux lane branch, git history |
| the index `docs/ux/{id}.md` | context | the ux lane branch |
| companion PRDs the signed PRD cites | context | the meta repo's integration branch |
| the impact map the signed PRD cites | context | the solution-design repo's integration branch |
| an earlier UX final report `docs/reports/{id}-UX-{report_name}-{version}.md` | context | the ux lane branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream. Record each in `sources` and anything not as it should be in `callouts`.

## Sequence

1. **Resolve `{id}`** as in `write-ux-brief`.
2. **Entry check.** If no session notes exist, refuse `no-session-notes`;
   never write a report from expectation.
3. **Strip identity.** Replace any participant name or contact detail in the
   notes with the participant's code (`PDT-{nn}`, `FT-{nn}`) before quoting
   (REQ-46).
4. **Collect.** Bring every session, including Figma comments, into one report;
   each session appears with participant role, tasks and results (REQ-16).
5. **Findings.** Group observations into findings `UXF-{nn}`. Each finding
   names its screen (`SCR-{nn}`), its severity, the `J-{nn}` or `REQ-{nn}` it
   affects, and a proposed change (REQ-17), plus frequency (codes that hit it
   over codes in that session type), session type, and evidence (short quotes
   or observations by code). Severity:
   - **blocker** — a participant cannot complete a task, or a safety or
     compliance issue;
   - **major** — completed with significant difficulty or a wrong turn;
   - **minor** — friction that did not stop the task;
   - **note** — a preference or idea.
   A finding that shows a scope mismatch with the PRD becomes an `OQ-{nn}`
   for the PM, not a design change.
6. **Fallback flag.** Sessions whose notes are marked
   `fallback: recorded-walkthrough` are flagged in the sessions table, and
   their findings carry `fallback: true`; they show reactions, not hands-on
   completion (REQ-51).
7. **Coverage.** List tasks and UI-affecting `REQ-{nn}` with no observations.
8. **Propose exactly one outcome** (REQ-18):
   - **go** — no open blocker, and majors are accepted or fixed;
   - **iterate** — blockers or majors a lo-fi change can fix; name the affected
     screens and tasks for the next round (REQ-20);
   - **no-go** — the flow or the PRD's intent needs rethinking; back to the
     brief or the PRD.
   If this round would be the **third iterate**, do not propose iterate:
   record the escalation and recommend that the PM decides (REQ-21).
8a. **Update the Figma artefacts.** When Figma is writable, bring the item's
   Figma file in line with the feedback: update the `Gaps & Assumptions` page
   inside the Figma file with gaps, assumptions or `OQ-{nn}` that validation
   resolved or uncovered; remove or mark resolved the red open-issue notes on
   screens whose issue the feedback settled; and add a red annotation note
   (`#D32F2F` / `#B71C1C`, a permitted exception to greyscale lo-fi) on every
   screen where feedback uncovered a new open issue. Record what changed, with
   node links, in the report. If Figma is not writable, list the pending
   Figma updates in `callouts`.
9. **Write** `docs/ux/{id}/validation-report.md` to
   [references/validation-report-schema.md](references/validation-report-schema.md),
   overwriting the canonical path. Leave **gate decision** empty.
9a. **Write the UX final report** `docs/reports/{id}-UX-{report_name}-{version}.md` to
   [references/ux-final-report-schema.md](references/ux-final-report-schema.md).
   `{report_name}` is `handoff` unless the PM names another report; `{version}`
   is `v1` for the first report, and the next `v{n}` when the previous version
   was already read by the next lane (an iterate round or a send-back);
   otherwise overwrite the current version. It extends the repo's report shape
   (stamp frontmatter, `sources` / `callouts`, trailing `## manifest` and
   `## handoff`) and carries all seven sections: **status-signoff** (status
   `proposed-go` / `proposed-iterate` / `proposed-no-go` from step 8; signoff
   rows `pending` for the ux-reviewer, the PM and the `ux` gate signer),
   **input-hashes** (PRD, companion PRDs and impact maps: canonical path, full
   commit SHA, `sha256:<hex>` of the file content), **figma-links** (design
   file URL, `fileKey`, unified single-page prototype URL, `Customer Journey
   Flowcharts` page, `Gaps & Assumptions` page, pinned named version ID),
   **completed-flows** (every `J-{nn}` and persona, screens, and the
   End-to-End Persona Flow Review Gate results), **open-issues** (every
   unresolved `OQ-{nn}` and red open-issue note, with `SCR-{nn}`, owner and
   blocking), **gaps** (mirrored from the Figma `Gaps & Assumptions` page) and
   **handoff-envelope** (the `## handoff` block for the next lane). Compute
   hashes with `git rev-parse` and `shasum -a 256` (or `sha256sum`); never
   type them from memory. The lane paper `docs/ux/{id}/validation-report.md`
   stays as it is; the final report summarises it for the next lane.
10. **Update the index** `docs/ux/{id}.md`: set the `validation-report` row
    (round, proposed outcome, gate decision `pending`), add or update the
    `ux-final-report` row with the report path and version, and set the
    current stage to `distill-ux-feedback`.
11. **Self-check** with [../review-ux/references/ux-review-checklist.md](../review-ux/references/ux-review-checklist.md),
    stage `synthesis`.
12. **Hand to the gate.** The outcome takes effect only when the PM records
    go, iterate or no-go as a GitHub review on the validation report PR
    (REQ-19). Never record or imply the decision yourself.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| no session notes | `failed` (nothing written) |
| notes missing for a planned session type | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

The proposed **go / iterate / no-go** is a product decision, not a handoff
outcome; it is never written into `handoff.outcome`.

## Checks

| Check | Refuses |
|---|---|
| entry | no session notes |
| identity | a participant name or contact detail in the report |
| findings | a finding without screen, severity, a `J-{nn}` or `REQ-{nn}`, proposed change or evidence by code |
| sessions | a planned session missing from the report |
| fallback | a `recorded-walkthrough` session or its findings not flagged |
| outcome | zero or more than one proposed outcome; iterate proposed on a third iterate |
| gate | a gate decision filled in by the author |
| sections | a schema section missing; the index not updated |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | distill-ux-feedback |
| skill-version | 3.0.0-rc.10 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | ux-researcher |
| lane | ux |
| act | author |
| actor | from `prayog stamp` (never typed) |
| actor-type | from `prayog stamp`: human or agent |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper, as logins |
| model | from `prayog stamp --model <id>`; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/ux/{id}/validation-report.md`, the UX final report `docs/reports/{id}-UX-{report_name}-{version}.md`, the index `docs/ux/{id}.md`, and the item's Figma file (`Gaps & Assumptions` page and red open-issue notes).
2. Every finding cites participant codes and evidence; never invent findings.
3. No names or contact details in the report.
4. Every finding names screen, severity, a `J-{nn}` or `REQ-{nn}`, and a proposed change.
5. Fallback-session findings are flagged.
6. Propose exactly one outcome; leave the gate decision empty for the PM.
7. A third iterate goes to the PM, not back to lo-fi.
8. Overwrite the canonical path; no sibling revisions. The UX final report gets a new `{version}` only when the next lane has already read the previous one.
9. The UX final report carries all seven sections (status-signoff, input-hashes, figma-links, completed-flows, open-issues, gaps, handoff-envelope); its signoff rows stay `pending` for the humans.
