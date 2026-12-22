# Outline challenge (C1–C12)

The brief is a **hypothesis**. Run every check before writing a section.
Check rows are registered in `prayog-skills/references/ids.md`. The checks are
asked in three rounds, so the shape is chosen on facts:

1. **Problem truth and size** — C11 (evidence and today's workaround), C2
   (why now) — with C4 and C7 first too when the brief is thin (the skill's
   discovery round); then the **candidate shapes** of C3, each with the waves
   it takes (`shapes[].waves`), listed and **not chosen**; then C10 (budget),
   priced from those shapes, and C12 (scope and phases). What this item
   takes on is fixed before any shape is chosen, so the shape is chosen
   inside it.
2. **Shape** — the choice: C1 (job, not solution) and C3 (which shape),
   within the budget; then C4 (actors) and C5 (adjacent PRDs) of the chosen
   shape.
3. **States and outcome** — C8 (domain states) and C9 (lifecycle) of the
   chosen shape's entity, then C6 (kill) and C7 (success and guardrail).

A check the brief settles is not asked: quote the brief (`settled_by:
brief`). Only what the brief leaves open becomes a question, so a rich brief
gets few questions and a vague one many.

Each check ends as one of: **settled** (write it), **asked** (one question to
the PM, then settled), or **parked** — a fact the PM cannot answer (a licence,
a contract term, a legal reading). A parked check names **who confirms**
(role or party), **by when** (stage or date), and **what happens if the answer
is no**. A choice the PM can make is **asked**, not parked. A check that is silently skipped, or parked without all three, is a
failed run.

| ID | Check | Settled when | Lands in |
|----|-------|--------------|----------|
| C1 | **Job, not solution** | The job is stated without the brief's solution words. If the brief names a solution (a control, a screen, a list), name it as *one* way to do the job. Shape verdicts give a reason about the job, not the brief ("the brief says" is not a why); a shape is never rejected because the job was written to exclude it. | `job`, `problem` |
| C2 | **Why now / if we do nothing** | A date or trigger for "now", and what happens if nothing ships (harm: none / low / high, and **to whom, and what they still cannot do**). A decision ("the PM chose", "we agreed") is not a trigger. **"No trigger" or "harm is low" is the PM's choice, never yours**: list the occasions the brief hints at and ask the PM to mark one, or to go on with none and say why. | `why-now` |
| C3 | **Solution vs job fork** | At least two other shapes for the same job are named (one may be no-build). If the brief's solution and the job disagree, **stop** and put the fork to the PM before writing anything else. | `job` (shapes considered) |
| C4 | **Actors can act** | Each actor/action pair is possible. Name every actor **this brief** leaves out — who else can see, change, or be affected by what it does — or say none. | `actors`, `users` |
| C5 | **Load-bearing non-goals and adjacent PRDs** | Every live PRD in `docs/prd/` whose constraints, requirements, or non-goals this initiative touches is named with the exact line it changes. A reversed non-goal is called out, not hidden. | `non-goals`, `adjacent` |
| C6 | **Kill assumption** | `Fails if ___` with an observable threshold **and a wrong behaviour of the chosen shape** — what the shape does wrong if it fails, besides nobody using it (`behaviour`) — and the evidence status of the main claim in the brief (`observed` / `assumed`). If the shape dies on a **checkable fact** (a behaviour, rule or permission nobody has checked yet), say how it is checked **before the prd gate**: a spike (`docs/spike/`), or a parked owner due by the gate. A kill fact left to a later lane means the PRD is signed on a guess. | `kill-assumption` |
| C7 | **Success is measurable** | `success-measure` names an **outcome for the actor** (not "it works"), what is counted, the threshold, the window, **and where the count lands**. If counting needs a new data flow (`data_flows.to`), say so — that is a seam for the PRD. It also names a **guardrail**: what must not get worse while success is chased, with its threshold. | `success-measure` |
| C8 | **Domain states** | Every state of the primary entity the brief names or the shape touches: **what it means** (what is true of the world in it) and **who moves it** in and out. Quote the brief where it says so. Where the brief is silent, or two sentences of it disagree (one implies a state means one thing, another the opposite), it is not settled: ask the PM, or park it with the state's owner **by the prd gate**. A shape chosen on a guessed state is chosen on a guess. | `states` |
| C9 | **Lifecycle** | The primary entity's stages — create, change, retire, dependency lost (contract `lifecycle_stage`) — each `in`, `out` with a reason, or `n/a` with a reason. A stage marked in or out is a scope the PM decides. | `states` |
| C10 | **Budget** | The **appetite**: how much the item is worth, in **waves** (shippable increments) and **by when** (a date or an event), set by the PM in round 1, **before** a shape is chosen. Price it from the candidate shapes: each names the waves it takes (`shapes[].waves`, `unpriced-shape`), and the options are the appetites those shapes need (the smallest that does the job first). Recommend an appetite, not a shape. In round 2 the shape is chosen within it, or the PM raises it knowingly (`fit: budget-raised`, asked with C10; `shape-over-budget`). Never repos: the PM cannot check them, and where the work lands is the impact map's, checked there against the appetite. | `budget` |
| C12 | **Scope and phases** | The **intent** in one line; the items **in** scope (`SCP-{nn}`, each one line); at least one item **out** of scope with **why**; and what waits for a **later** phase, with why. Then the **fit test**: does the in-scope list fit the budget (C10)? `fits` — say so; `phased` — recommend a **standalone first phase** (it ships and is useful on its own) and move the rest to `later`; `budget-raised` — only when the PM knowingly grows the budget in the **same question** (C10 + C12). The chosen shape, every state and every lifecycle stage in scope cite an `SCP` item: anything else is out of scope. Do not take on the whole problem space: an item the job does not need is `out`, an item it needs but the budget cannot hold is `later`. | `scope` |
| C11 | **Problem evidence** | How often the problem happens, what each occurrence costs and to whom, the source of those numbers, its status (`observed` / `assumed` / `none`), and **what people do today** instead. When the job you write is not the brief's own sentence, the PM confirms your rewrite. | `problem`, `job` |

## Must-ask triggers

Whether a check becomes a question is decided by these triggers, not by how
obvious the answer looks to you. When a trigger fires, the verdict is
**asked**: you put options and a recommendation to the PM, and the PM
decides. Answering it yourself is `unasked-owner-decision` — these are
`ask: always` decision kinds in `delivery-contract.yaml` (`shape`,
`adjacent-change`, `exposure`, `data-flow`, `success`, `problem-evidence`,
`domain-state`, `budget`, `scope-change`), owned by the product-manager; C9 asks `scope`.

**What a recommendation rests on.** Every question carries `rests_on`
(`prayog-skills/references/question-message.md`). A fact it rests on that is
`assumed` or `none` goes into the outline's `assumptions` (or `parked`, when
someone other than the PM must check it): an unknown you name in a question
never disappears with the answer (`unrecorded-assumption`).

| Check | Trigger — read from the outline `manifest` | Verdict |
|---|---|---|
| C1 / C3 | `jobs` has two or more entries (a **bundle**): the shapes must include each job on its own (a split), and the PM decides split or keep together before anything else | asked — the PM decides the bundle |
| C3 | `shapes` has two or more entries (no-build counts) | asked — the PM picks the shape |
| C5 | Any `adjacent` entry whose `effect` is not `stands` (live PRD or in-flight candidate) | asked — the PM accepts each change |
| C4 | Any entry in `exposures` (someone sees or receives something they did not enter) or in `data_flows` (data kept or sent beyond the request, wherever it goes: `data_flows.to`, in the team's words) | asked — the PM accepts or rejects it |
| C6 / C7 | Any entry in `thresholds` (`kill` / `success` / `guardrail`) | asked — the PM gives the number or answers "use your number" |
| C2 | `why_now.trigger` is empty | asked (`problem-evidence`) — the PM goes on without a trigger, or names one |
| C8 | Any `states` entry not `settled_by: brief` | asked (`domain-state`), or C8 parked with the state's owner |
| C9 | Any lifecycle stage `in` or `out` | asked (`scope`) — the PM accepts each stage's scope |
| C10 | Always | asked (`budget`) — the PM sets the appetite: waves and by when |
| C11 | `problem` not `settled_by: brief` | asked (`problem-evidence`) |
| C12 | The fit, unless the brief names every in, out and later item and the job fits (`scope.settled_by: brief`, `fit: fits`); and any scope item not `settled_by: brief` | asked (`scope-change`) — the PM accepts in / out / later and the fit; a raised budget is asked with C10 in the same question |

Declare the manifest honestly first; the triggers follow from it. `stands`
for a line you changed, or `[]` exposures when the shape exposes something,
is the same failure as answering for the PM. `prayog lint outline` validates the
manifest; `/run-readiness` H1 (manifest honesty) judges whether it matches
the prose.

`settled` is allowed only when no trigger fires for that check. `parked` is
only for a fact the PM cannot answer (see above). One question may cover
several checks (e.g. C6 + C7 thresholds); list them in its `checks:` line.

## Asking

Use § Question message in `write-outline`: **one question per turn**,
A/B/C table with pros and cons, a recommendation with why, then end the
turn and wait. Never write the outline in the same turn as a question.

## Output

The outline's `challenge` section is a table: C1–C12, verdict
(settled / asked / parked), one line of evidence. An `asked` row names its
`Q{n}`; the `questions` section quotes the PM's answer; the `manifest`
declares both. `prayog lint outline` fails a fired trigger whose check is not
`asked` (`unasked-owner-decision`), and an `asked` check with no answered question
(`asked-without-answer`).
