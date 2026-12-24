---
name: write-solution
description: >-
  Say how a signed PRD's contracts span the impacted repos: for each contract
  the PRD defines (by its CTR id), the interface it changes, provider and
  consumers, version, compatibility and rollout; the order across repos; and
  the decisions behind them, each with its options. Writes candidate 1 at
  docs/solution/{id}/1.md in the solution-design repo and revises it; promotes
  the candidate the owner chose to docs/solution/{id}.md, folds the owner's
  answers into it, or returns it as candidate 1 after a major judgement. One
  skill for a person and an agent.
disable-model-invocation: true
---

# Write solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn the PRD's contracts into **one cross-repo design**: which interface each
CTR changes, between which repos, at what version, how compatibly, how it rolls
out, and in what order. Stay at the level of repos and contracts — no tables,
classes or payload fields (they belong in the contracts and the repos' specs).

This skill writes candidate 1 (`docs/solution/{id}/1.md`) and the promoted
solution (`docs/solution/{id}.md`); candidate 2 is `/write-solution-red`'s and
is never touched here. Answers fold into candidate 1; never open another
candidate to hold them. A candidate is **self-contained**: never cite the other
one; copy the text.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.write-solution.consumes`) | Mandatory | Read from |
|---|---|---|
| `prd` (`docs/prd/{id}.md`): its requirements and its `## contracts` rows | yes | the meta repo's integration branch |
| `impact` (`docs/impact/{id}.md`): the in repos and answered maybes | yes | this lane's branch |
| the candidates, the evaluation (`docs/solution/{id}/evaluation.md`) and its `promote_decision` | promote | this lane's branch |
| the decision packet (`docs/solution/{id}-decisions.md`), once the owner resolved it: fold each changed answer (`prayog-skills/references/decision-packet.md` § The author) | fold | this lane's branch |
| the service catalog (`providesApis`, `consumesApis`) | context | the meta repo |
| the code of the impacted repos, where a decision rests on it | context | `prayog-skills/references/code-access.md` |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

Declare every file read in `read` (`prayog-skills/references/code-access.md` §
Read scope; `borrowed-answer`).

## Sequence

Pick the mode, then follow its steps in order. The mode is the workflow stage this run is at (contract
`steps.write-solution.stages`: `candidate-1` drafts or revises, `promote`, `fold`), or the return after a major
judgement of the promoted solution (§ Return).

### Draft — candidate 1

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **Adopt the PRD's contracts.** Each CTR row in the PRD becomes one contract
   here, with the **same id** — the id is the trace from what the PRD meant to
   what the repos build. A contract the design needs that the PRD does not name
   (a shared type, a library change) is a question to the PRD (kind `scope`):
   record it with `q` until the PRD carries it. Never mint a CTR here.
3. **Name the interface.** For each contract, the `api` it changes is the
   provider's `providesApis` name in the catalog (a new interface starts at
   version 1; `unknown-api`); consumers are the impacted repos that use it. The
   version line belongs to the interface: take the next version after the
   latest of that `api` another item holds (the other solutions that still
   stand in `docs/solution/`, and the contracts merged on the provider's
   integration branch; `stale-version`). Another standing solution naming the
   same `api` version is a conflict (`contract-conflict`): take the next
   version, or raise it as a question.
4. **Compatible by default.** Prefer an **extension**: add optional fields,
   operations or messages; never remove or tighten what a consumer relies on.
   Anything else is a **new version** and `breaking` — say why it cannot be an
   extension, in a decision. A breaking change is a one-way door: its owner
   decides it (kind `breaking-change`, `ask: always`), and the contract names
   the question (`asked.breaking-change`).
5. **Rollout per contract.** How the change reaches its consumers and users,
   in the team's own words: what consumers build against before it is live,
   what is switched on when and for whom, and which side goes first (a reader
   that must accept before a writer sends). The rollout is its owner's
   decision (kind `rollout`, `ask: always`): recommend one, ask, and name the
   question (`asked.rollout`; `unasked-owner-decision`).
6. **Decisions.** For each choice the inputs do not settle (event or call, one
   contract or two, where identity comes from), write a decision: the question,
   its drivers (the requirements and facts that matter), two or more options
   with pros and cons, the choice and its consequences. A choice you cannot
   make from the inputs is a question (kind `solution-design`,
   `prayog-skills/references/question-message.md`), asked in the Ask step and recorded in
   `docs/solution/{id}-questions.md`.
7. **Order.** Every impacted repo once, in the order that keeps every consumer
   working: what builds on another repo's code comes after it, and whoever
   must accept a change comes before whoever starts sending it. Say what can
   start at once, against the signed contract.
8. **Environment and spikes.** What no repo owns yet (a queue, a secret), and
   anything to learn first, each spike with its kill criterion.
9. **Ask** (`prayog-skills/references/question-message.md` § Asking, § Targets): one question per turn, Q1 first.
10. **On each answer**, record it: pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/solution/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding.
   If the person pauses, record each open question with `prayog ask record docs/solution/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
11. **Write** `docs/solution/{id}/1.md` to `references/solution-schema.md` (`candidate: 1`), with your
   best-effort `estimate` for the whole item as `prayog-skills/references/manifest-core.md` § Shared fields
   defines it (left out when you cannot size it), then run
   `prayog check write-solution {id}` (the id may be left out). Fix what it
   reports; never argue with it. The impact map is the superset both
   candidates share: every repo it has in is in candidate 1's order
   (`unordered-repo`).

### Revise — candidate 1, after its judge sends it back

Fold the judge's findings and every answered question that applies to candidate 1 (`applies-to`) into
`docs/solution/{id}/1.md`, in place: the prose and the manifest together, never the manifest alone. Name each
answer folded in `folded` (`Q<n>`), unless a contract or decision already names it (`q`, `asked`); an answer
left out is refused when the candidates are compared (`stale-candidate`). Validate as Draft 11.

### Promote — the candidate the owner chose

Nothing is asked here: the owner answered the promote question in the comparison (`promote_decision` in
`docs/solution/{id}/evaluation.md`).

1. **Read** the evaluation. Refuse `promote-unasked` when the evaluation of this pass records no
   `promote_decision`: the comparison and the owner's answer come first.
2. Copy candidate `promote_decision.chosen_n` to `docs/solution/{id}.md`, with every answered question that
   applies to it folded. Drop `candidate`; keep every id.
3. **Write the promote block** from the recorded decision, unchanged: `q`, `chosen_n` and `why` (the owner's
   words) from `promote_decision` (`promote-mismatch`). The promoted solution orders every impacted repo
   (`unordered-repo`): a candidate that touches fewer repos than the map is promoted with the map amended
   (an amendment of the map) before the gate.
4. Write the manifest `handoff` with **`outcome: promoted`** and no forge baton (`bad-forge`). The candidates
   and the evaluation stay (`drop-at: solution`).
5. **Validate** with `python3 prayog-skills/bin/prayog check write-solution {id}` and end the run.

### Fold — the owner's answers into the promoted solution

After the judge passed the promoted solution (minor), fold into `docs/solution/{id}.md`, in place, every
answer the owner gave or changed in the decision packet and its review (each answered option's edit), as
`prayog-skills/references/decision-packet.md` § The author defines: the prose and the manifest together, each
packet id in `folded` (`owner-unfolded`, `review-unfolded`). Then the manifest `handoff` is **`outcome:
folded`** with the forge baton (§ Forge baton). A fold after a major judgement is refused (`fold-after-major`).
Validate as Promote 5.

### Return — after a major judgement of the promoted solution

When the judge found the promoted solution wrong (stage `promoted`, outcome `findings`), it goes back as
candidate 1:

1. Move `docs/solution/{id}.md` to `docs/solution/{id}/1.md`, replacing the earlier candidate 1:
   `candidate: 1`, no `promote` or `review` block, `returned` one more than before (1 on the first return),
   and `handoff` `{stage: write-solution, outcome: pass}`. Keep every id. The promoted solution no longer
   exists (`returned-live-left`).
2. Revise it as § Revise, folding the judgement's findings.
3. The earlier pass's candidate 2 and evaluation stay in the tree until the gate's pull request drops them;
   they count for nothing in this pass — they are written again, carrying candidate 1's `returned`
   (`superseded-candidate`, `superseded-evaluation`).
4. Validate as Promote 5.



## Outcome

| Mode | Facts | `handoff.outcome` |
|---|---|---|
| draft, revise, return | a question is unanswered | `needs-input` |
| draft, revise, return | otherwise | `pass` |
| promote | the promoted solution is written | `promoted` |
| fold | the owner's answers are folded | `folded`, with the forge baton |

End the run as `prayog-skills/references/next-step.md` § End defines.

### Forge baton (fold)

Do not commit, push, or open a pull request. The folded solution's manifest `handoff` carries the baton in
`handoff.forge` — never in chat — every placeholder filled; the workflow pin owns the action, draft and labels,
so leave them out (`bad-forge`). The promoted solution carries none:

```json
"handoff": {
  "stage": "write-solution", "outcome": "folded",
  "forge": {"title": "solution: <id>", "body-from": "docs/solution/<id>.md",
            "comment-from": "docs/solution/<id>-review.md",
            "includable": ["docs/impact/", "docs/solution/"]}
}
```

Its branches are the contract's (`prayog check` prints them); the review is the pull request's first comment.

## Checks

| Check (`prayog lint solution`, `prayog check`) | Refuses |
|---|---|
| sources | a missing PRD or impact map; a status git does not show; a non-signed source with no callout |
| trace | a CTR the PRD does not define, with no question (`untraced-contract`) |
| contracts | a malformed envelope; no `api`; compatibility or rollout missing, or `breaking` disagreeing with compatibility |
| interface | an `api` the catalog does not list for its provider (`unknown-api`); a version that is not the next after the latest (`stale-version`) |
| owner decisions | a rollout, or a breaking change, without its owner's answered question (`unasked-owner-decision`) |
| decisions | a decision without drivers, two options, a chosen option or consequences |
| repos | a provider, consumer or data owner not in the impact; an impacted repo not in candidate 1's or the promoted solution's order (`unordered-repo`) |
| size | internal design in the solution (`oversized-solution`) |
| promote | a promote that is not the evaluation's `promote_decision` (`promote-mismatch`, `promote-unasked`) |
| fold | a changed owner's answer or an answered review entry not in `folded` (`owner-unfolded`, `review-unfolded`); a fold after a major judgement (`fold-after-major`) |
| return | a returned candidate 1 while the promoted solution still exists (`returned-live-left`) |
| sections | a schema section missing |

## Stamp

Write these fields in the frontmatter of every file this skill writes. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-solution |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of the solution-design repo |
| role | the lane's role from the contract (`lanes.solution.personas`) |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed) |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as; n/a for a person |

## NON-NEGOTIABLE

1. Write only candidate 1, the promoted solution and the question log in `docs/solution/`; never candidate 2
   or the evaluation.
2. Every contract traces to a PRD CTR, or carries the question that will make it one.
3. Every provider and consumer is in the impact map; every impacted repo is in the order.
4. A breaking change is a new version, with the decision that says why.
5. No internal design.
6. Promote only on the owner's recorded answer; fold only after a minor judgement.
