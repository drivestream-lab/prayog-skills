---
name: write-ux-brief
description: >-
  Turn a signed PRD into the UX brief: every actor, journey (J-nn) and
  UI-affecting requirement (REQ-nn) from the PRD, the customer journey
  flowcharts (drawn in Figma before any final UX design) and information
  architecture, the Gaps & Assumptions page in the item's Figma file, the screen
  inventory and the state matrix, and every unsettled product fact as an
  OQ-nn for the PM. Includes the UX architecture work of the Phase 1 UX
  pilot. Writes docs/ux/{id}/ux-brief.md and creates or updates the UX index
  docs/ux/{id}.md in the solution-design repo. Refuses a PRD that is not signed or not
  ready. Never settles a product fact and never approves its own brief. One
  skill for a person and an agent.
disable-model-invocation: true
---

# UX intake (with UX architecture)

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Give `build-lofi-wireframe` a brief it can draw **without guessing**: who uses the
product, which journeys and requirements touch a screen, which screens exist,
what each screen shows in every state, and which product facts nobody settled.
The brief **describes** the experience the PRD specifies. It does not add screens
no journey needs, and it does not choose layouts, controls or visual style
(those belong to lo-fi and hi-fi).

**Lane and role.** ux lane; role `ux-researcher` (author).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

**Contracts (read, do not fork):**

- Prompt layers and manifest: `prayog-skills/references/prompt-architecture.md`, `prayog-skills/references/manifest-core.md`
- Sources and callouts: `prayog-skills/references/sources.md`
- Start and end of a run: `prayog-skills/references/next-step.md`
- Ids: `prayog-skills/references/ids.md`, plus the lane PRD's prefixes below

**Ids.** The UX lane keeps the lane PRD's prefixes: journeys `J-{nn}`, open
questions `OQ-{nn}`, alongside `REQ-{nn}` and `CAP-{nn}`. Copy the PRD's ids
as the PRD writes them. Screen labels `SCR-{nn}` are local to the lane's
papers: they join the inventory, the matrix and later manifests, and are not
product ids.

## Base skills (vendored)

Load the curated community skills below for research, IA, journey mapping, and state modelling craft (pinned and reviewed in `skills/community/registry.yaml`):

- `skills/community/design-discovery/SKILL.md` — discovery framing and problem-space mapping
- `skills/community/inclusive-personas/SKILL.md` — actor and persona coverage across ability and context
- `skills/community/research-planning/SKILL.md` — research question framing
- `skills/community/ux-research/SKILL.md` — structured UX research intake
- `skills/community/information-architecture/SKILL.md` — navigation hierarchy and screen inventory
- `skills/community/journey-mapping/SKILL.md` — end-to-end journey mapping
- `skills/build-lofi-wireframe/references/wireframe-and-flow-craft.md` — user-flow and decision-branch mapping
- `skills/community/state-model/SKILL.md` — six-state screen matrix (default, loading, empty, error, offline, edge)

## Persona guardrails (ux-researcher)

- **Do** trace every screen to at least one PRD journey (`J-{nn}` / `JRN-{nn}`) and UI-affecting requirement (`REQ-{nn}`).
- **Do** record every missing product fact as an open question (`OQ-{nn}` / `OPQ-{nn}`) with owner, blocks, and default.
- **Do** flag every screen whose flows depend on live data, maps, or offline behaviour so `build-lofi-wireframe` enforces REQ-50.
- **Do** draw the customer journey flowcharts in the item's Figma file **before** any final UX design (lo-fi wireframes or hi-fi UI) starts.
- **Do** create the `Gaps & Assumptions` page in the Figma file itself, and list every open issue (`OQ-{nn}`, unresolved blocker) so it carries forward as a red note on the affected Figma screens.
- **Don't** invent screens no journey requires, settle product facts on the PM's behalf, or choose visual layouts/controls here.
- **Don't** approve your own brief; the PM confirms it via GitHub review.

## Inputs

| Input (contract `steps.write-ux-brief.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`): signed and ready | yes | the meta repo's integration branch |
| the PRD review verdict (`prd-review` report), when the programme runs it | context | the meta repo |
| existing product screens or design files the owner names | context | as given |
| an earlier `docs/ux/{id}/ux-brief.md` and the index `docs/ux/{id}.md` (rerun) | context | the ux lane branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream. Record each in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

**Read scope:** the files above, this skill's package, `prayog-skills/references/*`
and the contract. Other initiatives' papers and transcripts are out of scope.

## Sequence

1. **Resolve the item.** Take `{id}` from the request, the branch or the
   current item (`next-step.md` § Start). If it is missing or ambiguous, stop
   and report the missing id. Never guess an id.
2. **Entry gate.** The PRD must be at `docs/prd/{id}.md` on the integration
   branch with status `signed`. If it is missing or unsigned, refuse
   `prd-not-signed` and write nothing. If a `prd-review` verdict exists and is
   not passing, or the PRD readiness gate is not passed, refuse
   `prd-not-ready` (REQ-01).
3. **Extract**, keeping the PRD's own ids (REQ-02):
   - actors, with roles and permissions;
   - every journey `J-{nn}` with its numbered steps and what the actor sees;
   - every **UI-affecting** `REQ-{nn}`: a requirement whose observable result
     is something an actor sees or does on a screen. For every other REQ, one
     line saying why it is not UI-affecting;
   - domain states `STA-{nn}` and messages `MSG-{nn}`;
   - `OQ-{nn}` still open in the PRD.
   Never renumber and never mint a product id.
4. **Customer journey flowcharts and information architecture — in Figma,
   before final UX design.** For each `J-{nn}`, write the flow as numbered
   steps: actor action → screen → what they see, including decision branches,
   alternate paths and failure paths. Group screens into an information
   architecture: navigation areas and how they connect. Then draw these as
   **customer journey flowcharts** on a dedicated page named
   `Customer Journey Flowcharts` in the item's Figma file (Design flowchart
   frames, or FigJam diagrams on that page: load `figma-generate-diagram`,
   which loads `figma-use-figjam`, and generate from Mermaid). One flowchart
   per `J-{nn}`, titled with the journey id and actor, with steps labelled by
   `SCR-{nn}` where a screen is reached (REQ-05). If no lane Figma file exists
   yet, load `figma-create-new-file` before `create_new_file` and name it
   `{id} — UX lane`; `build-lofi-wireframe` reuses this file. **Gate:** the journey
   flowcharts must exist in Figma, and be recorded with their page link in the
   brief, before `build-lofi-wireframe` or any final (hi-fi) UX design starts. When
   Figma is not connected, write each flow as a Mermaid block in the brief,
   add a callout, and say the Figma flowcharts are added on the next run with
   Figma, before lo-fi starts.
4a. **Gaps & Assumptions page — in the Figma file itself.** Create a dedicated
   page named `Gaps & Assumptions` in the same Figma file and list, as
   structured text sections:
   - **Gaps** — every PRD gap the brief found;
   - **Open questions** — every open `OQ-{nn}` (PRD and proposed), with owner,
     blocks, default and the `SCR-{nn}` / `J-{nn}` it affects;
   - **Assumptions** — every working assumption the design proceeds on, each
     tied to its `OQ-{nn}` where one exists (an assumption never replaces an
     `OQ-{nn}`);
   - **Open issues carried to screens** — every unresolved `OQ-{nn}`, blocker,
     unverified dependency or unresolved PRD conflict, with the screens it
     affects, so `build-lofi-wireframe` places a red annotation note on each of
     those screens.
   Record the page link in the brief.
5. **Screen inventory.** One row per distinct screen or view a journey step
   reaches. Each row names at least one `J-{nn}` and one `REQ-{nn}` (REQ-03).
   Do not add a screen no requirement specifies; if a journey needs one the PRD
   does not cover, raise an `OQ`.
6. **State matrix.** For each screen, mark each state `drawn` or `n/a` with a
   reason: loading, empty, error, stale data, offline or delayed device,
   permission denied (REQ-04). Cite the PRD's `STA` or negative path where one
   settles the state.
7. **Field-dependence flag.** For each screen, say whether its flows depend on
   **live data, maps or offline behaviour**. `build-lofi-wireframe` and
   `plan-ux-validation` use this flag for REQ-50.
8. **Open questions.** Every product fact the brief needs that the PRD does not
   settle becomes an `OQ-{nn}`: reuse the PRD's open `OQ` id when it exists;
   otherwise propose the next free `OQ-{nn}` after the PRD's highest, marked
   `proposed: true`, for the PM to accept. Give the owner from `decision_kinds`,
   `blocks`, required-by and a default. Never fill the gap by assumption
   (REQ-06). This skill records open questions in the brief rather than
   asking interactively; the PM answers them on the brief PR.
9. **Write** `docs/ux/{id}/ux-brief.md` to
   [references/ux-brief-schema.md](references/ux-brief-schema.md), prose first,
   then `## manifest`. Overwrite the canonical path in place on a rerun; never
   create `-2`, `-revN` or dated copies (REQ-39).
10. **Update the index** `docs/ux/{id}.md` (template in the pilot pack
    `README.md`): create it if missing, then set the `ux-brief` row to its path,
    round and status `draft — awaiting PM confirmation`, and the current stage
    to `write-ux-brief`.
11. **Self-check** with [../review-ux/references/ux-review-checklist.md](../review-ux/references/ux-review-checklist.md),
    stage `intake`, and fix what it finds.
12. **Hand to the gate.** The brief goes to the PM on a pull request of the ux
    lane branch. Do not open, approve or merge it yourself; `/commit-workspace`
    and `/open-pr` carry it when the programme uses them. The PM's approving
    GitHub review confirms the screen list (gate `ux-brief-confirmation`).

## Figma unavailable

If the Figma plugin is not connected, lacks edit access or hits a rate limit
(REQ-45): write no partial Figma content; finish the brief with Mermaid flows
and add a callout naming the cause. The brief itself is still valid, so the
outcome follows § Outcome. The Figma flowcharts and the
`Gaps & Assumptions` page are added when Figma is available, before
lo-fi or hi-fi design starts.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| PRD missing, unsigned or not ready | `failed` (nothing written) |
| a blocking `OQ` is open | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check | Refuses |
|---|---|
| entry | PRD missing, unsigned or without a passing readiness verdict |
| trace | a `J-{nn}` or UI `REQ-{nn}` of the PRD missing from the brief; an id the PRD does not define |
| inventory | a screen row without a `J-{nn}` or a `REQ-{nn}` |
| states | a state cell that is neither `drawn` nor `n/a` with a reason |
| questions | a product gap filled by assumption instead of an `OQ-{nn}` |
| journey flowcharts | a `J-{nn}` without a customer journey flowchart in the Figma file (unless Figma is unavailable and the callout is present) |
| gaps page | no `Gaps & Assumptions` page in the Figma file, or an open `OQ-{nn}` missing from it |
| sources | a source status git does not show; a non-signed source with no callout |
| sections | a schema section missing; the index not updated |

## Stamp

Write these fields in the frontmatter of the brief and the index.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-ux-brief |
| skill-version | 3.0.0-rc.10 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | ux-researcher |
| lane | ux |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper, as logins; none of them signs it |
| model | from `prayog stamp --model <id>`; n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/ux/{id}/ux-brief.md`, the index `docs/ux/{id}.md`, and the item's Figma file (the `Customer Journey Flowcharts` and `Gaps & Assumptions` pages) when connected.
2. Start only from a signed, ready PRD.
3. Keep the PRD's ids (`J-{nn}`, `REQ-{nn}`, `OQ-{nn}`); never mint or renumber product ids.
4. Every screen row names a `J-{nn}` and a `REQ-{nn}`; every state cell is `drawn` or `n/a` with a reason.
5. Missing product facts become `OQ-{nn}`; never assume them.
6. Overwrite the canonical path; no sibling revisions.
7. Never approve the brief. The PM confirms it by GitHub review.
8. Draw the customer journey flowcharts in Figma before any final UX design starts.
9. Keep the `Gaps & Assumptions` page in the Figma file itself, and surface every open issue for red notes on the affected screens.
