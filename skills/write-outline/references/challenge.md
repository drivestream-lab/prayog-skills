# Outline challenge (C1–C7)

The brief is a **hypothesis**. Run every check before writing a section.
Ported from v0.5.6 `prd-think` T1 (job → why now → solution vs job → actors →
non-goals → kill assumption), plus the success-measure and adjacent-PRD checks
the v3 walk showed were missing.

Each check ends as one of: **settled** (write it), **asked** (one question to
the PM, then settled), or **parked** — a fact the PM cannot answer (a licence,
a contract term, a legal reading). A parked check names **who confirms**
(role or party), **by when** (stage or date), and **what happens if the answer
is no**. A choice the PM can make is **asked**, not parked. A check that is silently skipped, or parked without all three, is a
failed run.

| ID | Check | Settled when | Lands in |
|----|-------|--------------|----------|
| C1 | **Job, not solution** | The job is stated without the brief's solution words. If the brief names a solution (a control, a screen, a list), name it as *one* way to do the job. Shape verdicts give a reason about the job, not the brief ("the brief says" is not a why); a shape is never rejected because the job was written to exclude it. | `job`, `problem` |
| C2 | **Why now / if we do nothing** | A date or trigger for "now", and what happens if nothing ships (harm: none / low / high, and to whom). A decision ("the PM chose", "we agreed") is not a trigger; say "no trigger" instead. | `why-now` |
| C3 | **Solution vs job fork** | At least two other shapes for the same job are named (one may be no-build). If the brief's solution and the job disagree, **stop** and put the fork to the PM before writing anything else. | `job` (shapes considered) |
| C4 | **Actors can act** | Each actor/action pair is possible. Name actors the brief left out (second person on a shared device, first-time visitor, operator) or say none. | `actors`, `users` |
| C5 | **Load-bearing non-goals and adjacent PRDs** | Every live PRD in `docs/prd/` whose constraints, requirements, or non-goals this initiative touches is named with the exact line it changes. A reversed non-goal is called out, not hidden. | `non-goals`, `adjacent` |
| C6 | **Kill assumption** | `Fails if ___` with an observable threshold, and the evidence status of the main claim in the brief (`observed` / `assumed`). If the shape dies on a **checkable fact** (a browser, API or licence behaviour nobody has checked), say how it is checked **before the prd gate**: a spike (`docs/spike/`), or a parked owner due by the gate. A kill fact left to ground-prd means the PRD is signed on a guess. | `kill-assumption` |
| C7 | **Success is measurable** | `success-measure` names an **outcome for the actor** (not "it works"), what is counted, the threshold, the window, **and where the count lands**. If counting needs data to leave the device or a new store, say so — that is a seam for the PRD. | `success-measure` |

## Asking

Ask only what the brief and the repo cannot answer. Use the same turn-taking
as `/run-readiness`: **one question per turn**, A/B/C choice table, a
recommendation with why, then wait. A number you invent for C6 or C7 without
asking is marked `assumed` in the outline.

## Output

The outline's `challenge` section is a table: C1–C7, verdict
(settled / asked / parked), one line of evidence. A challenge table with every
row "settled" and no question asked on a brief that names a solution is
suspect: re-check C1 and C3.
