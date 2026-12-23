---
name: build-lofi-wireframe
description: >-
  Build greyscale lo-fi wireframes in Figma for every screen in the
  PM-confirmed UX brief, including every state marked drawn, and wire them
  into a clickable prototype with one start link per test task. Includes the
  clickable-prototype work of the Phase 1 UX pilot. Uses the Figma plugin
  (figma-create-new-file, figma-use) on Ankit's Professional Full seat; falls
  back to an HTML lo-fi draft only when Figma cannot be written, and carries
  it into Figma with html_to_figma. Flags flows that need a coded or
  data-backed prototype for field testing (REQ-50). Writes
  docs/ux/{id}/prototype-manifest.md and updates the UX index docs/ux/{id}.md.
  Never approves its own work. One skill for a person and an agent.
disable-model-invocation: true
---

# Lo-fi wireframe (with clickable prototype)

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn the confirmed UX brief into **greyscale, clickable lo-fi** that PDT and
field users can test for flow and content. Lo-fi shows structure, content and
navigation, not brand colour, imagery or final styling, so testers comment on
the flow, not the look.

**Lane and role.** ux lane; role `ui-designer` (author).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

**Contracts (read, do not fork):** `prayog-skills/references/manifest-core.md`,
`sources.md`, `next-step.md`, `ids.md`; the lane PRD's ids `J-{nn}`,
`OQ-{nn}`, `REQ-{nn}`; local screen labels `SCR-{nn}`.

**Figma.** The Figma plugin (657) signs in with OAuth. The UX work uses a
Professional Full seat on Ankit's Figma account, owned by Ankit. Named versions
mark rounds; Enterprise branching is not assumed.

## Base skills (vendored + runtime plugins)

Load the local and curated community craft skills (pinned and reviewed in `skills/community/registry.yaml`):

- `references/wireframe-and-flow-craft.md` — lo-fi wireframe structure, multi-screen flow, decision branches, and click-through wiring
- `skills/community/wireframe-critic/SKILL.md` — lo-fi wireframe structure and hierarchy self-check
- `skills/community/impeccable/SKILL.md` — UI craft floor (`upstream/reference/craft-floor.md`, `craft.md`, `layout.md`, `typeset.md`)

**Runtime plugin dependencies (NOT vendored — Figma Developer Terms):**
When the Figma MCP server is connected, load Figma's official skills via **Figma plugin 657**:
- `figma-use`, `figma-create-new-file`, `figma-generate-design`, `figma-add-prototyping`, `figma-generate-library`, `figma-code-connect`, `figma-spec`.

## Persona guardrails (ui-designer)

- **Do** keep lo-fi strictly greyscale (R=G=B on every fill and stroke), using real domain labels and synthetic/anonymised data.
- **Do** draw one frame per inventory screen and one state frame per state marked `drawn` in the brief's state matrix.
- **Do** enforce REQ-50: any flow depending on live data, maps, or offline behaviour must name a coded or data-backed prototype for field testing.
- **Do** create **all** UX design artefacts directly in the item's Figma file — the customer journey flowcharts, the unified single-page interactive wireframe prototype, the red open-issue annotation notes, and the `Gaps & Assumptions` page — never only in markdown.
- **Do** verify (or complete) the customer journey flowcharts in Figma before starting the final UX design.
- **Do** add a **red annotation note** on every Figma screen affected by an open issue; red notes are a permitted exception to the greyscale rule (UI surfaces stay strictly greyscale).
- **Do** run the End-to-End Persona Flow Review Gate before closing the round.
- **Don't** start before the PM's approving GitHub review on the brief PR, or add brand colour, imagery, or unrequested screens.
- **Don't** approve your own lo-fi; hand off to `plan-ux-validation` and `review-ux`.

## Inputs

| Input (contract `steps.build-lofi-wireframe.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`) | yes | the meta repo's integration branch |
| `ux-brief` (`docs/ux/{id}/ux-brief.md`) | yes | the ux lane branch |
| the owner's approving GitHub review on the UX brief PR (screen list confirmed) | context | GitHub |
| the test plan (`docs/ux/{id}/test-plan.md`) on an iterate round | context | the ux lane branch |
| the validation report (`docs/ux/{id}/validation-report.md`) with a merged **iterate** outcome | context | the ux lane branch |
| an earlier `docs/ux/{id}/prototype-manifest.md` and the index `docs/ux/{id}.md` (rerun) | context | the ux lane branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream. Record each in `sources` and anything not as it should be in `callouts`.

## Sequence

1. **Resolve `{id}`** as in `write-ux-brief`.
2. **Gate check.** Read the UX brief PR's reviews. If the PM has not approved
   the brief (screen list confirmed), refuse `brief-not-confirmed` and write
   nothing. A chat or Teams message is not approval.
3. **Iterate scope.** If the latest validation report records a merged
   **iterate**, change only the screens it names and their dependent flows
   (REQ-20). If it is the third iterate on the item, refuse
   `iterate-escalated`: the PM decides (REQ-21).
4. **Prepare the Figma file and its artefacts.** When no lane file exists for
   the item, load `figma-create-new-file` before `create_new_file`; otherwise
   reuse the file recorded in the brief or the manifest (the file `write-ux-brief`
   created for the journey flowcharts). Name it `{id} — UX lane`. Create
   **all** UX design artefacts directly in this Figma file, not only in
   markdown: the `Customer Journey Flowcharts` page, the unified single-page
   interactive wireframe prototype, the red open-issue annotation notes on
   screens, and the `Gaps & Assumptions` page. The markdown manifest only
   records links to them.
4a. **Journey flowcharts before final UX design.** Check that the
   `Customer Journey Flowcharts` page in the Figma file has one flowchart per
   `J-{nn}` from the brief. If a flowchart is missing or stale (a journey
   changed in the confirmed brief or an iterate), draw or update it now,
   **before** building any lo-fi or final (hi-fi) screen. Record the page link
   in the manifest.
5. **Build lo-fi frames.** Load `figma-use` before every `use_figma` call.
   For every screen in the confirmed inventory, build one greyscale frame with
   auto layout, named after its inventory screen (REQ-07). Use only greys:
   every fill and stroke has equal red, green and blue values; no brand
   colour, no imagery (REQ-08). The only exception is the red open-issue
   annotation notes of step 6a, which sit beside or over the screen as
   annotations, never as UI styling. Placeholder text describes content; prototype
   data is synthetic or anonymised (REQ-47).
6. **Draw states.** For each state marked `drawn` in the brief's state
   matrix, build one state frame named `<screen> — <state>` (REQ-09).
6a. **Red notes for open issues.** Wherever an open issue touches a screen —
   an unresolved `OQ-{nn}`, a blocker, an unverified dependency, or an
   unresolved PRD conflict (from the brief and the `Gaps & Assumptions`
   page) — place a **red annotation note** directly on or beside that Figma
   screen (and on the affected state frames). Style: a callout or badge with
   red border/fill/text `#D32F2F` (dark red `#B71C1C` for text on a light
   fill), titled `OPEN ISSUE · OQ-{nn}` (or `OPEN ISSUE · <short name>`), with
   one or two lines saying what is unresolved and who owns it. **Permitted
   exception:** red open-issue annotation notes are allowed alongside
   greyscale lo-fi; the UI surfaces themselves (frames, components, chrome,
   controls, text) remain strictly greyscale. Record every note (issue id,
   `SCR-{nn}`, node link) in the manifest.
6b. **Gaps & Assumptions page.** Make sure the dedicated `Gaps & Assumptions`
   page exists **inside the Figma file itself** (create it if `write-ux-brief` did
   not), and keep it current: structured lists of gaps, working assumptions,
   and open `OQ-{nn}`, each with cross-references to the screens (`SCR-{nn}`)
   and the red notes that carry it. Update it whenever a gap or assumption is
   added, changed or resolved. Record the page link in the manifest.
7. **Wire the prototype (single unified page).** Put all interactive
   prototype screens and state frames on **one unified Figma page** (for
   example `Prototype`), so every click transition works in Present mode; do
   not split the prototype across pages. Add prototype links so every
   navigation in the brief's flows works. For each test task (from `test-plan.md` when it
   exists, otherwise one per `J-{nn}`), set a start point on the task's first
   screen and record its prototype link (REQ-10). Open each start link and
   confirm it lands on that screen.
8. **REQ-50 check.** For each screen whose brief flag says its flows depend on
   **live data, maps or offline behaviour**, record that field testing needs a
   **coded or data-backed prototype** for those flows, with the dependency as
   the reason. Do not build it here; list it so `plan-ux-validation` schedules
   it and the PM arranges it. Every other flow uses the clickable Figma
   prototype.
9. **Save a named version** of the round with `save_file_version`, titled
   `Lo-fi round <n>`, and record the title.
10. **Write** `docs/ux/{id}/prototype-manifest.md` to
    [references/prototype-manifest-schema.md](references/prototype-manifest-schema.md),
    overwriting the canonical path in place.
11. **Update the index** `docs/ux/{id}.md`: set the `prototype-manifest`
    row (path, round, named version, status) and the current stage to
    `build-lofi-wireframe`.
12. **End-to-End Persona Flow Review Gate (required before closing).**
    a. Confirm every interactive prototype screen is on the single unified
       Figma page.
    b. Check **100% reachability**: from the prototype's start screen(s),
       breadth-first search over prototype links reaches every screen and
       state frame, with **zero dead ends** (a non-terminal screen with no way
       forward or back) and **zero broken links** (a link to a missing or
       deleted node).
    c. Inspect the **rendered screenshots** of every frame for incomplete
       screens, missing content, overlapping layers, or clipped/overflowing
       text, and fix what is found.
    d. Trace **every persona's complete end-to-end flow** through the
       prototype (each actor's `J-{nn}` from entry to outcome, including
       failure paths) and record the result.
    e. Confirm the journey flowcharts page, the red notes and the
       `Gaps & Assumptions` page are present in the Figma file.
    Do not close the round while any item fails.
13. **Self-check** with [../review-ux/references/ux-review-checklist.md](../review-ux/references/ux-review-checklist.md),
    stage `lofi`: greyscale, inventory coverage, state coverage, working start
    links, traceability, journey flowcharts, red open-issue notes,
    `Gaps & Assumptions` page, and the persona flow review gate.
14. **Hand on.** The `ui-designer` does not approve its own lo-fi. The PM
    reviews the lo-fi direction on the lane PR; `plan-ux-validation` runs next.

## HTML lo-fi fallback

Use only when the Figma plugin cannot write (not connected, no edit access,
rate limit) **and** the PM agrees to review HTML:

1. Build the same greyscale screens and states as a clickable HTML draft under
   `docs/ux/{id}/lofi-html/` (temporary; removed once pushed to Figma).
2. Record it in the manifest with `figma.status: pending`.
3. When Figma is writable, push the draft with `html_to_figma` and check that
   text arrives as text layers, not one image (REQ-12); then wire the
   prototype as in step 7.

If the owner does not agree, stop with `handoff.outcome: failed` and report the
cause (REQ-45). Never leave partial Figma content.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| brief not confirmed, or iterate escalated | `failed` (nothing written) |
| Figma unavailable and no agreed HTML fallback | `failed` |
| HTML draft waiting to be pushed to Figma | `needs-input` |
| otherwise | `pass` |

End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check | Refuses |
|---|---|
| gate | no PM approval on the brief PR |
| coverage | an inventory screen without a lo-fi frame; a `drawn` state without a state frame |
| greyscale | a fill or stroke of a UI surface whose red, green and blue values differ; brand imagery. Red open-issue annotation notes (`#D32F2F` / `#B71C1C`) are exempt |
| journey flowcharts | a `J-{nn}` without a customer journey flowchart in the Figma file before screens are built |
| artefacts in Figma | a required artefact (journey flowcharts, prototype, red notes, `Gaps & Assumptions` page) kept only in markdown |
| open-issue notes | a screen affected by an open issue / unresolved `OQ-{nn}` without a red annotation note |
| gaps page | no `Gaps & Assumptions` page inside the Figma file, or one out of date with the brief |
| persona flow gate | prototype split across pages; an unreachable frame, dead end or broken link; clipped text or an incomplete screen; a persona flow not traced end to end |
| prototype | a test task without a start link, or a start link that does not open on the task's first screen |
| REQ-50 | a flow flagged live data, maps or offline in the brief with no coded / data-backed entry |
| data | real or personal data in the prototype |
| version | no named version for the round |
| sections | a schema section missing; the index not updated |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | build-lofi-wireframe |
| skill-version | 3.0.0-rc.10 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | ui-designer |
| lane | ux |
| act | author |
| actor | from `prayog stamp` (never typed) |
| actor-type | from `prayog stamp`: human or agent |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper, as logins |
| model | from `prayog stamp --model <id>`; n/a for a person |

## NON-NEGOTIABLE

1. Write only lane files under `docs/ux/{id}/`, the index `docs/ux/{id}.md`, and the item's Figma file.
2. Start only from a PM-confirmed brief.
3. Lo-fi is greyscale: no brand colour, no imagery. Only red open-issue annotation notes are exempt.
4. Every inventory screen and every `drawn` state has a frame.
5. Every test task has a start link that opens on its first screen.
6. Synthetic or anonymised data only.
7. REQ-50 flows are flagged, never silently tested on a Figma prototype.
8. Overwrite the canonical path; no sibling revisions.
9. Never approve your own lo-fi.
10. Create all UX design artefacts in the Figma file itself, not only in markdown.
11. Verify or complete the customer journey flowcharts in Figma before starting final UX design.
12. Put a red annotation note on every screen with an open issue, and maintain the `Gaps & Assumptions` page in the Figma file.
13. Pass the End-to-End Persona Flow Review Gate before closing: one unified prototype page, 100% reachability, zero dead ends or broken links, screenshot inspection, and every persona's full flow traced.
