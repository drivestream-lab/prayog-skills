---
name: run-readiness
description: >-
  Judge one PRD paper at its workflow stage: a candidate at
  docs/prd/{id}/{n}.md, or the promoted PRD. Structure table, question log
  and a one-question-per-turn interview; exhaust blocking questions, then
  hand the paper over or send it back to revise (fold answers). It scores;
  it does not write the paper. As-built code mapping is /map-impact and,
  per service repo, /ground-solution.
disable-model-invocation: true
---

# Run readiness

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

**Bring the PRD to clarity.** Readiness turns unknowns into knowns through questions and answers, round on
round: by its end every assumption is concrete — confirmed or refuted by someone who checked it, decided by its
owner (overridden; accepted-risk for a bet), or — a code fact only — handed to the later lane that can check it
(`prayog-skills/references/assumptions.md`). A fact a role can check now closes here; a bet names its signal; the
paper never hands over while an assumption is open and nobody checks it (`unchecked-assumption`). A round that
stops asking while an unknown remains has not done its job (`unasked-unknown`).

**Judge** the PRD paper of this stage
(`prayog-skills/references/prompt-architecture.md`: Judge): scores it
against [references/checks.md](references/checks.md), asks the
blocking questions, and recommends the next
step. Every judgment is declared in the report's `## manifest`;
`prayog lint readiness` computes handover and the next step from the facts and
refuses a report that disagrees. Do **not** map the PRD onto as-built code —
that is `/map-impact` after the prd gate and `/ground-solution` on each service
(`codebase-map-from-meta`).

`{n}` is a candidate, not a revision number. Answers fold into the
candidate judged (revise), never into another. `n-max` is the lock's (`artifacts.prd-candidate.n-max`).

Three outputs, nothing else:

- **readiness-report** → `docs/readiness/{id}/report.md`
- **question-log** → `docs/readiness/{id}/questions.md`
- **decision-packet** → `docs/readiness/{id}/decisions.md`, when the item goes
  to its owner (§ Decision packet)

Do not write `docs/prd/{id}/{n}.md` or `docs/prd/{id}.md`.

## Stage

The workflow runs this judge at a stage (`workflow.yaml` `stage`; contract
`steps.run-readiness.stages`), recorded as the manifest's `stage`:

- **`candidate-<n>`** judges candidate `n`, the latest on disk. A candidate 2
  that is its manifest alone (no second shape was drafted) is closed and never
  judged.
- **`promoted`** judges the promoted PRD `docs/prd/{id}.md` (§ The promoted PRD).

A stage that is not one of these, names another candidate than the latest, is
`promoted` with no live PRD, or is not `promoted` in the prd gate's walk is
`bad-stage`. Each stage is its own loop: rounds count per stage
(`history[].candidate`) and each has the contract's cap
(`steps.run-readiness.loop`). Where the stage's outcome leads is the contract's
(`steps.run-readiness.stages`), never this report's.

## The promoted PRD

At `promoted` the candidates stay on disk but are not judged; the rows are
scored on the live PRD, and the report records no folds: the PRD's author folds every answer of
this stage, and the owner's, into it.

- **Minor** — handover **yes**: outcome `pass`. An answer the owner changed in
  the decision packet that is not a root is minor: the PRD's author folds it.
- **A new owner decision** on the promoted PRD is asked of the PM in this
  session (`answer-questions`; the PM brings every answer, an outside party's
  too) and answered in the question log, never packed in a new cycle
  (`promoted-packet-cycle`). Its answer is minor unless it changes a root, a
  kill assumption or what the outline decided; the PRD's author folds it
  (`answer-unfolded`). A PM without the answer yet leaves it open: no
  handover, and the item waits.
- **Major** — handover **no**, or an answer that changes the scope, the budget
  or the shape (a root, `decision_packet.roots`) or a kill assumption: outcome
  `findings`; the promoted PRD goes back as candidate 1 and is judged again from
  `candidate-1`. An answer that changes what the outline decided, or a refuted
  kill assumption with no replacement, is `reshape` (§ Next step).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.run-readiness.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd-candidate` (`docs/prd/{id}/{n}.md`): the candidate of your stage | yes | this lane's branch |
| `outline` (`docs/outline/{id}.md`) | no | this lane's branch |
| `prd` (`docs/prd/{id}.md`): the promoted PRD, at the `promoted` stage | no | this lane's branch |
| `delphi-summary` (`docs/delphi/{id}.md`): the Delphi panel's summary and the PM's answers after each round, at stage `candidate-1` when `/run-delphi` ran | no | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog claim` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

## Sequence

Follow these steps in order. They are not advice.

1. **Read** only § Read scope, plus
   `prayog-skills/references/question-message.md` — every question in this
   run uses it.
2. **Lint.** Run `python3 prayog-skills/bin/prayog lint prd` on every
   candidate `docs/prd/{id}/{n}.md`. Each finding is evidence for its row
   and makes that candidate's handover **no** (checks rule 9).
3. **Score blind.** For each candidate alone: R1–R18, V1–V5 and H1 from
   `references/checks.md`, every row `PASS` / `FAIL` / `N/A` with **id +
   quote**. For H1, first judge **each item** the candidate's manifest
   declares — every `adjacent` line, every `exposure`, every `data_flows`
   entry, every `untrusted_input` entry and every domain state (`STA-*`) —
   against the prose: does it hold? (`adjacent_checks`, `exposure_checks`,
   `data_checks`, `input_checks`, `state_checks`, each with the prose id and
   a quote).
   **From the second round on the same candidate, re-judge what changed**:
   the ids the revise touched and what the answers since then decide. A row
   whose text nobody touched keeps last round's verdict; a row that passed and
   now fails names what changed in `regressions` (`unexplained-regression`).
   Any item that does not hold makes H1 a critical FAIL. Count material
   FAILs and Critical. Handover **yes** = zero material FAILs, zero
   Critical, and a clean lint.
4. **Ask** (`prayog-skills/references/question-message.md` § Asking, § Targets), one question per turn, Q1 first; every FAIL or pending decision
   that needs the PM becomes a question, naming what it clears (`targets:`, § Targets): a question asks only
   its targets, so an id it merely mentions is still unasked. The open questions and assumptions come first,
   in the order below; a failing row no assumption or question stands behind comes after them. Never ask what an answer already settled — a settled `OPQ-*` is
   closed by the revise, and an assumption an answer raised (`raised_by`) or the PM brings (`brought-by`)
   waits for that answer, never asked again. **Every blocking `OPQ-*` the PM owns is asked this round**, its
   default recommended — a row never passes on a blocking open question's default, and it is not left for
   promote (`unasked-open-question`); whoever answers decides where it lands (the owner settles it, an
   `acting` answer goes to the decision packet). A blocking `OPQ-*` another role owns that the prd gate
   needs is put to the PM to bring (`brought-by:` that role, § Who answers in `question-message.md`), or the
   candidate moves it to that role's lane (`required_by`) — never left unasked (`stranded-question`).
   **Every open kill assumption (`kills_shape: true`) is asked
   this round too**, whatever raised it, (`kind: assumption`, its closes as options; `unasked-kill-assumption`) — the shape rests on
   it, so refuted now is a reshape now, not after every round. **Which close fits is its `kind`**
   (`references/assumptions.md`):
   - **a fact a role can check now** (`kind: fact`: the catalogue, a contract or the PM's data settles it) —
     asked of whoever can check it (`asked-to:`, confirmed and refuted first), whatever its evidence label;
     closed in readiness, never carried (`carried-not-code`);
   - **a code fact** (`kind: code`) — `carried` is an option: it names the later lane (`confirm_by.stage` in
     the contract's `carry_lane`), who — a delivery role of that lane, never an outside party
     (`carried-to-outside-party`) — and `if_false` (what changes when it is false); that lane must
     close it in its own register (`assumption-unclosed`). Recommend settling it now when it kills the shape and work before the
     check would be lost;
   - **an outside party's answer** (legal, security, operations, a vendor) — the PM brings it: declared on the
     party's behalf (`evidence: declared`, `declared_by`). Never offer "a planned check before signing": when
     the PM does not have it yet, the PM's answer (`answered-by: owner`) chooses the option that closes `open`
     ("I'll bring it"), so it waits in the decision packet from this round (§ Decision packet) and the PM
     brings the answer when the owner resolves the packet; it never holds the loop. A question `asked-to:`
     someone never offers `accepted-risk` (`checkable-accepted`);
   - **a market or behaviour bet** (`kind: bet`) only real use settles — `accepted-risk`, `confirm_by.stage:
     release` and `shown_false_by` the measure and threshold that will show it false (`checkable-accepted`;
     only a bet is accepted, `unsettled-fact-accepted`); never "confirmed".
   **An answer that changes what the outline decided** (its states, a window, a measure, a scope line) names
   the outline question in its meta (`supersedes: outline Q<n>`): the outline is amended through reshape,
   so every later check reads what was decided last, never a silent departure.
   A confirmed, carried or accepted kill assumption is a fold (`closes: [ASM-nn]`); a refuted one reshapes —
   unless the PM decides its replacement inside the same job this round: ask it as a `scope-change` or
   `shape` question with `replaces: ASM-nn` in its meta, and the candidate is revised, not reshaped. Never a
   `budget` answer (a budget change goes back to the outline) and never an assumption that is not refuted
   (`bad-replaces`).
   **Then every other open assumption, up to the round's cap** (`unasked-unknown`) — except one an answer
   raised (`raised_by` names that answered question): it waits for that answer and is not asked, unless it
   kills the shape (asked above). In this order: the ones a
   decision rests on (a scope cut, a chosen shape), then the rest — the low-stakes, cheap-to-reverse ones
   together in one question. **Confirmed and refuted need a check:** the record's `checked-by:` names who
   checked it and the source (a repo path, a contract, data); an answer that decides without checking is
   `overridden` (`unchecked-close`) — `accepted-risk` only for a bet real use settles. This lane does not read the
   service code itself, so a code fact **a decision of this lane rests on** is asked of whoever can read it
   (`asked-to:` the ASM's `confirm_by.who`, confirmed and refuted first) before that decision is put
   (`unchecked-rests-on`, `prayog-skills/references/question-message.md` § What the recommendation rests on).
   Only a code fact no decision of this lane rests on is **carried** to the first later lane that reads the code
   (`confirm_by.stage: impact` where the item's path has the solution lane, else `spec`; `who` the owner of
   `decision_kinds.impact`, `if_false`), where that lane closes it. **Candidate 2
   is not asked again what candidate 1's answers settled** — the job is the same:
   its carried answers are scored, and only what its `reopens` names and what
   its shape newly raises is asked (`re-asked`). Before the paper hands over, every
   `OPQ-*` still open (the non-blocking defaults) is put to the PM, one question each, its default
   recommended, and every assumption still `open` with it — the low-stakes, cheap-to-reverse ones
   together in one question — as an `assumption` question whose options are its closes: a live PRD
   carries no open product question and no open assumption at the gate (`open-question-at-gate`,
   `assumption-open-at-gate`). Only a fact no answered
   outline question settled is asked: what the outline decided is carried and scored,
   never asked again (checks rule 8). **Scope hammering** (§ Scope) decides
   what is asked: the outline's scope holds, discovered surface is put as
   cut / later / bring-in, a round stops at the contract's question cap, and
   a checkable fact goes to whoever can check it.
   **Do not write `questions.md` in a question turn** (`log-before-answer`).
5. **On each answer:** the answer closes its question in this round. Recap it in one sentence that **is its
   fold** — the exact change the answer makes to the candidate, with the ids it touches ("Recorded Q5 →
   REQ-03: wait 30 s, then 60 s, then MSG-04; OPQ-03 closes"), so the person sees the change as they answer
   and can correct it there; write it in the report's `folds` (§ Folds); pipe the question's body with a meta block (the answer, `raiser`,
   `blocks`, `round`, `applies-to`; and, for the log's stamp on the first
   record, `actor`, `actor-type`, `model`) to `python3 prayog-skills/bin/prayog ask
   record docs/readiness/{id}/questions.md` — it checks the body and runs `prayog lint questions` — and fix
   every finding. At the
   question cap (§ Scope hammering 3) ask the escalation question instead. If the PM pauses, record each open
   question with `prayog ask record docs/readiness/{id}/questions.md --open`
   (empty `answer`) and stop (`answer-questions`); the next run asks them in
   chat, one per turn, and its answer fills the open question in place.
   **A plain answer never sends the paper back on its own:** score its rows with the answer as settled
   (the row's quote cites the question). When the round hands over, the answer is a fold (§ Folds); when
   the round sends the paper back for another reason, the revise folds every answer it was sent back
   with, and the next round's lint fails V5 for one it left out (`answer-unfolded`). Only a root answer
   (`scope-change`, `budget`, `shape`) by itself sends the paper back to revise.
6. **Recommend** the next step with **numbered** reasons (§ Next step). A reason names a failing row or a
   reshaping answer — never an answer waiting for its fold (a revise or the next step folds it anyway).
7. **Write** `report.md` (§ Report) ending with `## manifest`, then run
   `python3 prayog-skills/bin/prayog check run-readiness {id}` and fix every finding. Stop.

### Read scope

Read only: this initiative's outline, candidates and readiness papers, the
brief (`prayog-skills/references/sources.md` § The brief), live
`docs/prd/*.md`, `.prayog/service-catalog*.yaml`, `.prayog/programme.json`,
and — for V2 only — other in-flight candidates' manifests (`supersedes`,
`adjacent`); and of the skills repo: this skill's own files, the shared
references this skill names (`prayog-skills/references/`), the contract and
its lock (`prayog-skills/delivery-contract.yaml`,
`delivery-contract.lock.json`) and the PRD schema
(`prayog-skills/skills/write-prd/references/prd-schema.md`). Never other
initiatives' readiness papers or outlines, another skill's files, chat and
agent transcripts, or the skills repo's `tests/` (`borrowed-answer`). Run the
validators; do not read their source to learn a format — the shapes are in
this skill. Declare every file read in manifest `read`.

## Next step

`prayog lint readiness` derives the step from the facts; declare the same one.

| Facts (checked in this order) | `recommend.action` | `n` |
|---|---|---|
| a kill assumption is refuted (its status, or an answered `assumption` question closing it refuted) and no answered `scope-change` or `shape` question applying to the judged candidate `replaces` it — or an answer changes what the outline decided (`supersedes: outline Q<n>` in its meta) and the outline does not carry it yet (`carried_from`) | `reshape` | — |
| a `blocks: true` question has an empty `answer` | `answer-questions` — the next run asks it in chat (§ Sequence 4–5) | judged |
| an answered **root** question (`decision_packet.roots`: `scope-change`, `budget`, `shape`) whose `applies-to` includes the judged candidate is not yet a decision (`source_stage: readiness`, `q`) in it | `revise` | judged |
| the judged paper is handover **no** | `revise` (at `n-max` too; never invent `n-max + 1`) | judged |
| the paper is handover **yes** | `handover` | — |
| the owner changed an answer in the decision packet (another option, their own words, or a send-back) that the paper has not folded as an `owner` decision — where the facts say `revise` or `handover` | `revise`; `reshape` when it is a root | judged / — |
| **at the cap** (contract `steps.run-readiness.loop`, per stage) — the facts above say `revise` | the **escalation question**, as `prayog-skills/references/escalation.md` § The cap and the way out defines: accept → `handover` (the paper's failing rows recorded as accepted risks), extend once → `revise`, upstream → `reshape`, stop → `stop` | as chosen |

The outcome each action hands on is the contract's (`handoff.readiness_outcome`), and where that
outcome leads at this stage is `steps.run-readiness.stages`. Do not call `/write-prd` in this turn;
do not draft or promote here.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Folds

The report records what each answer changes, so the candidate moves on without another author round and
promote applies every answer once. One entry per plain answer (not a root):
`{q, option, change, targets, closes, new}` — `option` is the letter the answer chose; `change` is the exact
words promote writes (the recap sentence); `targets` the candidate ids it changes (`REQ`, `MSG`, `STA` …);
`new` the ids it adds (absent from the candidate); `closes` the `OPQ-*` it settles. Your check
(`prayog lint readiness`) refuses a fold with no answered question, a root answer (it loops), another option than the
answer, no change, a target the candidate does not define nor the fold declares new, or an `OPQ` that is not
open (`bad-fold`), and a plain answer with no fold when the candidate moves on (`fold-missing`) — fix the fold
in this run; nothing leaves readiness with a bad fold. A revise folds every answer itself, so a report that
recommends `revise` needs no folds, and neither does one at `promoted` (§ The promoted PRD). After promote, `prayog lint prd` checks the live PRD applied each fold
(`fold-unapplied`, back to `/write-prd`).

## Questions

Each row in `questions.md`:

| Field | Rule |
|---|---|
| question | the ask |
| scenario | when it happens |
| example | a concrete case the PM can paste into the PRD |
| recommendation | preferred option **and why** (not the letter alone) |
| options | a table with columns option (the letter in bold), text, pros, cons — and closes on an assumption question; one row per option |
| raiser | product-manager |
| blocks | **true** when spec would guess a user-visible product outcome of this job; **false** for spec HOW (protocol, field names, retry). What a person is told is never spec HOW: an unsettled message blocks |
| answer | the PM's words or the chosen option's full text; empty until answered |
| round | the 1-based readiness round (`references/escalation.md` round ledger); a later round may judge the same candidate again |
| applies-to | the candidate `n` (or comma-separated `n`s) the answer must be folded into. A question about candidate 1 does not bind candidate 2 unless it lists it |

**What `prayog ask` writes** — the log, for reading it back; never type it, and
never copy it into chat, and never pipe it in (the input is the body and its meta block,
`question-message.md` § Asking 5). What you ask is the chat body of
`question-message.md` § Body, the only example of a question:

```markdown
# Questions — <id>

## Q1 — <short title> · round 1, 1 of 2

- question: <one line>
- scenario: <who, when, why the candidate cannot decide alone>
- example: <one paragraph the next candidate can carry>
- recommendation: B — <why this option and not the others>
- rests-on: <fact> [observed: <where>]; <fact> [assumed: <its register entry ASM-nn>]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | <what happens> | <one line> | <one line> |
| **B** | <what happens> | <one line> | <one line> |
| **C** | <what happens> | <one line> | <one line> |

- raiser: product-manager
- blocks: true
- kind: <a pm decision kind from the contract>
- answer: B — <the PM's words, or option B's full text>
- answered-by: owner   (or acting: whoever is acting for the owner — question-message.md § Who answers)
- round: 1
- applies-to: 1
- targets: <the ids it clears: ASM-nn, OPQ-nn, a decision, a row (question-message.md § Targets)>
```

**One order: the unknowns first** (§ Sequence 4 is the order). The open
questions and assumptions come first — the blocking `OPQ-*`, the kill
assumptions, then every other open assumption — and among them the roots
(`scope-change`, `shape`) lead, all in round one: a root answer re-shapes the
candidate and costs a round. Only then the failing rows that no assumption
or open question stands behind (a seam conflict, a missing observable REQ, a
negative path). Every
question is asked as `question-message.md` § Asking and § Targets define, and each
answer is recorded with `prayog ask` (§ Sequence 4–5). Start that interview in this turn.
**One question per turn overrides any interview skill** that asks a whole
round at once: the priority above picks the next question.

`blocks: true` holds the next step of the walk (a revise, candidate 2, the
comparison, promote, the fold) and the prd gate until `answer` is filled in `questions.md`. A chat-only
answer does not count.

## Scope

The outline fixed what this item takes on (`SCP-*`, budget, later). Readiness
holds that line — **scope hammering** — so the loop converges instead of
absorbing the problem space:

1. **Discovered surface.** The scope is the outline's; readiness never
   re-opens it. A finding that needs surface beyond it (a
   role, a flow, a CAP) is **discovered surface**, never a fix to
   fold: put it to the PM as one `scope-change` question — **cut** (not this
   item), **later** (a later phase, named in the PRD's Later list) or
   **bring-in** (this phase). Recommend cut or later unless the job fails without
   it; the PM may still bring it in, and their answer is the decision (R18,
   `scope-grew`, `undecided-scope`).
2. **One-way and two-way doors.** A decision that is expensive to undo (data
   kept or exposed, a contract other repos build on, a reversed live line)
   blocks (`blocks: true`). One that is cheap to change later is an `OPQ` with
   a default the spec uses — recorded, not blocking. Message wording is a
   two-way door: propose the words, never spend an owner question on copy
   alone; a message whose meaning presumes a surface the PRD lacks is scope
   (rule 1), not wording (R16).
3. **One cap, the contract's.** The loop's caps are contract
   `steps.run-readiness.loop`; at either, the escalation question follows
   `prayog-skills/references/escalation.md` § The cap and the way out
   (Circuit breaker). The escalation question is not counted against
   `max-questions`.
4. **Checkable facts are checked, not accepted.** An assumption with evidence
   `none` is asked of whoever can check it (`confirm_by.who`; meta
   `asked-to`, `evidence: none`), with confirmed and refuted as the first
   options (`no-confirm-option`, `unrouted-check`). When this run's papers
   already settle it (the catalogue, a contract, the live PRD), say so and
   recommend that close; accepted-risk is for what cannot be checked before
   release, never for a fact someone can check (R8, `checkable-accepted`).

## Decision packet

The packet `docs/readiness/{id}/decisions.md` is defined once in
`prayog-skills/references/decision-packet.md`: what goes in (answers given for
the owner, and answers the owner brings from an outside party), each entry,
the order, the cap and the next run. What is this lane's own:

1. **When.** An answer the owner brings from an outside party is entered in the
   round it is given, whatever the outcome. Every other answer given for the
   owner (`acting` or `policy`) is entered when the paper hands over (`handover`)
   or the loop reaches its cap with the escalation question open
   (`owner-decisions-unpacked`).
2. **It never holds a candidate loop.** The packet collects its entries
   through the candidate stages; its owner resolves it after promote. A packet
   awaiting its owner changes no step of this judge on a candidate. The
   promoted PRD is judged only once the owner has resolved the packet and
   reviewed it (`judged-before-resolved`).
3. **A changed answer** is folded by the author's revise as a decision with
   `source_stage: owner` and `q` the packet's id (replacing the provisional
   decision, `replaced_by`) — or `reshape` when it is a root, and every answer
   that rested on it is asked again.

## Report

Sections: `impact`, `grounding` (catalogue seams only — who might care; never
as-built), `questions`, `eval` (the judged paper's R/V/H tables with id + quote,
counts, handover, recommendation with numbered reasons), and `manifest` last.

### Manifest

```json
{
  "id": "<id>", "stage": "candidate-1", "round": 1, "history": [], "escalation": null,
  "read": ["docs/prd/<id>/1.md", "docs/prd/<other-id>.md", ".prayog/service-catalog-….yaml"],
  "candidates": [
    {"n": 1, "handover": "yes", "rows": {
      "R1": {"verdict": "PASS", "quote": "job: \"…\""},
      "R7": {"verdict": "PASS", "material": true, "quote": "…"},
      "V2": {"verdict": "FAIL", "severity": "critical", "quote": "REQ-05 vs <other-id> REQ-3"},
      "H1": {"verdict": "PASS", "severity": "none", "quote": "counted_by actor = REQ-03 counts picks"}
    },
    "adjacent_checks": [
      {"prd": "<other-id>", "line": "the line as the candidate quotes it", "declared_effect": "stands",
       "holds": false, "prose_id": "REQ-01", "quote": "REQ-01 changes what the quoted line forbids"}
    ],
    "exposure_checks": [
      {"what": "the exposure as the candidate names it", "holds": true, "prose_id": "PDC-03", "quote": "…"}
    ],
    "data_checks": [
      {"data": "<as the candidate names it>", "to": "<where it goes>", "holds": true, "prose_id": "PDC-04", "quote": "…"}
    ],
    "input_checks": [
      {"input": "<as the candidate names it>", "holds": true, "prose_id": "REQ-02", "quote": "…"}
    ],
    "state_checks": [
      {"id": "STA-01", "holds": true, "prose_id": "STA-01", "quote": "…"}
    ],
    "pending_decisions": [
      {"n": 2, "decision": "PDC-03", "q": "Q2"}
    ]}
  ],
  "recommend": {"action": "handover", "reasons": [{"id": "1", "text": "candidate 1 is handover yes (R/V/H all PASS)", "candidate": 1}]},
  "handoff": {"stage": "run-readiness", "outcome": "pass"}
}
```

| Key | Values and rule |
|---|---|
| `stage` | the workflow stage judged: `candidate-<n>` (the latest candidate) or `promoted` (§ Stage; `bad-stage`) |
| `candidates[].rows` | every R1–R18, R7a, R7b, V1–V5, H1; `verdict` `PASS` / `FAIL` / `N/A`; non-empty `quote` |
| V / H rows | `severity` `none` (PASS / N/A) or `should-fix` / `critical` (FAIL) |
| `R7` | `material: true` when an obvious surface is missing |
| `handover` | `yes` / `no` — must equal the rows and the lint (`handover-mismatch`, `lint-overruled`) |
| `recommend.action` | `answer-questions` / `revise` / `handover` / `reshape` / `stop` — must match § Next step (`wrong-next-step`); `handover` needs every answer given for the owner in the packet (`owner-decisions-unpacked`) |
| `adjacent_checks` / `exposure_checks` | one entry per candidate manifest `adjacent` line / `exposure` (matched on `prd`+`line` / `what`): `holds` true/false, a `prose_id` defined in the candidate, a `quote` (`unjudged-adjacent`, `unjudged-exposure`, `thin-check`) |
| `data_checks` / `input_checks` | one entry per candidate `data_flows` entry (matched on `data`+`to`) / `untrusted_input` entry (matched on `input`) (`unjudged-data`, `unjudged-input`) |
| `state_checks` | one entry per candidate `ids.states` entry (matched on `id`): is the state used in the declared meaning everywhere? (`unjudged-state`) |
| `pending_decisions` | every candidate decision of an `ask: always` kind (contract `decision_kinds`) that its owner has not made names the readiness question that puts it to the owner (`unasked-owner-decision`); while any is pending, that candidate's handover is **no** |
| `handoff` | `{stage: run-readiness, outcome}`: the outcome follows `recommend.action` (contract `handoff.readiness_outcome`: `answer-questions` → `needs-input`, `revise` → `findings`, `handover` → `pass`, `reshape` → `reshape`, `stop` → `failed`); never `next` (`bad-handoff`). Shared fields: `prayog-skills/references/manifest-core.md` |
| H1 | its quote cites a prose id; any `holds: false` → H1 `FAIL` / `critical` (`honesty-overruled`) |
| `regressions` | `[{row, changed}]`: each row that passed last round on this stage and fails now (`references/checks.md` rule 10); `changed` is a non-empty **list** of strings, each an id the revise touched (`REQ-03`) or an answered question (`Q12`) (`unexplained-regression`) |
| `round`, `history` | the round ledger (`references/escalation.md`): every earlier round kept, in order (`lost-history`), each naming the `candidate` it judged, with `failed` every row that failed in it, should-fix included — rounds count per stage, so each stage has its own cap |
| `context_gaps` | `{"<round>": n}`: the questions in `questions.md` tagged `context-gap` in each round up to this one (`prayog-skills/references/question-message.md` § Context gaps; `bad-context-gap`, `bad-intake-cite`) |
| `consistency` | `true` exactly when this round's only failures are lint-fixable consistency (`references/checks.md` rule 11), and kept on its history entry: such a round is not spent against the cap (`bad-consistency-round`) |
| `escalation` | at the cap: `{q, choice, why, accepted?, extra_rounds?}` — `accept` lists every failing row of the judged paper with its risk (`uncovered-risk`); `extend` once (`second-extension`); missing at the cap is `unescalated-exhaustion` |
| `folds` | one entry per answered question that is not a root and not yet in the judged paper, when the next step is not `revise` (§ Folds; `fold-missing`, `bad-fold`) |
| `recommend.reasons` | numbered `[{id, text, candidate | rows}]`; each cites a candidate (`candidate: 1`) or rows (`rows: [H1]`) (`unanchored-reason`) — no procedural filler |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-readiness |
| skill-version | 3.0.0-rc.10 |
| kind | the item's kind, as triage recorded it (`workflow.yaml` `kinds`). Never `feature`. |
| repo | `owner/name` of the meta repo |
| role | product-manager |
| lane | pm (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only the three readiness paths. Do not edit candidates or the live
   PRD. Do not promote. Do not call `/write-prd`.
2. Score every candidate **blind** with id + quote, including H1. Handover
   yes only with zero material FAILs, zero Critical and a clean lint.
3. Every question carries the full `question-message.md` body: choice table
   (`| Choice | Pros | Cons |`), **Example to paste**, **Recommendation**
   and **Why:**. One question per turn; never dump Q1–Qn together.
4. Clerk `answer` into `questions.md` in the same turn as the recap.
   Chat-only clerking is a failed run.
5. Answers fold into the judged paper (revise), never into another
   candidate. Never invent a candidate past `n-max`.
6. `prayog lint readiness` passes before you stop: `bad-stage`, `missing-row`,
   `unquoted-verdict`, `bad-severity`, `lint-overruled`, `handover-mismatch`,
   `question-log`, `wrong-next-step`, `unexplained-regression`,
   `over-question-cap`, `unnumbered-reasons`, `unanchored-reason`,
   `decision-packet`, `owner-decisions-unpacked`, `judged-before-resolved`,
   `promoted-packet-cycle`,
   `unjudged-adjacent`, `unjudged-exposure`, `unjudged-data`,
   `unjudged-input`, `unjudged-state`, `unasked-owner-decision`, `bad-stamp-lane`,
   `bad-handoff`, `honesty-overruled`,
   `thin-check`, `borrowed-answer`.
6a. **Turn discipline** — no file validator can see these; they are
    judged from the transcript (evals): one question per message, the body
    shown in chat (`body-not-shown`), no question tool
    (`picker-call`), and the log written only with the answer
    (`log-before-answer`). Each is a failed run.
7. Do not map as-built code from meta (`codebase-map-from-meta`).
8. The prd gate's pull request deletes `docs/readiness/{id}/` (`drop-at: prd`).
9. Same skill for a person and an agent.

## How to run

**Person or agent.** Open this `SKILL.md` and `references/checks.md`.
Follow § Sequence. Never put two questions in one reply. Do not invent
`answer`. Do not emit `open_pr`.

**Fresh context.** The judge must not share the author's context. Run
`/run-readiness` in a new chat or session (or as a sub-agent given only the
files in § Read scope), never in the conversation that drafted or revised
the paper. A judge that remembers writing the candidate grades its own
reasoning, not the document.

**A second pass by the same role.** The pm lane has one persona
(`lanes.pm.personas`): readiness is that role reading the candidate a second time, with the
same rubric the author wrote to — a new chat drops the transcript, not the
incentive to make the manifest agree with the prose. Score it as that, and
add no row that assumes a different person is reading. The independent check
is the planted evals (`evals/planted/`), which plant a known defect and
expect this judge to find it.

## This pin

This skill owns readiness.
