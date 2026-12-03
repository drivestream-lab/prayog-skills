# PRD schema (candidate and live)

v3 headings with the depth of v0.5.6 `prd-think` `candidate-schema.md`.
Every section is required. A section that does not apply says **N/A** and
**why** in one line; an empty or missing section fails the standard with the
section named. Keep it short: a skeleton PRD can be one page.

## Supersede

A PRD that replaces another live PRD sets `supersedes: INIT-…` in its
frontmatter and says so in `summary`. The superseded PRD leaves `docs/prd/`
at this PRD's **prd gate** (`/sign-gate` removes it in the same change). Until
then, both are live; `/check-stale` reports the pair.

## Size

If requirements average more than 3 per capability, say why in `decisions`.
The decider reads `summary` first; depth belongs below it.

## Self-contained

A candidate never cites another candidate or a walk-time paper
(`docs/readiness/`, `docs/outline/`) for meaning: copy what it needs. Ids it
cites must be defined in the same file; an `OQ-*` closed on revise is
replaced everywhere it was cited. An id from **another PRD** is always written
with its full initiative id (`INIT-ORANGE-005 REQ-02`), never a short form
(`005 REQ-02`) that a reader could mistake for a local id.

## Ids

Shapes follow `prayog-skills/references/id-conventions.md` (two digits):
`CAP-{nn}`, `REQ-{nn}`, `J-{nn}`, `CTR-{nn}`, `OQ-{nn}`, plus `A-{nn}` for
assumptions and `D-{nn}` for decisions in this PRD. Never renumber an id after
the PRD is promoted; retire it instead. Downstream (`/ground-prd`,
`/write-spec`, manifest `implements`) cites these ids, not list positions.

## Sections (in this order)

| Section | Content | Fails when |
|---|---|---|
| `summary` | ≤10 lines for the decider: job, chosen shape and why, what changes in adjacent PRDs, `supersedes` if any, open risks (assumptions still open). | Over 10 lines; omits a reversed adjacent line or an open assumption |
| `intent` | Why this PRD exists; today vs after. | Restates the brief's solution as the reason |
| `job` | Job to be done; shapes considered (from outline C3). | Names only the brief's solution |
| `why-now` | Date/trigger; if we do nothing (carried from outline). A process decision ("the PM chose this") is not a trigger. | Missing; circular (names a decision, not an event or need) |
| `success-measure` | Counted thing, threshold, window, where the count lands (carried from outline C7). Measures an **outcome** for the actor, not that the build works ("100% match in a staff check" is an acceptance test, not success). The counted thing is **what the actor does** (took, picked, came back), never what the system did ("were offered", "returned correct", match rate). | Missing; count destination unstated; an acceptance test or a system output in place of an outcome |
| `actors` | Who can act, including ones the brief omitted. | — |
| `capabilities` | Table: `CAP-{nn}`, capability, journeys `J-*`. | A CAP with no REQ or no journey (or explicit defer) |
| `requirements` | Table: `REQ-{nn}`, `CAP-*`, condition/event, observable result, evidence (`unit` / `live` citing CAP/J / `inspection`). | No condition, no observable result, or a REQ citing no CAP |
| `journeys` | Table: `J-{nn}`, numbered steps, CAPs exercised. | A cited `J-*` that is not defined here |
| `negative-paths` | Table: REQ, condition, required behaviour, **why it matters**. Consider error, empty, unavailable, slow/waiting, repeated action, unauthorized, partial. **Waiting** has its own visible state and a bound after which it becomes failure. | A happy-path CAP with no failure row and no N/A why; waiting folded into failure, or unbounded |
| `contracts` | `CTR-{nn}`: provider, consumer, logical operation, field meaning, invariants, errors — or "no new boundary" with why. | Cross-repo or new data destination with no CTR |
| `nfr` | Security, reliability, performance, observability, privacy, migration/compatibility, rollback, operations: each specified **or** N/A with why. When any REQ shows visitor text back, Security says it is **shown as text, never markup**. Anything stored on the visitor's device (a marker, a list, a flag) states whether consent is needed and why. | Any area missing; a vague bound ("fast", "must not delay"); visitor text shown with no as-text rule; device storage with no consent line |
| `constraints` | Hard limits. | — |
| `non-goals` | Adjacent surface + why not. Name any adjacent live PRD line this changes, each with a verdict: **stands**, **reversed**, **reversed in part**, **amended** (new wording), or **read as** a narrower meaning — the last only with `confirmed by <owner of that PRD> on <when>`. If this PRD builds on a PRD that another initiative (live or candidate) supersedes, name that initiative and what happens if it lands first. | A reversed non-goal of another PRD not named; a "read as" with no owner confirmation; building on a superseded PRD silently |
| `assumptions` | `A-{nn}`: assumption, evidence (`observed` / `assumed` / `none`), dependent REQs, default if false, **confirm-by** (who confirms, and by which stage or date), **status** (`open` / `confirmed by <who> on <when>` / `overridden: <why>`). Red-team's assumption lands here. Evidence: `assumed` is a belief about people (demand, behaviour) that only release can test; `none` is a **checkable fact** nobody has checked yet (a licence, a browser or API behaviour). A **kill assumption** (default if false kills the shape or the initiative) with evidence `none` is confirmed **by the prd gate**, or its confirm-by names a **spike** (`docs/spike/`) — never "at ground-prd" or "after release". | Red-team named an assumption that is not here; evidence `none` with no confirm-by; no status; an assumption due by promote still `open` in the live PRD (whatever its evidence); a checkable kill assumption confirmed after the gate |
| `decisions` | `D-{nn}`: decision, options, chosen, why (a reason, never only "the brief says"), source (stage + question title, e.g. "readiness: stale data"; or red-team / PM promote). Every answered blocking question, the red-team verdict, and the PM's promote choice. The promote row's options name what readiness recommended (`… (readiness recommended <shape>)`); its why gives a reason, and when the PM chose otherwise it answers readiness's numbered reasons. Below the D-rows, a **challenge** table carries the outline's C1–C7 verdicts (check, verdict, evidence). Every row must stand alone after the walk-time papers drop. | Promote without a reason ("PM named it"); override that ignores the recommendation; a bare `Q{n}` source; missing C1–C7 |
| `seams` | Actor → repo → what they own. | — |
| `open-questions` | `OQ-{nn}`: question, owner, blocking, required-by stage, default if deferred. "None" only when spec would not guess a visitor-visible outcome. | Silent "None" while spec would guess |

## Compact form (small initiatives)

Use when **all** hold: one repo touched, no new cross-repo boundary, no data
stored or sent anywhere new, no adjacent PRD line reversed. State it at the
top: `form: compact — <one-line why>`.

In compact form, every section heading is still present, but:

- `contracts`: one line, "No new boundary — <why>".
- `nfr`: rows only for areas that apply; then one line
  "Other areas N/A: <shared why>".
- `negative-paths`: rows for the real paths; one line for the categories
  that cannot happen and why.
- `why-now`, `constraints`, `seams`: one line each is fine.

Compact form is not a licence to skip thinking: `/run-readiness` R7 still
fails a compact PRD that omits an area that obviously applies, and V4 fails a
`form: compact` claim that the content contradicts.

## WHAT not HOW

Requirements name observable results, not controls, layouts, storage, routes,
or frameworks. If the brief names a control ("star", "tab"), the REQ says what
the visitor achieves ("mark to keep") and the control goes to `decisions` as a
design note or to spec.
