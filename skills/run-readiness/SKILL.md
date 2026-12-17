---
name: run-readiness
description: >-
  Score PRD candidates at docs/prd/{id}/{n}.md: structure table, question
  log, an interview, and a red-team rival. Exhaust blocking questions, then
  recommend revise of the latest n (fold answers). After handover yes on
  one candidate, name a different product shape for n+1 unless the PM
  skips. Then recommend which n to promote. Use after write-prd, before
  the prd gate. It scores; it does not write the
  candidate. As-built code mapping is /ground-prd on the service repo.
disable-model-invocation: true
---

# Run readiness

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

**Bring the PRD to clarity.** Readiness turns unknowns into knowns through questions and answers, round on
round: by its end every assumption is concrete — confirmed or refuted by someone who checked it, decided by its
owner (overridden, accepted-risk), or carried to the lane that can check it (a code fact to `/ground-prd`, which
maps the PRD onto the real codebase). A round that stops asking while an unknown remains has not done its job
(`unasked-unknown`).

**Judge** PRD candidates
(`prayog-skills/references/prompt-architecture.md`: Judge): scores each
candidate against [references/checks.md](references/checks.md), asks the
blocking questions, red-teams a lone ready candidate, and recommends the next
step. Every judgment is declared in the report's `## manifest`;
`prayog lint readiness` computes handover and the next step from the facts and
refuses a report that disagrees. Do **not** map the PRD onto as-built code —
that is `/ground-prd` on each service after the prd gate
(`codebase-map-from-meta`).

`{n}` is a rival product shape, not a revision number. Answers fold into the
latest `n` (`/write-prd` revise), never into `n+1`. `n-max` is the lock's (`artifacts.prd-candidate.n-max`). Grilling is
the interview; red team is the rival. Do not collapse them.

Three outputs, nothing else:

- **readiness-report** → `docs/readiness/{id}/report.md`
- **question-log** → `docs/readiness/{id}/questions.md`
- **decision-packet** → `docs/readiness/{id}/decisions.md`, when the item goes
  to its owner (§ Decision packet)

Do not write `docs/prd/{id}/{n}.md` or `docs/prd/{id}.md`. Do not pick the
winner.

## Inputs

| Upstream (contract `steps.run-readiness.consumes`) | Mandatory |
|---|---|
| `prd-candidate` (`docs/prd/{id}/{n}.md`) | yes |
| `outline` (`docs/outline/{id}.md`) | no |

Record each upstream you read in the manifest's `sources`, pinned to the commit
you read it at, and whatever was not as it should be (not signed yet, changed
since, partly read) in `callouts` — `prayog-skills/references/sources.md`. Only
a missing mandatory upstream stops the run.

## Sequence

Follow these steps in order. They are not advice.

1. **Read** only § Read scope, plus
   `prayog-skills/references/question-message.md` — every question in this
   run uses it.
2. **Lint.** Run `python3 prayog-skills/bin/prayog lint prd` on every
   candidate `docs/prd/{id}/{n}.md`. Each finding is evidence for its row
   and makes that candidate's handover **no** (checks rule 9).
3. **Score blind.** For each candidate alone: R1–R18, V1–V6 and H1 from
   `references/checks.md`, every row `PASS` / `FAIL` / `N/A` with **id +
   quote**. For H1, first judge **each item** the candidate's manifest
   declares — every `adjacent` line, every `exposure`, every `data_flows`
   entry, every `untrusted_input` entry and every domain state (`STA-*`) —
   against the prose: does it hold? (`adjacent_checks`, `exposure_checks`,
   `data_checks`, `input_checks`, `state_checks`, each with the prose id and
   a quote).
   Any item that does not hold makes H1 a critical FAIL. Count material
   FAILs and Critical. Handover **yes** = zero material FAILs, zero
   Critical, and a clean lint.
4. **Ask Q1 only** (`question-message.md` § Asking) — exactly like `/write-outline`; every FAIL or pending decision
   that needs the PM becomes a question. **Every blocking `OPQ-*` the PM owns is asked this round**, its
   default recommended — a row never passes on a blocking open question's default, and it is not left for
   promote (`unasked-open-question`); whoever answers decides where it lands (the owner settles it, an
   `acting` answer goes to the decision packet). **Every open kill assumption (`kills_shape: true`) is asked
   this round too** (`kind: assumption`, its closes as options; `unasked-kill-assumption`) — the shape rests on
   it, so refuted now is a reshape now, not after every round; one a spike confirms (`confirm_by.stage: spike`)
   has its check planned. **Which close fits depends on when its truth can be known:**
   - **knowable now** (a fact the code, catalogue, a contract or the PM's data settles) — asked of whoever can
     check it (`asked-to:`, confirmed and refuted first), whatever its evidence label; never carried;
   - **feasibility a later lane checks** (grounding, spike, spec) — `carried` is an option: it names the lane
     (`confirm_by.stage` in `carry_stage`), who — a delivery role of that lane, never an outside party
     (`carried-to-outside-party`) — and `if_false` (what changes when it is false); that lane must
     settle it (`carried-unsettled`). Recommend settling it now when it kills the shape and work before the
     check would be lost;
   - **an outside party's answer** (legal, security, operations, a vendor) — the PM brings it: declared on the
     party's behalf (`evidence: declared`, `declared_by`). Never offer "a planned check before signing": when
     the PM does not have it yet, the PM's answer (`answered-by: owner`) chooses the option that closes `open`
     ("I'll bring it"), so it waits in the decision packet and the PM brings the answer at `/resolve-decisions`; promote waits
     (`owner-decides`). A question `asked-to:` someone never offers `accepted-risk` (`checkable-accepted`);
   - **a market or behaviour bet** only real use settles — `accepted-risk`, `confirm_by.stage: release` and
     `shown_false_by` the measure and threshold that will show it false (`checkable-accepted`); never
     "confirmed".
   A confirmed, carried or accepted kill assumption is a fold (`closes: [ASM-nn]`); a refuted one reshapes —
   unless the PM decides its replacement inside the same job this round: ask it as a `scope-change` or
   `shape` question with `replaces: ASM-nn` in its meta, and the candidate is revised, not reshaped. Never a
   `budget` answer (a budget change goes back to the outline) and never an assumption that is not refuted
   (`bad-replaces`).
   **Then every other open assumption, up to the round's cap** (`unasked-unknown`), in this order: the ones a
   decision rests on (a scope cut, a chosen shape), then the rest — the low-stakes, cheap-to-reverse ones
   together in one question. **Confirmed and refuted need a check:** the record's `checked-by:` names who
   checked it and the source (a repo path, a contract, data); an answer that decides without checking is
   `overridden` (`unchecked-close`) — `accepted-risk` only for a bet real use settles. This lane cannot read the service code: a fact only the
   code settles is **carried to grounding** (`confirm_by.stage: grounding`, `who` the owner of `decision_kinds.impact`, `if_false`),
   where `/ground-prd` checks it against the repo. **A rival is not asked
   again what an earlier candidate's answers settled** — the job is the same:
   its carried answers are scored, and only what its `reopens` names and what
   its shape newly raises is asked (`re-asked`). Only a fact no answered
   outline question settled is asked: what the outline decided is carried and scored,
   never asked again (checks rule 8). **Scope hammering** (§ Scope) decides
   what is asked: the outline's scope holds, discovered surface is put as
   cut / later / bring-in, a round stops at the contract's question cap, and
   a checkable fact goes to whoever can check it. In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{id} — {title} · round {r}, {i} of {k}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`).
   **Do not write `questions.md` in a question turn** (`log-before-answer`).
5. **On each answer:** the answer closes its question in this round. Recap it in one sentence that **is its
   fold** — the exact change the answer makes to the candidate, with the ids it touches ("Recorded Q5 →
   REQ-03: wait 30 s, then 60 s, then MSG-04; OPQ-03 closes"), so the person sees the change as they answer
   and can correct it there; write it in the report's `folds` (§ Folds); pipe the question's body with a meta block (the answer, `raiser`,
   `blocks`, `round`, `applies-to`; and, for the log's stamp on the first
   record, `actor`, `actor-type`, `model`) to `python3 prayog-skills/bin/prayog ask
   record docs/readiness/{id}/questions.md` — it checks the body and runs `prayog lint questions` — and fix
   every finding; then ask the next
   question **with the full body again**, exactly like Q1 — body in your
   reply, **End your turn**. Q2 and every later question carry the same full
   body as Q1 (`short-question`). **One question per turn**: never two questions in one message. At the
   question cap (§ Scope hammering 3) ask the escalation question instead. If the PM pauses, record each open
   question with `prayog ask record docs/readiness/{id}/questions.md --open`
   (empty `answer`) and stop (`answer-questions`); the next run asks them in
   chat, one per turn, and its answer fills the open question in place.
   **A plain answer never sends the candidate back:** score its rows with the answer as settled (the row's
   quote cites the question), and promote applies the fold. Only a root answer (`scope-change`, `budget`,
   `shape`) reshapes the candidate and loops through `/write-prd` revise.
6. **Red team** — only when the latest candidate is the only one, it is
   handover yes, and the PM has not decided to skip it (§ Red team).
7. **Recommend** the next step with **numbered** reasons (§ Next step). A reason names a failing row or a
   reshaping answer — never an answer waiting for its fold (a revise or promote folds it anyway).
8. **Write** `report.md` (§ Report) ending with `## manifest`, then run
   `python3 prayog-skills/bin/prayog check run-readiness {id}` and fix every finding. Stop.

### Read scope

Read only: this initiative's candidates and readiness papers, live
`docs/prd/*.md`, `.prayog/service-catalog*.yaml`, and — for V2 only — other
in-flight candidates' manifests (`supersedes`, `adjacent`). Never other
initiatives' readiness papers or outlines, chat and agent
transcripts, or the skills repo's `tests/` (`borrowed-answer`). Run the
validators; do not read their source to learn a format — the shapes are in
this skill. Declare every file read in manifest `read`.

## Next step

`prayog lint readiness` derives the step from the facts; declare the same one.

| Facts (checked in this order) | `recommend.action` | `n` |
|---|---|---|
| a kill assumption is refuted (its status, or an answered `assumption` question closing it refuted) and no answered `scope-change` or `shape` question applying to the latest candidate `replaces` it | `reshape` — `/write-outline` | — |
| a `blocks: true` question has an empty `answer` | `answer-questions` — the next run asks it in chat (§ Sequence 4–5) | latest |
| an answered **root** question (`decision_packet.roots`: `scope-change`, `budget`, `shape`) whose `applies-to` includes the latest candidate is not yet a decision (`source_stage: readiness`, `q`) in it — it reshapes the candidate | `revise` — `/write-prd` revise | latest |
| the latest candidate is the red team's **rival**, judged and handover **no**, and an earlier candidate is handover yes | `promote` — ask the **promote question** with "revise the rival" as an option; the PM's choice of the earlier candidate closes the rival as refused (`promote_decision.rival`, `rival-refusal-unrecorded`); "revise" → `revise` latest. Never rewrite the rival into the earlier shape | an earlier handover-yes `n` |
| the latest candidate is handover **no** | `revise` (at `n-max` too; never invent `n-max + 1`) | latest |
| the owner changed an answer in the decision packet (another option, their own words, or a send-back) that the latest candidate has not folded as an `owner` decision | `revise` — `/write-prd` revise folds it; `reshape` when it is a root (`decision_packet.roots`: scope, budget, shape) | latest / — |
| two or more candidates scored, or the PM decided to skip the red team, and an owner decision was answered for the owner (`acting` or `policy`, in the outline or `questions.md`) that has no owner's answer in the packet yet | `owner-decides` — after the promote question, write the **decision packet** (§ Decision packet) | — |
| two or more candidates scored, or the PM decided to skip the red team | `promote` — ask the **promote question** (§ Promote question) | a handover-yes `n` |
| one handover-yes candidate, `n < n-max` | `draft-rival` — after the red team, ask the **red-team skip question**; on "skip", the facts become `promote` | latest + 1 |
| **at the cap** — the facts above say `revise` or `draft-rival` and `round` ≥ the workflow's `loop.max-rounds` (plus one granted extension) | ask the PM the **escalation question** (`prayog-skills/references/escalation.md`; asked like every question, step 4): accept → `promote` (the candidate's failing rows recorded as accepted risks), extend once → the action above, upstream → `reshape` (`/write-outline`), stop → `stop` | as chosen |

After this skill stops, the owner's turn is: answer the open blocking
questions in chat if a blocking row is empty; resolve the decision packet
(`owner-decides`); else revise, draft `n+1`, or promote (the next steps names it) — the promote decision is already taken in this run
(§ Promote question), so `/write-prd` promote has nothing left to ask. Do not
call `/write-prd` in this turn. Do not draft or promote here.

## End of run

Follow `prayog-skills/references/next-step.md`: **one line** (never a
paragraph) saying what this run produced, then the next steps `prayog check`
printed after `PASS` (the lines from `Next for …`), **verbatim**. Never
improvise the next step, and never print a handoff or forge block in chat.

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
recommends `revise` needs no folds. After promote, `prayog lint prd` checks the live PRD applied each fold
(`fold-unapplied`, back to `/write-prd`).

## Promote question

Promote is the PM's decision (`decision_kinds.promote`, `ask: always`); this
skill asks it, `/write-prd` executes it.

0. Before it, every `OPQ-*` still open in the candidates (the non-blocking defaults; the blocking ones
   were asked in their round) is put to the PM, one question each, its default recommended: the answer is a decision
   `/write-prd` promote folds in and the `OPQ-*` closes there. So is every
   assumption still `open` (the ones that do not kill the shape; kill assumptions were asked in their round) —
   the **low-stakes, cheap-to-reverse ones together** in one question (accept all at their defaults, or go
   through them one by one), the rest one question each — as an `assumption` question whose options are its
   closes with their impact (`prayog-skills/references/question-message.md`
   § Options are decisions). A live PRD carries no open product question and
   no open assumption (`open-question-at-gate`, `assumption-open-at-gate`).
1. When the facts require `promote`, ask **"Which candidate do you
   promote?"** in the full question-message body: one option per
   handover-yes candidate plus "neither — revise", each with pros and cons
   from the comparison; your recommendation with its **numbered** reasons
   (`recommend.reasons`); and ask for the PM's **why in their own words**.
2. If the PM names another candidate than you recommended, ask one
   follow-up: their response to **each** numbered reason.
3. Clerk both in `questions.md` like any question, and record in the
   manifest `promote_decision: {q, chosen_n, why, answers: [{reason_id,
   response}]}` — the PM's words, not yours (`promote-unasked`,
   `override-unanswered`). When the PM promotes an earlier candidate over
   a rival that failed, add `rival: {n, why}`: the rival refused and why,
   in the PM's words (`rival-refusal-unrecorded`).

**Red-team skip** works the same way (`decision_kinds.red-team-skip`, `ask:
always`): with one handover-yes candidate, after the red team, ask "Draft the
rival, or promote without one?" with your recommendation. Record
`red_team_skip: {q, why}`; on "skip", `red_team.verdict` is `SKIP` and the
facts become `promote`.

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
| applies-to | the candidate `n` (or comma-separated `n`s) the answer must be folded into. A question about candidate 1 does not bind a rival unless it lists it |

**What `prayog ask` writes** — the log, for reading it back; never type it, and
never copy it into chat. What you ask is the chat body of
`question-message.md` § Body, the only example of a question:

```markdown
# Questions — <id>

## Q1 — <short title> · round 1, 1 of 2

- question: <one line>
- scenario: <who, when, why the candidate cannot decide alone>
- example: <one paragraph the next candidate can carry>
- recommendation: B — <why this option and not the others>
- rests-on: <fact> [observed: <where>]; <fact> [assumed]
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
```

Priority: seam conflict → missing observable REQ → negative path. Every
question uses the full body of `question-message.md` in chat. Q2 and every
later question carry the same full body as Q1 (table with pros and cons,
example, recommendation and why); a shorter follow-up is a failed run
(`short-question`). **Never call a question tool** (no picker): the person replies in chat (`picker-call`).
There is one path: ask in chat, one question per turn, and record each
answer with `prayog ask` (§ Sequence 4–5). Start that interview in this turn.
**One question per turn overrides any interview skill** that asks a whole
round at once: the priority above picks the next question.

`blocks: true` holds `/write-prd` revise, draft `n>1`, promote, and
`/sign-gate` prd until `answer` is filled in `questions.md`. A chat-only
answer does not count.

## Red team

Only for a lone handover-yes candidate the PM has not decided to skip. Do not write
the rival PRD; name it. **Attack the strongest form** of each claim the
candidate rests on (its `ASM-*`, kill threshold and chosen shape) — never a
weak version — and rank what could break it by impact × likelihood ×
cheapness to test. Say plainly what holds; never invent a weakness the
candidate does not have. When the programme mounts the curated
`strategy-red-team` skill (`lanes.pm.support`; resolved by name, the way the
harness mounts it), run it on the candidate and use its ranked
kill-assumptions as input to the tests below; without it, run the tests
alone. Either way this skill keeps the gate, the ids and the questions.
Report subsection **`red-team`** with:

1. **Why** — if this job did not exist, what happens? Observed or assumed?
2. **Simplicity** — the no-build or smaller job, and why it is insufficient.
3. **Tradeoff** — explicit costs of this shape.
4. **Assumption** — `Assumption: [X]. Evidence: None / Weak / Anecdotal.`
5. **Failure** — Easy / Hard / Irreversible to un-build, and why.
6. **Alternative path** — one different shape for `n+1` doing the **same
   job**, in one or two sentences `/write-prd` can draft from. It must
   **remove at least one cost named in test 3** (e.g. a data flow, an
   exposure, a new store, a second repo) — declare it as `removes_cost`. A
   rival that keeps every cost of the candidate is `weak-rival`.

A rival that drops the core capability is a strawman (`strawman-rival`).
Once a red team has run, keep `red_team` in every later report of this
initiative (`red-team-lost`).
PM skip: ask the red-team skip question (§ Promote question); a chat-only skip
is a failed run. **A large item has no skip** — 3 or more repos, more than one
wave, a kill assumption not observed, or scope brought in after the outline
(`rival-required`): its rival is drafted **within a smaller budget**, declared
as `red_team.budget` `{repos, waves}` below the candidate's (one repo and one
wave is the floor) (`rival-over-budget`).

## Scope

The outline fixed what this item takes on (`SCP-*`, budget, later). Readiness
holds that line — **scope hammering** — so the loop converges instead of
absorbing the problem space:

1. **Discovered surface.** The scope is the outline's; readiness never
   re-opens it. A finding that needs surface beyond it (a
   repo, a role, a flow, a CAP) is **discovered surface**, never a fix to
   fold: put it to the PM as one `scope-change` question — **cut** (not this
   item), **later** (a later phase, named in the PRD's Later list) or
   **bring-in** (this phase, at its stated cost in repos and waves; the budget
   is raised knowingly). Recommend cut or later unless the job fails without
   it; the PM may still bring it in, and their answer is the decision (R18,
   `scope-grew`, `undecided-scope`).
2. **One-way and two-way doors.** A decision that is expensive to undo (data
   kept or exposed, a contract other repos build on, a reversed live line)
   blocks (`blocks: true`). One that is cheap to change later is an `OPQ` with
   a default the spec uses — recorded, not blocking. Message wording is a
   two-way door: propose the words, never spend an owner question on copy
   alone; a message whose meaning presumes a surface the PRD lacks is scope
   (rule 1), not wording (R16).
3. **One cap, the contract's.** A round asks at most the loop's
   `max-questions` (lock, `nodes.run-readiness.loop`; the escalation, promote
   and red-team-skip questions are not counted, `over-question-cap`), and the
   loop runs at most `max-rounds`. At either cap, stop asking and ask the
   escalation question, recommending **accept with the scope cut to what is
   ready**: the CAPs whose rows pass ship as this phase, the rest moves to
   Later. Extend and upstream (reshape the outline) are its other options
   (`references/escalation.md`).
4. **Checkable facts are checked, not accepted.** An assumption with evidence
   `none` is asked of whoever can check it (`confirm_by.who`; meta
   `asked-to`, `evidence: none`), with confirmed and refuted as the first
   options (`no-confirm-option`, `unrouted-check`). When this run's papers
   already settle it (the catalogue, a contract, the live PRD), say so and
   recommend that close; accepted-risk is for what cannot be checked before
   release, never for a fact someone can check (R8, `checkable-accepted`).

## Decision packet

Agents may run this loop for the owner: whoever is acting answers the owner's
questions (`answered-by: acting`), or an answer policy the owner recorded
does (`policy`). Those answers stand **provisionally** — the work goes on, and
the owner decides them all in one place before the gate. When the facts reach
promote (after the promote question) or the loop reaches its cap (with the
escalation question open), write the packet `docs/readiness/{id}/decisions.md`
(contract `decision_packet`, `prayog ask`'s packet shape):

1. **What goes in.** Every question of the item answered `acting` or `policy`
   — in the outline's `questions` and in `questions.md` — whose kind the owner
   decides (`ask: always`, and the `on-fail` defaults), one entry each.
   Escalations are never in it: the owner answers them in person already.
   Nothing answered for the owner → no packet; promote as usual.
2. **Each entry** is the original question re-asked of the owner, recorded
   with `prayog ask record docs/readiness/{id}/decisions.md --open`; its meta block
   adds `from:` (`outline Q3`, `question-log Q7`) and `provisional:` (the answer
   given for the owner), `round:` the packet's cycle, and `kind:` the decision
   kind it settles (`bad-packet-entry`). An `ask: always` kind holds the
   packet (`blocks: true`); only `on-fail` defaults may be `blocks: false`,
   which the owner may accept together (`batched-owner-decision`).
3. **Order.** Roots first — `scope-change`, `budget`, `shape`
   (`decision_packet.roots`, `roots-not-first`) — then by **impact ×
   uncertainty**: how much of the candidate the decision moves, times how
   little is known (the provisional answer rests on `none`, then `assumed`,
   then `observed` evidence). The first
   `decision_packet.cap` owner decisions are what the owner sees first. More
   owner decisions than the cap means the item is too big for one decision:
   the packet opens with a `scope-change` question recommending a smaller
   phase (`packet-over-cap`).
4. **Then recommend `owner-decides`** and stop. The owner resolves it
   (`prayog check resolve-decisions {id}` validates it); `prayog ask` keeps its header
   (`status`, `cycle`, `checked-at`).
5. **On the next run** read the packet first. An owner's answer equal to the
   provisional one confirms it — nothing to fold. Another option, their own
   words, or a send-back is **changed**: `/write-prd` revise folds it as a
   decision with `source_stage: owner` and `q` the packet's id (replacing the
   provisional decision, `replaced_by`) — or `reshape` when it is a root, and
   every answer that rested on it is asked again. A changed promote answer is
   the owner's promote: `promote_decision.owner_q` names it and `chosen_n` and
   `why` are theirs. New answers given for the owner after a fold go into the
   next cycle (`round` + 1). Past `decision_packet.send_backs` the owner's way
   out is the escalation question, never another send-back
   (`send-back-limit`).

## Report

Sections: `impact`, `grounding` (catalogue seams only — who might care; never
as-built), `questions`, `eval` (per candidate R/V/H tables with id + quote,
counts, handover, comparison, recommendation with numbered reasons),
`red-team` (when run), and `manifest` last.

### Manifest

```json
{
  "id": "<id>", "round": 1, "history": [], "escalation": null,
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
      {"data": "<as the candidate names it>", "to": "server-store", "holds": true, "prose_id": "PDC-04", "quote": "…"}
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
  "red_team": {"verdict": "RIVAL", "rival_shape": "…", "same_job": true, "assumption": "…",
               "removes_cost": "<the candidate cost the rival removes>", "budget": {"repos": 1, "waves": 1}},
  "recommend": {"action": "draft-rival", "n": 2, "reasons": [{"id": "1", "text": "candidate 1 is handover yes alone (R/V/H all PASS)", "candidate": 1}]},
  "promote_decision": null,
  "red_team_skip": null,
  "handoff": {"stage": "run-readiness", "outcome": "pass"}
}
```

| Key | Values and rule |
|---|---|
| `candidates[].rows` | every R1–R18, R7a, R7b, V1–V6, H1; `verdict` `PASS` / `FAIL` / `N/A`; non-empty `quote` |
| V / H rows | `severity` `none` (PASS / N/A) or `should-fix` / `critical` (FAIL) |
| `R7` | `material: true` when an obvious surface is missing |
| `handover` | `yes` / `no` — must equal the rows and the lint (`handover-mismatch`, `lint-overruled`) |
| `red_team` | `null`, or `RIVAL` (`rival_shape`, `same_job: true`, `assumption`) / `SKIP` (with `red_team_skip`) |
| `recommend.action` | `answer-questions` / `revise` / `draft-rival` / `promote` / `owner-decides` / `reshape` — must match § Next step (`wrong-next-step`); `owner-decides` needs every answer given for the owner in the packet (`owner-decisions-unpacked`) |
| `adjacent_checks` / `exposure_checks` | one entry per candidate manifest `adjacent` line / `exposure` (matched on `prd`+`line` / `what`): `holds` true/false, a `prose_id` defined in the candidate, a `quote` (`unjudged-adjacent`, `unjudged-exposure`, `thin-check`) |
| `data_checks` / `input_checks` | one entry per candidate `data_flows` entry (matched on `data`+`to`) / `untrusted_input` entry (matched on `input`) (`unjudged-data`, `unjudged-input`) |
| `state_checks` | one entry per candidate `ids.states` entry (matched on `id`): is the state used in the declared meaning everywhere? (`unjudged-state`) |
| `pending_decisions` | every candidate decision of an `ask: always` kind (contract `decision_kinds`) that its owner has not made names the readiness question that puts it to the owner (`unasked-owner-decision`); while any is pending, that candidate's handover is **no** |
| `handoff` | `{stage: run-readiness, outcome, next}`: the outcome follows `recommend.action` (contract `handoff.readiness_outcome`: `answer-questions` / `owner-decides` → `needs-input`, `revise` → `findings`, `draft-rival` / `promote` → `pass`); `next` is the workflow target (`bad-handoff`). Shared fields: `prayog-skills/references/manifest-core.md` |
| H1 | its quote cites a prose id; any `holds: false` → H1 `FAIL` / `critical` (`honesty-overruled`) |
| `red_team.removes_cost` | the candidate cost the rival removes (`weak-rival`); `red_team` is kept once run (`red-team-lost`) |
| `red_team.budget` | `{repos, waves}` the rival fits in; required below the candidate's when the item is large (`rival-over-budget`); a large item cannot skip the rival (`rival-required`) |
| `round`, `history` | the round ledger (`references/escalation.md`): every earlier round kept, in order (`lost-history`) |
| `escalation` | at the cap: `{q, choice, why, accepted?, extra_rounds?}` — `accept` lists every failing row of the promoted candidate with its risk (`uncovered-risk`); `extend` once (`second-extension`); missing at the cap is `unescalated-exhaustion` |
| `promote_decision` | when `recommend.action` is `promote`: `{q, chosen_n, why, answers}` — `q` is the answered promote question in `questions.md`, `chosen_n` a handover-yes candidate, `why` the PM's words; when the owner answered promote in the packet, `owner_q` names that entry and `chosen_n` and `why` are theirs; when `chosen_n` differs from `recommend.n`, `answers` holds one `{reason_id, response}` per reason (`promote-unasked`, `override-unanswered`) |
| `folds` | one entry per answered question that is not a root and not yet in the latest candidate, when the next step is not `revise` (§ Folds; `fold-missing`, `bad-fold`) |
| `red_team_skip` | `{q, why}` when the PM skipped the red team through the skip question; `red_team.verdict` is then `SKIP` |
| `recommend.reasons` | numbered `[{id, text}]`; each text cites a candidate (`candidate 1`, `n=2`) or a row / prose id (`unanchored-reason`) — no procedural filler; promote answers each id when the PM names another `n` |

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | run-readiness |
| skill-version | 3.0.0-rc.9.1 |
| kind | the item's kind, as triage recorded it (contract `kind_graphs`). Never `feature`. |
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
5. Do not recommend `n+1` to fold answers — that is revise. Never invent a
   candidate past `n-max`. Do not recommend promote of a lone candidate without a RIVAL red
   team or an answered red-team skip question (`unred-teamed-prd`).
6. `prayog lint readiness` passes before you stop: `missing-row`,
   `unquoted-verdict`, `bad-severity`, `lint-overruled`, `handover-mismatch`,
   `question-log`, `wrong-next-step`, `unred-teamed-prd`, `strawman-rival`,
   `weak-rival`, `red-team-lost`, `rival-required`, `rival-over-budget`,
   `over-question-cap`, `unnumbered-reasons`, `unanchored-reason`,
   `promote-unasked`, `override-unanswered`, `decision-packet`, `owner-decisions-unpacked`,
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
8. `sign-gate` at `prd` deletes `docs/readiness/{id}/` (`drop-at: prd`).
9. Same skill for a person and an agent.

## How to run

**Person or agent.** Open this `SKILL.md` and `references/checks.md`.
Follow § Sequence. Never put two questions in one reply. Do not invent
`answer`. Do not emit `open_pr`.

**Fresh context.** The judge must not share the author's context. Run
`/run-readiness` in a new chat or session (or as a sub-agent given only the
files in § Read scope), never in the conversation that drafted or revised
the candidate. A judge that remembers writing the candidate grades its own
reasoning, not the document.

**A second pass by the same role.** The pm lane has one persona
(`lanes.pm.personas`): readiness is that role reading the candidate a second time, with the
same rubric the author wrote to — a new chat drops the transcript, not the
incentive to make the manifest agree with the prose. Score it as that, and
add no row that assumes a different person is reading. The independent check
is the planted evals (`evals/planted/`), which plant a known defect and
expect this judge to find it.

## This pin

This skill owns readiness. The curated `strategy-red-team` skill is optional
support for the red-team step (`lanes.pm.support`); without it the five tests
plus one alternative path run alone.
