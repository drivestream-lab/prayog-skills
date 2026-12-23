---
name: plan-ux-validation
description: >-
  Write the test plan for PDT validation and field testing of the lo-fi
  prototype: task scenarios traced to J-nn and REQ-nn, success criteria,
  participant types recorded by code (never names), field conditions, the
  prototype route per field session (clickable Figma by default, coded or
  data-backed when a flow depends on live data, maps or offline behaviour,
  REQ-50), the recorded walkthrough fallback (REQ-51), and the synthetic
  data check. Writes docs/ux/{id}/test-plan.md and updates the UX index
  docs/ux/{id}.md. Does not run sessions and never invents participants. One
  skill for a person and an agent.
disable-model-invocation: true
---

# Validation plan

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Give the facilitator and the PM one plan that says **what is tested, on which
prototype, with whom (by code), under which field conditions, how success is
judged, and what happens if a participant cannot run the prototype**. The plan
prepares sessions; people run them.

**Lane and role.** ux lane; role `ux-researcher` (author).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

**Contracts (read, do not fork):** `prayog-skills/references/manifest-core.md`,
`sources.md`, `next-step.md`; the lane PRD's ids `J-{nn}`, `OQ-{nn}`,
`REQ-{nn}`; local labels `SCR-{nn}` (screens) and task labels `T-{nn}`.

## Base skills (vendored)

Load the curated community usability-testing and field-study skills (pinned and reviewed in `skills/community/registry.yaml`):

- `skills/community/research-planning/SKILL.md` — study design and sampling
- `skills/community/usability-moderation/SKILL.md` — task scripting and moderation protocol
- `skills/community/synthetic-user-testing/SKILL.md` — dry-run task sanity checks (never a substitute for human sessions)
- `skills/community/usability-testing/SKILL.md` — task success criteria and observation structure
- `skills/community/usability-test-plan/SKILL.md` — structured test-plan sections and metrics
- `skills/community/synthetic-users/SKILL.md` — synthetic rehearsal discipline
- `skills/community/field-study-planner/SKILL.md` — field-session logistics and environmental constraints
- `skills/community/representative-task-writer/SKILL.md` — non-leading scenario and trigger writing

## Persona guardrails (ux-researcher)

- **Do** include at least one PDT session and one field session, using anonymous participant codes (`PDT-{nn}`, `FT-{nn}`) only.
- **Do** write non-leading task scenarios with clear triggers, success criteria, and verified prototype start links.
- **Do** define the REQ-51 recorded walkthrough fallback and require coded/data-backed prototypes for REQ-50 flows in field testing.
- **Don't** put participant names or contact details in repo files, or tell participants which button to click in a task prompt.
- **Don't** treat synthetic rehearsal runs as human validation evidence.

## Inputs

| Input (contract `steps.plan-ux-validation.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`): acceptance criteria | yes | the meta repo's integration branch |
| `ux-brief` (`docs/ux/{id}/ux-brief.md`) | yes | the ux lane branch |
| `ux-prototype` (`docs/ux/{id}/prototype-manifest.md`) | yes | the ux lane branch |
| the previous `docs/ux/{id}/validation-report.md` (iterate round) | context | the ux lane branch |
| an earlier `docs/ux/{id}/test-plan.md` and the index `docs/ux/{id}.md` (rerun) | context | the ux lane branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream. Record each in `sources` and anything not as it should be in `callouts`.

## Sequence

1. **Resolve `{id}`** as in `write-ux-brief`.
2. **Entry check.** The prototype manifest must exist with
   `figma.status: written`. Otherwise refuse `prototype-not-ready`.
3. **Tasks.** Write one task per `J-{nn}` (and per major flow within it): a
   scenario in the participant's words with its trigger, the start link from
   the manifest, the `J-{nn}` and `REQ-{nn}` it covers, and success criteria
   from the PRD's acceptance criteria. A task never tells the participant how
   to do it (REQ-13). Every UI-affecting `REQ-{nn}` is covered by a task or
   listed as not testable at lo-fi with a reason. On an iterate round, list
   only the tasks affected by the changed screens (REQ-20).
4. **Sessions.** Plan at least one **PDT validation** session (product and
   delivery team) and one **field testing** session with target users
   (REQ-14). For each: goal, facilitator, target number of participants
   (lane PRD OQ-05 default: 3 to 5 field users), device and setting, and what
   is recorded (observations, task completion, quotes, Figma comments).
5. **Field states.** For each field state drawn in the brief's state matrix
   (stale or delayed data, offline device, slow network), add a task or an
   observation (REQ-15).
6. **Participant codes.** Use `PDT-{nn}` and `FT-{nn}` with the participant's
   role only. No names, phone numbers, employer or location beyond the test
   setting (REQ-46).
7. **REQ-50 fidelity check.** Default route for every field session: the
   clickable Figma prototype. For each flow the manifest lists under `req50`
   (live data, maps or offline behaviour), field testing uses a **coded or
   data-backed prototype**. Record, per field session, the prototype type and,
   when it is not a clickable Figma prototype, the reason, who arranges it and
   whether it is ready (REQ-50).
8. **REQ-51 fallback protocol.** If a field participant cannot open or run the
   prototype (no connectivity, a device that cannot open Figma), the
   facilitator plays a **recorded walkthrough** of the same prototype and
   tasks, and the session notes are marked `fallback: recorded-walkthrough`.
   Write in the plan how the recording is prepared before the session, and its
   limit: reactions, not hands-on completion.
9. **Data check.** Confirm prototype content is synthetic or anonymised
   (REQ-47); list any real-looking data for the PM to replace.
10. **Write** `docs/ux/{id}/test-plan.md` to
    [references/test-plan-schema.md](references/test-plan-schema.md),
    overwriting the canonical path.
11. **Update the index** `docs/ux/{id}.md`: set the `test-plan` row and the
    current stage to `plan-ux-validation`; if the PM's brief approval is recorded,
    set the brief's `brief_confirmed` status in the index.
12. **Self-check** with [../review-ux/references/ux-review-checklist.md](../review-ux/references/ux-review-checklist.md),
    stage `plan-ux-validation`.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| prototype not ready | `failed` (nothing written) |
| a REQ-50 coded or data-backed prototype is required and not ready, or a blocking `OQ` is open | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check | Refuses |
|---|---|
| entry | prototype manifest missing or Figma not written |
| tasks | a task without trigger, success criteria, J-nn / REQ-nn or a verified start link; a task that instructs how to do it |
| sessions | no PDT session or no field session planned |
| field states | a drawn field state with no task or observation |
| participants | a name or contact detail instead of a code |
| REQ-50 | a req50 flow whose field session names the clickable Figma prototype |
| REQ-51 | no recorded walkthrough fallback protocol |
| data | real or personal data not listed for replacement |
| sections | a schema section missing; the index not updated |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | plan-ux-validation |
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

1. Write only `docs/ux/{id}/test-plan.md` and the index `docs/ux/{id}.md`.
2. Every task names a `J-{nn}` and a `REQ-{nn}` and a verified start link.
3. At least one PDT session and one field session.
4. Participant codes only; never names or contact details.
5. REQ-50 flows use a coded or data-backed prototype in field testing.
6. The recorded walkthrough fallback (REQ-51) is defined and flagged.
7. Synthetic or anonymised data only.
8. Never invent participants, sessions or results.
9. Overwrite the canonical path; no sibling revisions.
