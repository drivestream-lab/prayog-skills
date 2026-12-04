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
| C4 | **Actors can act** | Each actor/action pair is possible. Name actors the brief left out (e.g. a second person on a shared device, a first-time user, an operator or admin, a downstream system, a scheduler) or say none. | `actors`, `users` |
| C5 | **Load-bearing non-goals and adjacent PRDs** | Every live PRD in `docs/prd/` whose constraints, requirements, or non-goals this initiative touches is named with the exact line it changes. A reversed non-goal is called out, not hidden. | `non-goals`, `adjacent` |
| C6 | **Kill assumption** | `Fails if ___` with an observable threshold, and the evidence status of the main claim in the brief (`observed` / `assumed`). If the shape dies on a **checkable fact** (a browser, API or licence behaviour nobody has checked), say how it is checked **before the prd gate**: a spike (`docs/spike/`), or a parked owner due by the gate. A kill fact left to ground-prd means the PRD is signed on a guess. | `kill-assumption` |
| C7 | **Success is measurable** | `success-measure` names an **outcome for the actor** (not "it works"), what is counted, the threshold, the window, **and where the count lands**. If counting needs data to leave the device or a new store, say so — that is a seam for the PRD. | `success-measure` |

## Must-ask triggers

Whether a check becomes a question is decided by these triggers, not by how
obvious the answer looks to you. When a trigger fires, the verdict is
**asked**: you put options and a recommendation to the PM, and the PM
decides. Answering it yourself is `unasked-owner-decision` — these are
`ask: always` decision kinds in `delivery-contract.yaml` (`shape`,
`adjacent-change`, `exposure`, `data-flow`, `success`), owned by the
product-manager.

| Check | Trigger — read from the outline `manifest` | Verdict |
|---|---|---|
| C1 / C3 | `jobs` has two or more entries (a **bundle**): the shapes must include each job on its own (a split), and the PM decides split or keep together before anything else | asked — the PM decides the bundle |
| C3 | `shapes` has two or more entries (no-build counts) | asked — the PM picks the shape |
| C5 | Any `adjacent` entry whose `effect` is not `stands` (live PRD or in-flight candidate) | asked — the PM accepts each change |
| C4 | Any entry in `exposures` (someone sees or receives something they did not enter) or in `data_flows` (data kept or sent beyond the request: client storage, a server store, a log, an address, a third party, another repo) | asked — the PM accepts or rejects it |
| C6 / C7 | Any entry in `thresholds` (`kill` / `success`) | asked — the PM gives the number or answers "use your number" |

Declare the manifest honestly first; the triggers follow from it. `stands`
for a line you changed, or `[]` exposures when the shape exposes something,
is the same failure as answering for the PM. `outline_lint.py` validates the
manifest; `/run-readiness` V2 judges whether it matches the prose.

`settled` is allowed only when no trigger fires for that check. `parked` is
only for a fact the PM cannot answer (see above). One question may cover
several checks (e.g. C6 + C7 thresholds); list them in its `checks:` line.

## Asking

Use § Question message in `write-outline`: **one question per turn**,
A/B/C table with pros and cons, a recommendation with why, then end the
turn and wait. Never write the outline in the same turn as a question.

## Output

The outline's `challenge` section is a table: C1–C7, verdict
(settled / asked / parked), one line of evidence. An `asked` row names its
`Q{n}`; the `questions` section quotes the PM's answer; the `manifest`
declares both. `outline_lint.py` fails a fired trigger whose check is not
`asked` (`unasked-owner-decision`), and an `asked` check with no answered question
(`asked-without-answer`).
