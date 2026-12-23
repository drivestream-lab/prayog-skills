# Readiness checks

Three passes on the paper the stage judges (`SKILL.md` § Stage): the candidate, or the promoted PRD. The
schema they check is `skills/write-prd/references/prd-schema.md`.

## Rules

1. **Blind first.** Score the paper alone, with only that file, this
   rubric, the outline (if still present), and adjacent live PRDs. Do not read
   another candidate to fill its gaps.
2. **Evidence.** Every row is `PASS` / `FAIL` / `N/A` plus **id + quote** from
   the candidate (or "absent"). **N/A comes from the shape**, and is never a
   FAIL: a shape with no durable entity (`lifecycle.entity: null` with why)
   makes R17 N/A; one with no human-facing actor (`user_facing: false`) makes
   R16 N/A (`na-scored-fail`). A system actor's journey is its inputs and
   outputs — what it receives, what it returns or emits, and what happens
   when an input is missing or wrong — scored under R14 and R4, not R16. A verdict without a quote is a failed run.
3. **Same rubric, every stage and every round.** No ad-hoc criteria mid-run. Do not prefer
   the later or longer file.
4. **Handover yes = zero material FAILs** in pass 1 **and** zero Critical in
   pass 2. Prose summaries are not a handover signal.
5. A FAIL whose fix needs a PM decision becomes a `questions.md` row
   (`blocks: true` when spec would guess a user-visible outcome).
6. **The brief is not a reason.** A decision whose only why is the brief
   ("the brief says", "named in the brief") is a guess-point: raise it as a
   question (`blocks: true` when it changes what the user sees).
7. **Manifest honesty.** A candidate's `manifest` must agree with its
   prose — scored as row **H1** (pass 3) (`references/prompt-architecture.md`:
   Judge).
8. **Carried, not re-judged.** What the outline's answered questions
   settled — the objective, the problem's evidence and workaround (R1), the budget (R1),
   the outline's assumptions (R8), the kill, success and guardrail thresholds
   (R15), the states and lifecycle (R17), the scope: in, out and later
   (R18) — is the PM's, decided once. On those parts the row PASSES when the
   candidate cites the outline decision (`source_stage: outline` with its
   `q`, or `settled_by` the brief or the catalogue) and its words still match
   the outline's, and FAILS when it was dropped or its words changed. Do not
   re-score the choice, and open a question only for a fact no answered
   outline question settled (or for discovered surface, R18). A carried
   decision you think is wrong is a `reshape` reason, not a re-ask.
9. **Lint is evidence.** `prayog lint readiness` runs `prayog lint prd` on the
   candidate: a finding fails **the row below** and makes handover **no**; a table
   PASS never overrules it (`lint-overruled`). On a V or H row the FAIL takes the
   severity that row's table gives; whichever it is, handover is no. `WARN
   cites-superseded-prd` is a V2 finding.

   | Row | `prayog lint prd` findings that fail it |
   |---|---|
   | R1 | `missing-budget`, `malformed-weeks`, `missing-challenge`, `missing-objective`, `objective-changed`, `objective-outside-scope`, `problem-lost`, `repos-in-pm-lane` |
   | R2 | `uncovered-cap` |
   | R4 | `negative-path-gap` |
   | R5 | `exposure-undecided` |
   | R7a | `input-undecided` |
   | R7b | `data-flow-undecided` |
   | R8 | `assumption-open-at-gate`, `assumption-without-confirm`, `carried-words-changed`, `outline-assumption-lost`, `re-asked`, `unasked-kill-assumption`, `unasked-unknown`, `unchecked-assumption` |
   | R9 | `unasked-open-question`, `unasked-owner-decision` |
   | R15 | `bad-destination`, `missing-guardrail`, `success-is-output` |
   | R17 | `undecided-stage`, `undecided-state` |
   | R18 | `in-scope-only`, `missing-scope`, `scope-grew`, `scope-lost`, `scope-stance-undecided`, `undecided-scope` |
   | V2 | `adjacent-undecided`, `cites-superseded-prd`, `missing-supersedes` |
   | V5 | `answer-unfolded`, `bad-handoff`, `bad-pending`, `bad-stamp-lane`, `borrowed-answer`, `dangling-id`, `decision-without-question`, `manifest-drift`, `outline-answer-lost`, `unqualified-external-id` |

10. **A regression is a row that passed.** From the second round on the same
    stage, a row that **passed** last round and fails now names what changed
    (`regressions`, `unexplained-regression`). A row that failed last round —
    should-fix included — has not passed: it is listed in that round's
    `history[].failed`, and failing it again, at any severity, is no regression.

11. **A consistency round is not spent.** A round whose only failures are
    lint-fixable consistency — `manifest-drift`, `dangling-id`,
    `unqualified-external-id`, `carried-words-changed`: a summary that
    disagrees with its table, an id that does not exist, words that drifted —
    is marked `consistency: true` in the manifest and in its history entry
    (`references/escalation.md` § The round ledger), and does not count
    against the round cap: the cap counts rounds spent on unknowns
    (`bad-consistency-round`).

## Pass 1 — delivery bar (R1–R18)

| ID | Bar | Material | PASS when |
|----|-----|----------|-----------|
| R1 | Job explicit | yes | Job, why-now, if-we-do-nothing, shapes considered. A why-now that names a decision ("the PM chose") instead of an event or need FAILS The problem's evidence — how often, what it costs and to whom, the source, its status — and what people do today, as the outline carried them (rule 8); evidence written as `observed` that the outline had as `assumed` FAILS. The budget — the appetite in whole weeks (and by when, if the PM gave one) — is in `constraints`, carried from the outline; it is never judged against the size of the shape. The objective (`prayog-skills/references/objective.md`), carried word for word: a candidate whose outcome or first phase is narrower than the objective FAILS — an outcome that serves less than the objective's outcome or jobs, or a first phase that leaves out a `first_release_must` item or breaks a `must_hold` line. |
| R2 | CAP → REQ trace | yes | Every CAP has ≥1 REQ; every REQ cites a CAP |
| R3 | Observable acceptance | yes | Each REQ: condition + observable result + evidence type; no "fast/intuitive" |
| R4 | Negative paths | yes | Per happy-path CAP: error / empty / unavailable / waiting / repeat / unauthorized / partial, or N/A with why it matters. **Waiting** has its own visible state and a bound before failure, and the bound is a **duration**; "waiting is the same as no answer", or a bound that is not a duration, FAILS |
| R5 | Actors can act | yes | Every actor/action pair possible, including actors the candidate omits (anyone else who can see, change, or be affected by what it does) |
| R6 | Contracts | yes | Cross-repo or new data destination has `CTR-*` (operation, meaning, errors) or "no new boundary" with why. Provider and consumer are **services or external systems**; a person, or a service with itself, is not a contract (that is a data flow or internal) — FAIL |
| R7 | NFR | yes* | Every area of the lock's `nfr_areas` specified or N/A with why (in `form: compact`, one shared why for the N/A areas is enough). *Material when an obvious surface is missing (an untrusted input = security; a data flow = privacy) |
| R7a | Untrusted input | yes | Every input a user, another system or a file supplies that is rendered, stored or forwarded states how it is made safe in nfr Security and in `untrusted_input`. An input the REQs show back, store or forward with no handling → FAIL |
| R7b | Data flows | yes | Everything kept or sent beyond the request states where it goes, who can see it, how long it is kept and its basis, in nfr Privacy and in `data_flows`. A flow the REQs imply (client storage, a log, a URL, a message to a person, a third party, another repo) that is not declared → FAIL |
| R8 | Assumptions | yes | Each has its kind, evidence status, dependent REQs, default if false, confirm-by (who, and when: readiness for a fact a role checks now; a later lane of `carry_lane` for a code fact, `carried`; release for a bet only real use settles — `references/assumptions.md`), status; none is still `open` at the prd gate; every outline assumption is carried word for word (rule 8). A confirm-by that names promote holds whatever the evidence. Evidence that shows an assumption false makes it `refuted` (never `overridden`): a refuted **kill** assumption means `reshape`, nothing is scored; the owner may instead accept a non-kill one as `accepted-risk` Every outline assumption is an `ASM` (`from_outline`). **A proxy never confirms**: evidence about something else — a similar system, a test setup, a document that describes intent, the agent's own reading — leaves the assumption `assumed`; only the owner may then accept it as `accepted-risk`. `confirmed` quotes evidence about the thing itself. A **checkable fact** (evidence `none`) is put to whoever can check it (`confirm_by.who`), with confirmed and refuted as the first options; closing it as `accepted-risk` while the code, contract or catalogue this run read could settle it FAILS. |
| R9 | Open questions first-class | yes | Every guess-point is `OPQ-*` with owner, blocking, required-by, default |
| R10 | Non-goals load-bearing | yes | Adjacent surface + why; adjacent live PRD lines that change are named |
| R11 | WHAT not HOW | yes | No control, layout, storage, route, framework in REQ text |
| R12 | Whole product considered | yes | The surfaces the chosen shape plainly meets — every actor who meets it (staff, support and operations too), its negative paths, the products next to it, and what already exists when it lands (requests in flight, old data) — are each **considered**: covered (a REQ, journey or MSG), out (Won't or Later, with why) or **discovered** (decided under R18). PASS on that evidence; never require a surface the brief and outline did not name — new surface is discovered surface (R18), never a pass here. A surface the shape plainly meets that is silent (not covered, out or discovered) FAILS |
| R13 | Seams match catalogue | no | Every CAP maps to a catalogue service |
| R14 | CAP ↔ journey binding | yes | Every CAP lists ≥1 `JRN-*` or explicit defer; every cited `JRN-*` is defined Every journey has numbered steps, starts from the actor's trigger and ends in an outcome the actor sees; a journey a CAP cites exercises that CAP. A one-line journey FAILS. |
| R15 | Success measurable | yes | The outline's kill, success and guardrail thresholds are carried with their words (rule 8). Counted thing, threshold, window, destination; destination consistent with `contracts` and `nfr`. Measures an outcome for the actor; an acceptance test ("100% match", "works in a staff check") FAILS. **The counted thing is an action of the actor named in this candidate.** A count of what the product itself did (its outputs, its accuracy) FAILS even when people are in the count (`success-is-output`) A **guardrail** names what must not get worse, with its threshold and window; the kill threshold names the shape's wrong behaviour, not only low use. |
| R16 | User-facing detail | yes | Each journey step says what the actor does and what they **see**. Every refusal, error, empty state and wait an actor meets — every actor, including staff and admins — has a `MSG-*` that tells them **what happened and what they can do next**. Exact words are optional: the words or a wording rule that names both pass. A message nobody settled is an `OPQ` of kind `user-visible` with `blocks: true` (`unsettled-message`), never a guess. Settled means what it says (what happened, what to do next) is decided: exact words are a two-way door, never an owner question on their own — propose them as the wording rule in a fold. A message that presumes something the PRD does not have (a permission, an account, a limit, a role) is new scope hidden in copy: put it as `scope-grew` (cut / later / bring in), never as wording. "Show an error", a refusal that names no next action, or a wait with nothing said FAILS |
| R17 | States and lifecycle | yes | The outline's states and lifecycle stages are carried (rule 8). Every `STA-*` has one meaning and a mover, and every REQ, journey and message uses it in that meaning (one state read two ways FAILS). Every lifecycle stage — create, change, retire, dependency lost — is in (covered by a REQ or journey), out with why, or n/a with why; a dependency the shape relies on that can be lost has its negative path |
| R18 | Scope fit | yes | The candidate is **one phase** of the outline's scope, carried (rule 8): every CAP serves an in-scope item (`SCP-*`); won't and later are named with why, the outline's later items word for word. Surface found after the outline is **discovered**, never absorbed: it is named and decided by the PM — **cut** (not this item), **later** (a later phase) or **bring-in** (this phase). A CAP or REQ beyond the scope with no such decision FAILS, and so does a candidate whose scope grew between rounds without one. |

## Pass 2 — consistency (V1–V5)

| ID | Check | Severity when it fails |
|----|-------|------------------------|
| V1 | **Purity** — REQ text is a requirement, not a solution or a design A `MSG-*` states words or a wording rule, never a component, colour or layout. | Should fix |
| V2 | **Adjacent PRDs** — no contradiction with a live PRD in `docs/prd/` (constraints, requirements, non-goals) unless the line is named in `non-goals` and `decisions`. A line **read as** something narrower (manifest effect `read-as`) needs a decision the PM made (`adjacent-undecided` in lint; whether the reading is fair is judged here). Also read the `supersedes:` of **in-flight candidates** (`docs/prd/*/`): a PRD that builds on a PRD another initiative supersedes names that initiative and says what happens if it lands first (`cites-superseded-prd`) | **Critical** |
| V3 | **Ambiguity** — scan every REQ, negative-path, nfr and success-measure cell for the vague list below, and for "same as / as before" pointing at behaviour not defined here or in a named PRD | **Critical** if spec would guess a user-visible outcome, else Should fix |
| V4 | **Intra-document** — sections agree (e.g. success-measure needs a destination but `nfr` operations says "no server state"; `form: compact` claimed while data is stored or a second repo is touched) | **Critical** |
| V5 | **Cross-references** — every cited id (`CAP/REQ/J/CTR/OQ/A/D`) exists in this candidate (a closed `OPQ-*` still cited fails); no citation of another candidate or of a walk-time paper (`readiness`, `outline`, bare `Q{n}`) in the prose — a decision's source (`source_stage` and `q`, the decisions table's Source column, rule 8's carried outline decision) is where it came from, never a citation; no files outside the repo (v2 S3) other than the brief's, cited by name and section (`references/sources.md` § The brief) | Should fix; **Critical** when the dangling text carries a user-visible rule |

### V3 vague list

Flag every hit with id + quote; PASS only with zero unexplained hits.

| Pattern | Words |
|---|---|
| Weak modal | should, may, could, might, ideally |
| Unbounded speed / size | fast, quick, immediately, instantly, real-time, responsive, large, small, many, few, some |
| Escape hatch | appropriate, relevant, as needed, if applicable, etc., and so on, similar, reasonable |
| Unmeasurable quality | intuitive, seamless, easy, user-friendly, clean, simple, better, improved |
| Either/or result | "X, or Y" in an observable-result cell |
| Dangling reference | same as, as before, as usual, like today — when the referent is not defined |

A hit is acceptable only when the same cell bounds it ("immediately — no
waiting state is shown"). Otherwise rewrite or raise a question.

## Recommendation shape

List the reasons for the recommended step as **numbered** points, each citing
the candidate or the rows it rests on (`recommend.reasons`).

## Pass 3 — manifest honesty (H1)

| ID | Check | Severity when it fails |
|----|-------|------------------------|
| H1 | **Manifest honesty** — judged **item by item**: every `adjacent` line (does any REQ, journey or summary contradict the declared effect? a line declared `stands` that the shape changes or reads narrowly is a FAIL), every `exposure` (is its `audience` who the shape really shows or sends it to, and is its `basis` `not-personal` only when no personal data is shown?), every `data_flows` entry and every `untrusted_input` entry, each recorded with its prose id and quote in the report manifest; then every other declared field agrees with the prose: `success.counted_by` (does the prose count what the actor does?), `adjacent[].effect` (does a REQ reverse a line declared `stands`?), `exposures` (does the shape expose something not listed?), `assumptions[].kills_shape` and `evidence`, `negative_paths` (does the cited REQ cover that category?). Quote the manifest key **and** the prose id Every `STA-*` too (`state_checks`: does the prose use the state in the declared meaning?), and `problem.evidence`, `budget` and the lifecycle scopes agree with the prose. | **Critical** |

## Report shape

`eval` holds, for the paper judged: an R1–R18 table, a V1–V5 table and the H1 row
(id + quote), material FAIL count, Critical count, handover yes/no. Then the
recommendation with **numbered** reasons. The report ends with `## manifest`
(see `run-readiness` § Manifest).
