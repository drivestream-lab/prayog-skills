---
name: map-impact
description: >-
  Decide which of a programme's repos a signed PRD changes, and why, from the
  code itself: every programme repo is in, maybe or out; in and maybe cite the
  line that links it to the change, out records what was searched, maybes
  become questions. Writes docs/impact/{id}.md in the meta repo. One skill for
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

## Inputs

| Upstream (contract `steps.map-impact.consumes`) | Mandatory | Read from |
|---|---|---|
| the PRD (`docs/prd/{id}.md`) | yes — without it there is nothing to trace | the meta repo's integration branch |
| the programme's repos (`.prayog/programme.json`) and the service catalog (`.prayog/service-catalog-*.yaml`) | context | the meta repo |
| the code of every service repo | yes — one code-access source at least | see § Code access |

Record each upstream in `sources` and anything not as it should be in
`callouts` (`prayog-skills/references/sources.md`). A PRD not yet signed, or
one that changed after you read it, is a callout, not a stop.

## Code access (check first)

Use, in this order, what the session has:

1. the programme's **code-graph tool** (callers, subscribers, importers);
2. the **workspace**: the repos cloned beside the meta repo (`../<repo>`);
3. **GitHub code search** (`gh search code --owner <org> …`): text only.

With none of them, **stop**: "Code access is not available: clone the
programme's repos beside the meta repo or enable the programme's code-graph
tool." With some repos unreadable, go on: mark those rows `access:
catalog-only` and call each one out.

Never cite harness files (`.cursor/`, `.claude/`, `.agents/`, `.harness/`,
`prayog-skills/`, …; contract `code_access.exclude`): they mention every
requirement and prove nothing.

## Sequence

1. **Read** `prayog-skills/references/question-message.md` — every question this run asks
   follows it.
2. **What changes.** From the PRD's requirements and contracts, list the
   changed elements: operations, messages and topics, stored shapes, shared
   types, settings.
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
   - **maybe** — a link the code cannot settle (it subscribes to every item
     event; does it need to handle the new one?): cite it and ask (kind
     `impact`, `prayog-skills/references/question-message.md`), one question
     per turn, recorded in `docs/impact/{id}-questions.md`.
   - **out** — nothing it owns is touched: record what you searched for. The
     check runs every search again and refuses an out it can contradict.
7. **Ask Q1 only** (`question-message.md` § Asking). In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{id} — {title} · round {r}, {i} of {k}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`).
8. **On each answer:** recap it in one sentence; pipe the question's body with a meta block (the answer,
   `raiser`, `blocks`, `round`; for the log's stamp on the first record, `actor`, `actor-type`, `model`) to
   `python3 prayog-skills/bin/prayog ask record docs/impact/{id}-questions.md` — it checks the body and runs
   `prayog lint questions` — and fix every finding; then ask the next question **with the full body again**,
   exactly like Q1 — body in your reply, **End your turn**. Q2 and every later question carry the same
   full body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
   If the person pauses, record each open question with `prayog ask record docs/impact/{id}-questions.md --open` (empty `answer`)
   and stop; the next run asks them in chat, one per turn, and its answer fills the open question in place.
9. **Write** `docs/impact/{id}.md` to `references/impact-schema.md`, then run
   `prayog check map-impact {id}` (the id may be left out). Fix what it reports;
   never argue with it.

## Outcome

| Facts | `handoff.outcome` |
|---|---|
| a maybe's question is unanswered | `needs-input` |
| otherwise | `pass` |

The output is `references/impact-schema.md`. End with one line saying what
this run produced, then what `prayog check map-impact` printed, verbatim
(`prayog-skills/references/next-step.md` § End).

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
| access | a `catalog-only` row that is out, or not called out |

## Stamp

Write these fields in the frontmatter of both files. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | map-impact |
| skill-version | 3.0.0-rc.9.1 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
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
