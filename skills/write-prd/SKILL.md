---
name: write-prd
description: >-
  Write a PRD candidate at docs/prd/{id}/{n}.md (n up to the contract's n-max) by challenging the
  brief. Fold answered questions into the latest n (revise). Promote a named
  candidate to docs/prd/{id}.md when the PM chooses. Use after write-outline;
  run-readiness evaluates. Revise-live folds grounding answers into
  the promoted PRD. Do not write the live PRD on the first run.
disable-model-invocation: true
---

# Write PRD

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Write the PRD by challenging the brief, following
`prayog-skills/references/prompt-architecture.md`: you **decide** (the prose),
**declare** every decision in the `## manifest`, **validate** with
`prayog lint prd`, and `/run-readiness` **judges**. Schema name: **prd**. Schema
and manifest: [references/prd-schema.md](references/prd-schema.md).

`{n}` is a **rival product shape**, not a revision number. Answers fold into
the latest `n`; do not open `n+1` to hold the same product plus answers.
`n-max` is the lock's (`artifacts.prd-candidate.n-max`). A candidate is **self-contained**: never cite another
candidate ("as candidate 1"); copy the text (`cross-candidate-reference`,
judged by readiness V5).

This skill does not score, pick the winner, or invent answers. **Nothing is
asked here**: every product question was asked in `/write-outline`, and what
the outline left open is asked by `/run-readiness`. When drafting finds a
product fact nobody settled — a state whose meaning is unclear, a stage
nobody scoped, a message nobody worded, **surface the outline did not
scope** (a repo, a role, a flow the job turns out to need), **an owner's
item nobody decided** (a data flow, an exposure, an adjacent effect, an
untrusted input) — write the PM's options as an `OPQ` (owner, default,
required-by, and the decision `kind` it settles) and point the item at it
(`open_question`); `/run-readiness` puts it to the PM, promote closes it.
Never settle it yourself, never put it to the PM here, and never leave it for
a later lane to find (`bad-pending`).

## Sequence

Pick the mode, then follow its steps in order. They are not advice.

**Only an item whose kind runs this lane** (an initiative; contract
`kind_graphs`). Any other kind refuses `wrong-kind`: triage routes it, and a
change to what users see goes through `/ground-prd`, never a PRD here.

### Draft — `n=1`, or `n+1` when readiness named a rival shape (`n < n-max`)

1. **Read** only § Read scope.
2. **Outline gate** (`n=1`): run `python3 prayog-skills/bin/prayog check write-outline {id}`. Any finding → refuse `outline-not-ready` and send the
   PM back to `/write-outline`. For `n+1`: refuse
   `unanswered-blocking-question` if `docs/readiness/{id}/questions.md` has a
   `blocks: true` row with an empty `answer`.
3. **Write the prose** at the next free `docs/prd/{id}/{n}.md`, every
   section of the schema. Never overwrite an **earlier** `n`. For `n+1`,
   write the rival shape readiness named — not `{n-1}` relabelled. A rival
   brings its own exposures, adjacent effects and data flows: record each
   decision with `source_stage: red-team` and say in prose that the PM has
   not decided it yet; `/run-readiness` asks (`unasked-owner-decision`). Never
   present such a decision as the PM's. **A rival does the same job: carry what
   is already settled.** Every assumption an earlier candidate closed keeps its
   status, evidence, note and `checked-by`; every readiness decision (`q`) is
   carried as a decision citing its question. Reopen only what this shape
   changes, in `reopens: [{ref, why}]`: `ref` is the assumption's or the
   decision's **id** (`ASM-nn`, `PDC-nn`) — never a question label, which repeats
   across the outline's and readiness's logs — and `why` says what this shape
   changes (a different choice rule, a data flow it adds or changes). **Dropping
   an item never reopens the decision on the rest**: a shape with one data flow
   fewer carries the decision for the flows it keeps — reopen only for an item
   added or changed. A reopened decision is replaced here (`replaced_by` its new
   one); a reopened assumption is open.
   The PM is then asked only that and what the shape newly raises
   (`uncarried-answer`, `bad-reopen`).
4. **Carry the outline** (`n=1`): `why-now`, `success-measure` and its
   guardrail, the kill assumption, the problem's evidence and today's
   workaround, the budget (into `constraints`), **the scope** — this PRD is
   one phase: the outline's in-scope items (`SCP`) and its later items word
   for word, its out-of-scope items as `won't` (into `non-goals`, split into
   **Won't** and **Later**) — the domain states and the
   lifecycle (into `states`), shapes considered, adjacent lines, exposures,
   the challenge table, **every outline question as a decision** with its
   `q` (and its `carried_from` when the outline carried a readiness answer), and **every outline assumption as an `ASM`** (`from_outline`, the
   fact word for word) — an unknown a recommendation rested on stays visible
   until someone closes it. Evidence keeps its status: an `assumed` fact is
   never written as `observed`. **Name who can check it**: a fact about the code or a repo is checked by the
   owner of `decision_kinds.impact`, at grounding (`confirm_by.stage: grounding`); a fact an outside party
   holds (legal, operations, a vendor) names that party, before the gate (`prd-gate`) — the PM brings its answer;
   a bet only real use settles (how users or the desk behave) is the PM's, at `release`. Keep
   `docs/outline/{id}.md`: revise, rival drafts and readiness may still read
   it. It drops at promote, with the candidates (`drop-at: promote`). Leaving
   outline content with no PRD home is `outline-content-lost`.
5. **Write the experience.** Number every journey's steps; each step says
   what the actor does and what they see. A step that changes a state cites
   its `STA`; every refusal, error, empty state and wait the actor sees has a
   `MSG` that says what happened and what they can do next (the words, or
   the wording rule); one nobody settled waits on a blocking `user-visible`
   `OPQ` (`unsettled-message`). A shape bigger than the budget
   is not drafted: it is a rival readiness names, or the PM raises the budget.
   **Stay in scope**: every CAP cites the `SCP` item it serves; the repos the
   phase touches fit the budget. Surface the job turns out to need beyond
   the scope is **discovered**, never absorbed: name it with its cost (repos,
   waves) and write an `OPQ` whose options are **cut** (not this item),
   **later** (a later phase) and **bring-in** (this phase, at that cost),
   with your recommendation; `/run-readiness` puts it to the PM.
   **Consider the whole product, don't add to it**: each surface the shape
   plainly meets (every actor who meets it, its negative paths, the products
   next to it, what already exists when it lands) is covered, out (Won't or
   Later, with why) or discovered (R12).
6. **Write the manifest** last in the file, declaring what the prose says. **Self-check each negative
   path** before you validate: the requirement it names has *that* path's trigger (its "when"). A path whose
   situation no requirement's trigger covers gets its own requirement — never the happy path's, never a
   neighbour's (readiness scores the mismatch an H1 critical).
7. **Validate**: `python3 prayog-skills/bin/prayog check write-prd {id}` (the latest candidate).
   Fix every finding in the prose **and** the manifest. Never edit only the
   manifest to pass (`manifest-dishonest`, judged by readiness H1).
8. **Stop** and end the run (§ End of run): `/run-readiness` runs in a
   **new chat or session** — the judge must not share this author's context.

### Revise — default after `/run-readiness` when blocking answers are filled

1. **Read** the latest `docs/prd/{id}/{n}.md`, `docs/readiness/{id}/questions.md`,
   the decision packet `docs/readiness/{id}/decisions.md` when there is one,
   and the readiness report. Refuse `unanswered-blocking-question` if any
   `blocks: true` row has an empty `answer`.
2. **Fold each answer** into the latest `n` only (allowed at `n-max`): the prose,
   a decision row (`source_stage: readiness`, `q`), and every manifest field
   it changes. **Closing an assumption** writes the close the answer chose: confirmed or refuted sets
   `evidence: observed` and a `status_note` naming who checked it and the source (`unevidenced-close`);
   overridden and accepted-risk keep the evidence as it was. **Closing an `OPQ-*`:** remove its row and replace **every**
   citation of it with the REQ or D that answers it (`dangling-id`). **An
   owner's changed answer in the decision packet** (another option, their own
   words, or a send-back note): a decision row with `source_stage: owner` and
   `q` the packet's id; the provisional decision it overrides names it in
   `replaced_by`. Rework only what the owner changed or sent back.
3. **Validate** with `python3 prayog-skills/bin/prayog check write-prd {id}`; fix prose and manifest together.
4. **Stop** and end the run (§ End of run).

### Promote — only after readiness recorded the PM's promote decision

Nothing is asked here: `/run-readiness` asked the promote question and
recorded the answer (`promote_decision` in its report manifest).

1. **Read** the readiness report. Refuse `promote-unasked` if it has no
   `promote_decision` (send the PM back to `/run-readiness`), and
   `unred-teamed-prd` if there is one candidate and the owner neither skipped the red team
   (`red_team_skip`) nor accepted at the loop's cap (`escalation` choice `accept`).
   Refuse `unanswered-blocking-question`.
2. Copy the candidate `promote_decision.chosen_n` to `docs/prd/{id}.md`. **Apply each of the report's
   `folds` as recorded** — its `change` in the prose, its `new` ids, its `closes` (remove the `OPQ-*` and
   replace every citation, `dangling-id`), and a decision (`source_stage: readiness`, `q`); never reinterpret
   the answer (`fold-unapplied`). Fold every other answered
   question, the red-team assumption (`assumptions`), the red-team verdict
   and the promote choice (`decisions`, `source_stage: promote`). A state or
   lifecycle stage that pointed at an `open_question` now names the decision
   readiness recorded for it (`undecided-state`, `undecided-stage`).
3. **Write the promote block** from the recorded decision, unchanged:
   `q`, `chosen_n`, `why` (the PM's words), `rival` (a refused rival, when recorded) and `answers` from
   `promote_decision`, and `readiness_recommended` from `recommend.n`
   (`promote-mismatch`, `promote-without-readiness`). Set `candidate: null`
   and drop `candidate:` from frontmatter.
4. Close or override every assumption due by `promote`
   (`assumption-open-at-gate`). Write the ≤10-line `summary` last.
5. **Validate** with `python3 prayog-skills/bin/prayog check write-prd {id}` (the live PRD once it exists).
6. Delete the working papers in the same change (`drop-at: promote`): the
   candidates `docs/prd/{id}/` and the outline `docs/outline/{id}.md`. Write
   the manifest `handoff` with **`outcome: promoted`** — `pass` would send
   the walk back to `run-readiness` — and the forge baton goes in the manifest's `handoff.forge` — never in chat
(§ Forge baton; `bad-forge`). Do not open
   the PR. End the run (§ End of run).

### Revise-live — after promote, when `/ground-prd` raised answered WHAT questions

1. Read `docs/grounding/{id}/questions.md` (and `docs/spec/{id}/questions.md`
   when `/review-spec` sent a product item back) on the service that raised
   them. Refuse `unanswered-blocking-question` if a `blocks: true` row is empty.
2. Fold every answer whose grounding item says `changes_prd: true` into
   `docs/prd/{id}.md`: prose, and a decision `{source_stage: grounding, q,
   repo}` naming the question and the service (`owner/name`) that raised it,
   so that service's `/ground-prd` sees the PRD carries it. Do not open `n+1`.
   An assumption a fold opens or reopens is closed in the same revise, from
   the grounding answer that raised it: `confirmed` or `refuted` with the
   evidence, `accepted-risk` (a bet only release settles: `confirm_by.stage: release`, `shown_false_by`;
   `checkable-accepted`) or `overridden` with the owner's explanation,
   or `carried` to the lane that checks it (`confirm_by.stage` in `carry_stage`, its `who` a delivery role of
   that lane, `if_false`, and a callout `{source: assumption, ref}`; `carried-without-plan`,
   `carried-to-outside-party` — an outside party's answer is the PM's to bring, declared).
   When the answer does not close it, stop: the service's `/ground-prd` owns
   that question. The revised PRD passes the prd gate again, which refuses an
   open assumption (`assumption-open-at-gate`).
3. Validate with `python3 prayog-skills/bin/prayog check write-prd {id}`; the manifest keeps its `handoff.forge`.

If the live PRD exists and this is not revise-live, do not rewrite it; its
manifest already carries the baton for `/open-pr`.

### Read scope

Read only: the outline (or brief), live `docs/prd/*.md`, this initiative's
own candidates and readiness papers, and `.prayog/service-catalog*.yaml`.
Another initiative's candidate may be read only to name a conflict in
`non-goals`. Never other initiatives' outlines or readiness papers,
chat and agent transcripts, or the skills repo's `tests/`
(`borrowed-answer`). Run the validators; do not read their source to learn
a format — the shapes are in [references/prd-schema.md](references/prd-schema.md). Declare
every file read in the manifest `read` list.

## End of run

Follow `prayog-skills/references/next-step.md`: **one line** (never a
paragraph) saying what this run produced, then the next steps `prayog check`
printed after `PASS` (the lines from `Next for …`), **verbatim**. Never
improvise the next step, and never print a handoff or forge block in chat.

## Inputs

1. Initiative id (`{id}`).
2. Outline at `docs/outline/{id}.md` (draft `n=1`).
3. Prior candidates under `docs/prd/{id}/` and the latest readiness report
   (revise, draft `n>1`, promote).
4. `docs/readiness/{id}/questions.md` with every `blocks: true` row answered
   (revise, draft `n>1`, promote).
5. Promote: the PM's named `n` (may differ from the recommendation).
6. Revise-live: the service's `docs/grounding/{id}/questions.md`.

Record the upstream you read (the outline, contract `steps.write-prd.consumes`)
in the manifest's `sources`, pinned to the commit you read it at, and whatever
was not as it should be in `callouts` — `prayog-skills/references/sources.md`.

## Outputs

- **prd-candidate** → `docs/prd/{id}/{n}.md` (`n-max`, lock)
- **prd** (promote only) → `docs/prd/{id}.md`

Do **not** write `pr-body.md`. The GitHub PR description is
evidence-off-tree. `/open-pr` composes it from the live PRD
(`body-from`).

### Forge baton (promote / live present)

Do not commit, push, or open a PR. The live PRD's manifest `handoff` carries
the baton for `/open-pr`, every placeholder filled; the workflow pin
owns the action, draft and labels, so leave them out (`bad-forge`):

```json
"handoff": {
  "stage": "write-prd", "outcome": "promoted",
  "forge": {
    "title": "prd: <id>",
    "body-from": "docs/prd/<id>.md",
    "includable": ["docs/prd/<id>.md", "docs/readiness/<id>/report.md", "docs/readiness/<id>/questions.md"]
  }
}
```

`/commit-workspace` may stage **only** `includable`, plus the promote drops
(the deletions of `docs/prd/<id>/` and `docs/outline/<id>.md`, `drop-at:
promote`), which ride in the same commit. Harness, pin,
submodule, and `AGENTS.md` stay unstaged. If `pr-body.md` is already in
the tree, do not add it; `/sign-gate` prd deletes the readiness folder.

### Required sections

Every section in [references/prd-schema.md](references/prd-schema.md), in its
order, ending with `manifest`. Depth sections (N/A with why is allowed):
`why-now`, `success-measure`, `capabilities`, `negative-paths`, `contracts`,
`nfr`, `assumptions`, `decisions`, `seams`. One heading set — the #50
standard's `intent`, `requirements`, `journeys`, `constraints`,
`open-questions` and the golden `job`, `actors`, `non-goals` are all in the
schema's list, each once. The manifest is the checked copy; the prose cites
ids (`CAP-01`, `STA-02`, `MSG-01`) for people. Small initiatives may use the schema's
**compact form** (`form: compact`). WHAT not HOW: a control or layout from
the brief goes to `decisions`, not REQ text.

## Stamp

Write these fields on each candidate and on the live PRD. `skill` is this
skill. `contract-version` is 3. Candidates also stamp `candidate: {n}`.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-prd |
| skill-version | 3.0.0-rc.9.1 |
| kind | the item's kind, as triage recorded it (contract `kind_graphs`). Never `feature`. |
| repo | `owner/name` of the meta repo |
| role | product-manager |
| lane | pm (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Draft and revise write `docs/prd/{id}/{n}.md` only; promote writes
   `docs/prd/{id}.md` and deletes `docs/prd/{id}/`. Do not write the spec or
   tests. Do not write the live path until the PM names `n`.
2. Never overwrite an **earlier** `{n}`. Never emit `{n}>4`. After answers
   the default is **revise**; opening `{n+1}` only to store answers is a
   failed run.
3. Every schema section and a complete `## manifest`. The manifest declares
   what the prose says; changing only the manifest to pass the validator is
   a failed run (`manifest-dishonest`).
4. `prayog check write-prd` passes before you stop. Its findings include
   `manifest-drift`, `dangling-id`, `uncovered-cap`, `negative-path-gap`,
   `decision-without-question`, `outline-answer-lost`,
   `assumption-open-at-gate`,
   `success-is-output`, `data-flow-undecided`, `input-undecided`,
   `adjacent-undecided`,
   `exposure-undecided`, `missing-challenge`, `missing-supersedes`,
   `bad-supersedes`,
   `summary-too-long`, `promote-unasked`, `promote-mismatch`,
   `promote-without-readiness`,
   `unasked-owner-decision`, `bad-stamp-lane`, `bad-handoff`,
   `borrowed-answer`, `missing-budget`, `missing-guardrail`, `problem-lost`,
   `undecided-state`, `undecided-stage`, `outline-assumption-lost`,
   `missing-scope`, `scope-lost`, `scope-grew`, `in-scope-only`,
   `repos-beyond-budget-without-bring-in`, `undecided-scope`,
   `cites-superseded-prd` (a WARN is resolved in `non-goals`).
5. Refuse `wrong-kind`, `outline-not-ready`, `unanswered-blocking-question`,
   `unred-teamed-prd`, `promote-unasked`, `outline-content-lost`.
6. Decision sources name the stage and the question title in prose, and the
   manifest carries the `q`: never a bare `Q{n}` alone — the readiness log
   drops at the prd gate.
7. Mint ids per the schema; never renumber after promote.
8. Do not score candidates or recommend another round (`/run-readiness`).
9. Labels: `prd/approved`, `prd/revised`, `prd/stale`, `kind/*`, `attr/*`,
   `hold`.
10. On promote, revise-live, or live already present: emit `handoff.forge`
    with `title`, `body-from`, and `includable`. Do not write `pr-body.md`.
    Do not open the PR. Do not `git add` outside `includable`.
11. Same skill for a person and an agent.

## How to run

**Person or agent.** Open this `SKILL.md` and the schema. Pick the mode from
§ Sequence and follow its steps. Do not fill `answer` for the PM. Do not
draft `n+1` in the same turn as `/run-readiness`. After draft or revise:
`/run-readiness`. After promote or revise-live: what `prayog check write-prd`
printed, verbatim (its next steps).

## This pin

This skill owns the PRD job.
