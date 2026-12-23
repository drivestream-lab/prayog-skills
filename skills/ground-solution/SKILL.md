---
name: ground-solution
description: >-
  Ground this repo's share of the signed solution and impact map, and every
  contract it provides or consumes, against the repo's code as it is today:
  confirm the code is as the solution assumed, every CAP, REQ and contract in
  or out with evidence, every open item routed, what the code leaves unsettled
  in the assumptions register. Writes docs/grounding/{id}/. Use in each
  impacted repo once its contracts are signed, before write-spec. One skill
  for a person and an agent.
disable-model-invocation: true
---

# Ground solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

The solution was designed against what its authors believed this repo does. Check it against **this repo as
it is today**, so the spec is written against facts, not guesses. This repo is in because the signed impact map
says so: do not re-decide that from scratch. For its share of the signed solution — the PRD ids it serves, the
contracts it provides or consumes at their signed versions — the repo is either **in** (it builds or changes
something, with the code that exists now as evidence) or **out** (with why). Where the code is not as the
solution assumed, say so. Every open item found on the way is **routed**: product and domain items go to the PM
as questions; engineering items stay in the lane for `/write-spec`; mechanical fixes are noted. Engineering
decisions are never put to the PM (`misrouted`, see `prayog-skills/references/manifest-core.md`).

This is not a design review: do not redesign the solution, redraft a contract or write the spec. A repo that
cannot do its part as the solution says raises it to the solution's owner (`/correct-course`).

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or left open for
the spec lane to close, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Input (contract `steps.ground-solution.consumes`) | Mandatory | Read from |
|---|---|---|
| `solution` (`docs/solution/{id}.md`) | yes | the solution-design repo's integration branch |
| `impact` (`docs/impact/{id}.md`) | yes | the solution-design repo's integration branch |
| `contract` (`contracts/{id}-{contract}/v{version}/contract.md`): each one this repo provides or consumes in the signed solution | no | its provider's integration branch |

Upstream inputs are read from their repo's integration branch, the lane's own from the lane's branch —
`prayog-skills/references/sources.md` § Upstream; `prayog upstream` refuses to start without them. Record each
in the manifest's `sources` at the commit read, and what was not as it should be in `callouts`.

Every contract this repo provides or consumes in the signed solution is required (`ungrounded-contract`); a
solution that gives the repo none has no contract to read. 

Outputs (contract paths, walk-time, dropped at the spec gate):

- **grounding-solution** → `docs/grounding/{id}/solution.md` — a read-only snapshot of the signed solution;
  every later spec-lane step grounds on this version
- **grounding-report** → `docs/grounding/{id}/report.md`
- **grounding-questions** → `docs/grounding/{id}/questions.md` (only when there are product or domain items)

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only § Read scope, plus `prayog-skills/references/question-message.md` — every question in this
   run uses it.
2. **Resolve the signed solution** — the facts decide, in this order; do not ask when they settle it:
   - the person named the merged solution pull request → read `docs/solution/{id}.md` at its merge commit
     through the forge (`prayog-skills/references/forge-reads.md`) — no clone needed (`via: pr`);
   - otherwise a **solution-design clone** beside this repo has it on its integration branch → use that
     (`via: clone`). Record the commit **on the solution-design remote** that last changed it
     (`forge-reads.md`), never the clone's local HEAD, so another team can resolve it;
   - neither → **ask** (`question-message.md` § Asking, § Targets): options built from what you found (the solution-design
     repo programme.json names, the merged pull requests that touch `docs/solution/{id}.md`), each with pros and
     cons, your recommendation and why.
   Write it unchanged to `docs/grounding/{id}/solution.md` and record `solution_source {repo, via, sha, pr}` in
   the manifest. No snapshot or no source is `ungrounded-solution`; a snapshot that differs from the solution
   on the integration branch is `stale-solution`. Stop on either.
3. **Read the repo's share.** From the signed impact map, why this repo is in; from the solution, each contract
   it provides or consumes and its signed version, read in the provider repo
   (`contracts/{id}-{contract}/v{version}/contract.md`, its spec beside it); from the PRD on meta
   (`docs/prd/{id}.md`, never one inside this repo: `prd-not-from-meta`), the CAPs and REQs the solution serves.
   Read the repo's layout from `.harness/profile.yaml` (the tests directories, `adr_dir`, the as-built file if
   it names one) and the **programme's repos** from meta's `.prayog/programme.json` into `programme_repos`, this
   repo included; outside systems a contract names are never repos (`bad-programme`).
4. **Map, id by id.** For every CAP and REQ of the PRD and every contract of the solution, run G1–G4 in
   [references/grounding.md](references/grounding.md): in or out; for in, the **evidence** (path and symbol
   that exist now) or, when nothing exists yet, the paths you **searched**. A contract's role is the one the
   solution gives this repo, with the version it signed and the sha256 of the contract file you read
   (`ungrounded-contract`; one changed since is `stale-contract`). Never cite a path or symbol you did not open.
5. **Assess the repo:** G5 (gaps, impact, harness, risks) against what the in ids need. For the harness, find
   the repo's test command and say whether it can run the item's acceptance tests
   where the team keeps its tests; if not, raise an engineering item.
6. **Register what the code leaves unsettled** (G4). Each thing the solution or a contract assumed about this
   repo is confirmed by the code you read (`confirmed`, `observed`, with the path), refuted (a solution finding,
   routed like any open item), or, when only a decision or a spike in the spec lane can settle it, an `open`
   entry of the report's `assumptions` register. Every entry handed to the spec lane (`status: carried`, `confirm_by.stage: spec`) is
   checked the same way. The spec lane enters each open one in its work-manifest register and closes it before
   the spec gate.
7. **Route every open item** with G6: `product`, `domain`, `engineering` or `auto-fix`. Only `product` and
   `domain` become questions; the list's length is `{total}` in `Q{n} of {total}`. The signed papers have no
   open product question (their gates refuse one), so grounding asks only what it finds in this repo.
8. **Ask** the product and domain questions (`prayog-skills/references/question-message.md` § Asking, § Targets), one per
   turn, Q1 first. `blocks: true` only when `/write-spec` would otherwise guess what a user sees, is refused, or
   keeps after a failure.
9. **On each answer**, record it: pipe the question's body with a meta block (the answer, `raiser`, `blocks`,
   `round`; `applies-to: 1`, the default: one document; and, for the log's stamp on the first record, `actor`,
   `actor-type`, `model`) to `python3 prayog-skills/bin/prayog ask record docs/grounding/{id}/questions.md` — it
   checks the body and runs `prayog lint questions` — and fix every finding.
   If the PM pauses, record each open question with `prayog ask record docs/grounding/{id}/questions.md --open`
   (empty `answer`) and stop (`needs-input`); the next run asks them in chat, one per turn, and its answer fills
   the open question in place.
   Mark the item `changes_solution: true` when the answer changes what the signed solution says.
10. **Write** the report and its `## manifest` (§ Manifest); set the verdict from the facts (G7).
11. **Validate.** Run `python3 prayog-skills/bin/prayog check ground-solution {id}` (it runs this step's
    validator from the workflow) and fix every finding. Then stop and end the run (§ End of run).

### Read scope

Read: the signed solution and impact map (solution-design clone or the merged pull request), the contracts this
repo provides or consumes (provider clone or forge), the PRD on meta, the programme's service catalog, and
**anything in this repo** — its code at any depth, tests, `docs/specification/` (as-built, ADRs), configs and
build manifest — with this initiative's own `docs/grounding/{id}/`. Never another item's papers (their
grounding, specs, …), `prayog-skills/` beyond this skill's package and the shared references, or chat and agent
transcripts (`.claude/`, `.cursor/`) (`borrowed-answer`). Run the validator; do not read its source to learn a
format. Declare every file read in the manifest `read` list.

### Question message

Every question is asked as `prayog-skills/references/question-message.md` § Asking and § Targets define — read it before
Q1. Its scenario and example are built from **this** item's papers and this repo. `raiser` is this lane's role
(contract `lanes.spec.personas`).

## Verdict and outcome

`prayog lint ground` derives the verdict and outcome from the facts; declare the same ones.

| Facts (in this order) | `verdict` | Outcome |
|---|---|---|
| no PRD id or contract is in for this repo | `out` | `out` — this repo writes no spec; its spec lane closes, and closure skips it |
| a `blocks: true` question has an empty `answer` | `needs-input` | `needs-input` — the next run asks the open questions in chat, one per turn (step 9) |
| an answered item says `changes_solution: true`: the signed solution is wrong for this repo | `in` | `failed` (`solution-findings`) — stop and raise it to the solution's owner (`/correct-course`) with these answers |
| otherwise | `in` | `pass` |

When the verdict is `needs-input`, also post the unanswered blocking rows on the item ticket as one comment
(`body-from` this questions file; evidence off-tree).

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Manifest

The report ends with `## manifest`: one fenced `json` block. Fields, rules and an example are in
[references/grounding.md](references/grounding.md) § Manifest. Shared fields (`read`, `handoff`) follow
`prayog-skills/references/manifest-core.md`.

Required report sections: `in-or-out`, `as-built`, `gaps`, `impact`, `harness`, `risks`, `questions`,
`manifest`.

## Stamp

Write these fields on both files. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | ground-solution |
| skill-version | 3.0.0-rc.9.2 |
| kind | a contract kind (the triaged kind) |
| repo | `owner/name` of **this** service repo |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

0. **Nothing the code leaves unsettled is left out.** Every assumption of the solution, a contract or the PRD
   about this repo, and every entry handed to the spec lane, is closed here from the code with its source, or
   is an open entry of the report's `assumptions` register (`prayog-skills/references/assumptions.md`); the
   spec lane registers each open one in its work-manifest and closes it. A refuted one is a solution finding.
1. Write only `docs/grounding/{id}/`. Do not edit the solution, a contract or the PRD (the snapshot is a copy,
   never a draft), the spec, tests or production code.
2. Every PRD CAP and REQ, and every contract of the signed solution, appears in the manifest (`uncovered-id`).
3. Cite only paths and symbols that exist in this clone (`missing-path`, `phantom-symbol`); an in id with
   nothing built yet names the paths searched (`unsearched`).
4. Route every open item; engineering items never become PM questions, and product items are never decided
   here (`misrouted`, `unasked-product`).
5. Clerk every answer into `questions.md`; chat-only answers do not count.
6. Do not call `/write-spec` unless the outcome is `pass`.
7. Read the code as `prayog-skills/references/code-access.md` defines.
8. Same skill for a person and an agent.
9. The spec gate's pull request deletes `docs/grounding/{id}/` (`drop-at: spec`).

## How to run

**Person.** Open this `SKILL.md` in the **service** repo, with the solution-design, meta and provider clones
beside it, or the merged solution pull request's link. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.
