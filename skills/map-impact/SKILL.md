---
name: map-impact
description: >-
  Decide which of a programme's repos a signed PRD changes, and why, from the
  code itself: every programme repo is in, maybe or out; in and maybe cite the
  line that links it to the change, out records what was searched, maybes
  become questions. Writes docs/impact/{id}.md in the solution-design
  repo. One skill for
  a person and an agent.
disable-model-invocation: true
---

# Map impact

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Given a signed PRD and the programme's code, say **which repos change and why**,
with evidence anyone can re-read. A repo missed here is found mid-build; a repo
included for nothing does work for nothing. Do not design anything: name the
repos and the links that carry the change.

**Unknowns to knowns.** Every assumption the paper rests on is in its register, closed here or handed to a
named later lane, as `prayog-skills/references/assumptions.md` defines.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

| Upstream (contract `steps.map-impact.consumes`) | Mandatory | Read from |
|---|---|---|
| the PRD (`docs/prd/{id}.md`) | yes — without it there is nothing to trace | the meta repo's integration branch |
| the programme's repos (`.prayog/programme.json`) and the service catalog (`.prayog/service-catalog-*.yaml`) | context | the meta repo |
| the code of every service repo | yes — one code-access source at least | `prayog-skills/references/code-access.md` |

Record each upstream in `sources` and anything not as it should be in
`callouts` (`prayog-skills/references/sources.md`).
Declare every file read in `read` (`prayog-skills/references/code-access.md` §
Read scope; `borrowed-answer`). A PRD not yet signed, or
one that changed after you read it, is a callout, not a stop.

## Code access (check first)

Read the code as `prayog-skills/references/code-access.md` defines: its order,
its stop, what is never evidence, and the `code_access` record.

## Sequence

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **What changes.** From the PRD's requirements and contracts, list the
   changed elements: operations, messages and topics, stored shapes, shared
   types, settings. Close every assumption handed here (`status:
   carried`, `confirm_by.stage: impact`) in the map's register
   (`prayog-skills/references/assumptions.md`): check it against the code, or
   ask it (kind `assumption`) in the impact questions log; naming it is not
   closing it (`assumption-unclosed`).
3. **The graph first.** From the catalog (`providesApis`, `consumesApis`,
   `dependsOn`) and the code, draw the links from each changed element to the
   repos it reaches. Each link has a type (contract `code_access.link_types`):
   `call`, `event`, `data`, `library`, `pipeline` — each breaks its own way.
4. **Trace every type.** Search each repo for each link type, not only the
   obvious one:
   - calls: the routes and client calls of the changed operations;
   - events: the topic **and its wildcards** (a subscriber to `item.*`
     receives `item.retired`), and the handlers keyed by message type;
   - data: the tables, schemas and enums that carry the changed shape;
   - libraries: the imports of the changed types — **a new enum value reaches
     every importer**;
   - pipelines: the settings, flags and build steps that name the change.
5. **Evidence is a use site.** Cite the line that calls, subscribes, reads or
   imports — not a version pin, a lock file or a catalog entry: those say a
   dependency is declared, not that the changed element is used.
6. **Decide each repo.**
   - **in** — the code shows it must change: cite the use site and the link.
   - **maybe** — a link the code cannot settle (it subscribes to every
     event of a kind; does it need to handle the new one? — or text cannot
     follow it, `code-access.md` § What text cannot settle): cite it and ask (kind
     `impact`, `prayog-skills/references/question-message.md`), one question
     per turn, recorded in `docs/impact/{id}-questions.md`.
   - **out** — nothing it owns is touched: record what you searched for. The
     check runs every search again and refuses an out it can contradict.
7. **Fit the appetite.** The PM's budget is appetite — the PRD's
   `budget.waves` and `by` — never repos; this map is the first step that
   reads the code, so it names the waves the in and maybe repos need
   (`waves`). More than the appetite is the PM's call, never this lane's: ask
   it (kind `scope-change`; the PM answers in person and you bring the
   answer) with its cost in waves, and the options bring in, cut and later
   phase — recommend cut unless a requirement cannot be met without it.
   Record `over_appetite`. Bring in: call the overrun out (`callouts`, source
   `prd`, naming the appetite) so the solution gate's decider sees it. Cut
   or later changes the signed PRD's scope: stop with "PRD rejected:
   re-triage" (`prayog-skills/references/stop.md`) (`over-appetite`).
8. **Ask** (`prayog-skills/references/question-message.md` § Asking, § Targets): one question per turn, Q1 first.
9. **On each answer**, record it: pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/impact/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding.
   If the person pauses, record each open question with `prayog ask record docs/impact/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
10. **Write** `docs/impact/{id}.md` to `references/impact-schema.md`, then run
   `prayog check map-impact {id}` (the id may be left out). Fix what it reports;
   never argue with it.

## Amend (after the solution gate)

A signed map changes only by an amendment: a repo found later, or a catalogue
entry that changed since the map recorded it (`catalog-drift`, which the
solution, contract and plan gates refuse). In a new meta pull request on the
solution lane's branch, fix the rows (with their evidence or searches),
record the catalogue again (`catalog`), and add `amendments: [{n, repos,
why}]` — what changed and why it was missed. A change that no longer fits
the appetite is still the PM's (step 7). The amended map is the solution gate's paper again:
it is re-signed. What it re-opens follows from the papers: a contract the
solution does not cover yet (solution), a consumer whose contract changes
(contract), and a repo the plan neither covers nor waits for (plan).

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a maybe's or an over-appetite question is unanswered | `needs-input` |
| the PM chose cut or later for a change over the appetite: "PRD rejected: re-triage" | `failed` |
| otherwise | `pass` |

The output is `references/impact-schema.md`. End the run as `prayog-skills/references/next-step.md` § End defines.

## Checks

| Check (`prayog lint impact`, `prayog check`) | Refuses |
|---|---|
| sources | a missing PRD; a source status git does not show; a non-signed source with no callout |
| code access | no code-access source (`no-code-access`) |
| coverage | a programme service repo with no row (`unmapped-repo`) |
| target | an in or maybe row naming an archived repo (`archived-repo`) or an external one, a reference only (`external-repo`) |
| evidence | an in or maybe row with no use site, one that does not read back, or one in harness files |
| links | an in or maybe row with no link type (`missing-link`) |
| outs | an out with no searches, or one a search contradicts |
| maybes | a maybe with no question in the log |
| appetite | no `waves` named against the PRD's appetite; more waves than the appetite without the PM's answered choice and its cost; a bring-in not called out; a cut or later that does not stop (`over-appetite`) |
| carried | an assumption handed to impact that the map's register does not close (`assumption-unclosed`) |
| access | a `catalog-only` row that is out, or not called out |
| catalogue | no `catalog` record, or a repo's catalogue entry changed since the map recorded it (`catalog-drift`) |
| amendments | an amendment without `n`, `repos` or `why`, or naming a repo with no row (`bad-amendment`) |

## Stamp

Write these fields in the frontmatter of both files. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | map-impact |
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

1. Write only `docs/impact/`. Name repos and links; design nothing.
2. Every service repo of the programme (`.prayog/programme.json`) has a row.
3. In and maybe cite a use site that reads back; out records its searches.
4. A maybe is asked, never settled here.
5. What was not as it should be is said in `callouts`, never left out.
