---
name: write-prd
description: >-
  Write PRD candidate 1 at docs/prd/{id}/1.md by challenging the brief, and
  fold answered questions into it (revise). Promote the candidate the PM
  chose to docs/prd/{id}.md, fold the owner's answers into the promoted PRD,
  or return it as candidate 1 after a major judgement. Use after
  write-outline. A signed PRD is never rewritten.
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

This skill writes candidate 1 (`docs/prd/{id}/1.md`) and the live PRD
(`docs/prd/{id}.md`); candidate 2 is `/write-prd-red`'s and is never touched here. Answers fold into
candidate 1; never open another candidate to hold them. A candidate is **self-contained**: never cite another
candidate ("as candidate 2"); copy the text (`cross-candidate-reference`,
judged by readiness V5).

**A signed PRD is never rewritten; until the pull request is signed, the owner's answers fold into the
promoted PRD** (§ Fold). A later lane that finds a signed PRD wrong rejects it, and the item is triaged
again as the next revision of its id (`prayog-skills/references/ids.md` § Revisions): a new item whose PRD
supersedes this one. Its answers reach this skill only through the person, as their own input in the new
item's outline.

This skill does not score, pick the winner, or invent answers. **Nothing is
asked here**: every product question was asked in `/write-outline`, and what
the outline left open is asked by `/run-readiness`. When drafting finds a
product fact nobody settled — a state whose meaning is unclear, a stage
nobody scoped, a message nobody worded, **surface the outline did not
scope** (a repo, a role, a flow the job turns out to need), **an owner's
item nobody decided** (a data flow, an exposure, an adjacent effect, an
untrusted input) — write the PM's options as an `OPQ` (owner, default,
required-by, and the decision `kind` it settles) and point the item at it
(`open_question`); `/run-readiness` puts it to the PM, and its answer closes it.
Never settle it yourself, never put it to the PM here, and never leave it for
a later lane to find (`bad-pending`).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Sequence

Pick the mode, then follow its steps in order. They are not advice. The mode is the workflow stage this
run is at (contract `steps.write-prd.stages`: `candidate-1` drafts or revises, `promote`, `fold`), or the
return after a major judgement of the promoted PRD (§ Return).

**Only an item whose kind runs this lane** (every delivery kind; the kind's graph in `workflow.yaml`
`kinds`). A kind with its own path (rollout, harness) refuses `wrong-kind`.

### Draft — candidate 1

1. **Read** only § Read scope.
2. **Outline gate**: run `python3 prayog-skills/bin/prayog check write-outline {id}`. Any finding → refuse
   `outline-not-ready`; the outline is not ready to draft from.
3. **Write the prose** at `docs/prd/{id}/1.md`, every section of the schema.
4. **Carry the outline**: **the objective**, word for word
   (`prayog-skills/references/objective.md`; `objective-changed`), `why-now`, `success-measure` and its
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
   never written as `observed`. **Name its kind and who can check it** (`prayog-skills/references/assumptions.md`):
   a code fact (`kind: code`) is checked by the owner of `decision_kinds.impact`, in the first later lane that
   reads the code (`confirm_by.stage: impact`, or `spec` where the path has no solution lane); a fact a role or
   an outside party holds (`kind: fact`: legal, operations, a vendor) names that party, in `readiness` — the
   PM brings its answer; a bet only real use settles (`kind: bet`: how users or the desk behave) is the PM's,
   at `release`. Keep
   `docs/outline/{id}.md`: every later step of the walk may still read
   it. It drops at the prd gate, with the candidates (`drop-at: prd`). Leaving
   outline content with no PRD home is `outline-content-lost`.
5. **Write the experience.** Number every journey's steps; each step says
   what the actor does and what they see. A step that changes a state cites
   its `STA`; every refusal, error, empty state and wait the actor sees has a
   `MSG` that says what happened and what they can do next (the words, or
   the wording rule); one nobody settled waits on a blocking `user-visible`
   `OPQ` (`unsettled-message`).
   **Stay in scope**: every CAP cites the `SCP` item it serves (where the
   work lands is the impact map's, never this PRD's). Surface the job turns
   out to need beyond the scope is **discovered**, never absorbed: name it
   and write an `OPQ` whose options are **cut** (not this item), **later**
   (a later phase) and **bring-in** (this phase), with your recommendation;
   `/run-readiness` puts it to the PM.
   **Consider the whole product, don't add to it**: each surface the shape
   plainly meets (every actor who meets it, its negative paths, the products
   next to it, what already exists when it lands) is covered, out (Won't or
   Later, with why) or discovered (R12).
6. **Write the manifest** last in the file, declaring what the prose says. **Self-check each negative
   path** before you validate: the requirement it names has *that* path's trigger (its "when"). A path whose
   situation no requirement's trigger covers gets its own requirement — never the happy path's, never a
   neighbour's (readiness scores the mismatch an H1 critical).
7. **Validate**: `python3 prayog-skills/bin/prayog check write-prd {id}` (candidate 1).
   Fix every finding in the prose **and** the manifest. Never edit only the
   manifest to pass (`manifest-dishonest`, judged by readiness H1).
8. **Stop** and end the run (§ End of run). The judge never shares this author's context: it runs in a
   **new chat or session**.

### Revise — candidate 1, after `/run-readiness` sends it back

1. **Read** § Read scope — the outline and the brief too, every round — with `docs/prd/{id}/1.md`,
   `docs/readiness/{id}/questions.md`, the decision packet `docs/readiness/{id}/decisions.md` when there is
   one, and the readiness report. Refuse `unanswered-blocking-question` if any `blocks: true` row has an
   empty `answer`.
2. **Fold each answer** into candidate 1: the prose,
   a decision row (`source_stage: readiness`, `q`) for **every** answered
   question that applies to it (`answer-unfolded`), and every manifest field
   it changes. Add no stance of your own: a won't or later item the outline
   lacks is the PM's (`scope-stance-undecided`), and a carried outline fact
   keeps its words — what is now known goes in its status (`carried-words-changed`). **Closing an assumption** writes the close the answer chose: confirmed or refuted sets
   `evidence: observed` and a `status_note` naming who checked it and the source (`unevidenced-close`);
   overridden and accepted-risk keep the evidence as it was. **Closing an `OPQ-*`:** remove its row and replace **every**
   citation of it with the REQ or D that answers it (`dangling-id`). **An
   owner's changed answer in the decision packet** (another option, their own
   words, or a send-back note): a decision row with `source_stage: owner` and
   `q` the packet's id; the provisional decision it overrides names it in
   `replaced_by`.
3. **Fix each of the judge's findings**, whether or not an answer is behind it: in the prose **and** the
   manifest together, never the manifest alone (`manifest-dishonest`, judged by readiness H1). A kill the
   prose states is `kills_shape: true` (`kill-drift`).
4. **What the answers add.** An assumption the report wants carried, or one an answer rests
   on, is a new `ASM` with `raised_by` naming the readiness question behind it (`bad-raised-by`). A
   decision that narrows an earlier one without overriding it names it in `refines`; the earlier one stays
   live (`bad-refines`). One that overrides names it in `replaced_by`.
5. **Knock-on edits** — a change the fold forces elsewhere (a message, a contract row, a journey step) —
   are made, and listed on the decision that caused them (`knock_on`, the ids changed; `dangling-id`).
   Rework nothing else.
6. **Validate** with `python3 prayog-skills/bin/prayog check write-prd {id}`; fix prose and manifest together.
7. **Stop** and end the run (§ End of run).

### Promote — the candidate the PM chose

Nothing is asked here: the PM answered the promote question in the comparison
(`promote_decision` in `docs/readiness/{id}/evaluation.md`).

1. **Read** the evaluation and the readiness report. Refuse `promote-unasked` when the evaluation of this
   pass records no `promote_decision`: the comparison and the PM's answer come first (where the walk
   goes is `prayog-skills/references/next-step.md`'s). Refuse `unanswered-blocking-question`.
2. Copy candidate `promote_decision.chosen_n` to `docs/prd/{id}.md`. **Apply each of the report's
   `folds` as recorded** — its `change` in the prose, its `new` ids, its `closes` (remove the `OPQ-*` and
   replace every citation, `dangling-id`), and a decision (`source_stage: readiness`, `q`); never reinterpret
   the answer (`fold-unapplied`). Fold every other answered question and the promote choice
   (`decisions`, `source_stage: promote`). A state or lifecycle stage that pointed at an `open_question` now
   names the decision readiness recorded for it (`undecided-state`, `undecided-stage`).
3. **Write the promote block** from the recorded decision, unchanged: `q`, `chosen_n` and `why` (the PM's
   words) from `promote_decision` (`promote-mismatch`). Set `candidate: null` and drop `candidate:` from
   frontmatter.
4. Close or override every assumption due by `promote` (`assumption-open-at-gate`). Write the ≤10-line
   `summary` last.
5. Write the manifest `handoff` with **`outcome: promoted`** and no forge baton (`bad-forge`): the owner's
   review comes next, not the pull request. The candidates, the outline and the readiness papers stay
   (`drop-at: prd`).
6. **Validate** with `python3 prayog-skills/bin/prayog check write-prd {id}` and end the run (§ End of run).

### Fold — the owner's answers into the promoted PRD

After readiness judged the promoted PRD handover yes (minor), fold into `docs/prd/{id}.md`, in place,
every answer of that judgement and every answer the owner gave or changed in the decision packet and its
review (each answered option's edit): the prose, a decision each (`source_stage: readiness` or `owner`,
`q`), the manifest fields they change, the knock-on edits listed (`knock_on`). An answer with no such
decision is refused (`answer-unfolded`, `owner-unfolded`, `review-unfolded`). Ids are never renumbered. Then the manifest `handoff`
is **`outcome: folded`** with the forge baton (§ Forge baton). A fold after a major judgement is refused
(`fold-after-major`). Validate and end the run as § Promote 6.

### Return — after a major judgement of the promoted PRD

When readiness judged the promoted PRD major (outcome `findings`: handover no, or an answer that changes
the scope, the budget, the shape or a kill assumption), the PRD goes back as candidate 1:

1. Move `docs/prd/{id}.md` to `docs/prd/{id}/1.md`, replacing the earlier candidate 1: `candidate: 1` in
   frontmatter and manifest, `promote: null`, `returned` one more than before (1 on the first return), and
   `handoff` `{stage: write-prd, outcome: pass}`. Keep every id and decision. The live PRD no longer exists
   (`returned-live-left`).
2. Revise it as § Revise 2–5, folding the judgement's answers and findings.
3. The earlier pass's candidate 2, evaluation and readiness papers stay in the tree until the signing pull
   request drops them (`drop-at: prd`); they count for nothing in this pass — candidate 2 and the
   evaluation are written again, carrying candidate 1's `returned` (`superseded-candidate`,
   `superseded-evaluation`).
4. Validate and end the run as § Promote 6.

### Read scope

Read only: the outline and the brief (`prayog-skills/references/sources.md` § The
brief), live `docs/prd/*.md`, this initiative's
own candidates and readiness papers, and `.prayog/service-catalog*.yaml`.
Another initiative's candidate may be read only to name a conflict in
`non-goals`. Never other initiatives' outlines or readiness papers,
chat and agent transcripts, or the skills repo's `tests/`
(`borrowed-answer`). Run the validators; do not read their source to learn
a format — the shapes are in [references/prd-schema.md](references/prd-schema.md). Declare
every file read in the manifest `read` list.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Inputs

| Input (contract `steps.write-prd.consumes`) | Mandatory | Read from |
|---|---|---|
| `outline` (`docs/outline/{id}.md`): the draft's source | no | this lane's branch |
| the candidates, the readiness report, the evaluation and its `promote_decision` (promote); the live PRD, the report and the decision packet (fold); `docs/readiness/{id}/questions.md` with every `blocks: true` row answered | context | this lane's branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

## Outputs

- **prd-candidate** → `docs/prd/{id}/1.md` (draft, revise, return)
- **prd** → `docs/prd/{id}.md` (promote, fold)

Do **not** write `pr-body.md`. The GitHub PR description is
evidence-off-tree. `/open-pr` composes it from the live PRD
(`body-from`).

### Forge baton (fold)

Do not commit, push, or open a PR. The folded PRD's manifest `handoff` carries
the baton for `/open-pr` in `handoff.forge` — never in chat — every placeholder filled; the workflow pin
owns the action, draft and labels, so leave them out (`bad-forge`). The promoted PRD carries none:

```json
"handoff": {
  "stage": "write-prd", "outcome": "folded",
  "forge": {
    "title": "prd: <id>",
    "body-from": "docs/prd/<id>.md",
    "includable": ["docs/prd/<id>.md", "docs/readiness/<id>/report.md", "docs/readiness/<id>/questions.md"]
  }
}
```

`/commit-workspace` may stage **only** `includable`. Harness, pin,
submodule, and `AGENTS.md` stay unstaged. If `pr-body.md` is already in
the tree, do not add it; the prd gate's pull request drops the candidates, the outline and the readiness folder
(`drop-at: prd`).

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
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind, as triage recorded it (`workflow.yaml` `kinds`). Never `feature`. |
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

1. Draft, revise and return write `docs/prd/{id}/1.md` only; promote and fold write
   `docs/prd/{id}.md`. Never write candidate 2, the spec or tests. Do not write the live path until the
   PM's `promote_decision` names the candidate.
2. After answers the default is **revise**; never open another candidate to store answers.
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
   `summary-too-long`, `promote-unasked`, `promote-mismatch`, `fold-after-major`, `owner-unfolded`,
   `answer-unfolded`, `review-unfolded`,
   `returned-live-left`, `kill-drift`, `bad-refines`, `bad-raised-by`,
   `unasked-owner-decision`, `bad-stamp-lane`, `bad-handoff`,
   `borrowed-answer`, `missing-budget`, `repos-in-pm-lane`, `missing-guardrail`, `problem-lost`,
   `missing-objective`, `objective-outside-scope`, `objective-changed`,
   `undecided-state`, `undecided-stage`, `outline-assumption-lost`,
   `missing-scope`, `scope-lost`, `scope-grew`, `in-scope-only`,
   `undecided-scope`,
   `cites-superseded-prd` (a WARN is resolved in `non-goals`).
5. Refuse `wrong-kind`, `outline-not-ready`, `unanswered-blocking-question`,
   `promote-unasked`, `outline-content-lost`.
6. Decision sources name the stage and the question title in prose, and the
   manifest carries the `q`: never a bare `Q{n}` alone — the readiness log
   drops at the prd gate.
7. Mint ids per the schema; never renumber after promote.
8. Do not score candidates or recommend another round (`/run-readiness`).
9. Labels: `kind/*`, `attr/*`, `hold` — none for a gate: its decider
   approves the pull request.
10. On fold: emit `handoff.forge`
    with `title`, `body-from`, and `includable`; on promote, none. Do not write `pr-body.md`.
    Do not open the PR. Do not `git add` outside `includable`.
11. Same skill for a person and an agent.

## How to run

**Person or agent.** Open this `SKILL.md` and the schema. Pick the mode from
§ Sequence and follow its steps. Do not fill `answer` for the PM. End every
run as `prayog-skills/references/next-step.md` § End defines.

## This pin

This skill owns the PRD job.
