---
name: ground-prd
description: >-
  Map the approved live PRD onto this service repo as it exists today:
  every CAP, REQ and contract in or out with evidence from the code, every
  open item routed, user-visible questions to the PM. For a kind with no prd
  gate on its path (bug, enhancement, …) it grounds on the triaged intake
  issue instead. Writes docs/grounding/{id}/. Use on each service after the
  prd gate (or after triage), before write-spec. One skill for a person and
  an agent.
disable-model-invocation: true
---

# Ground PRD

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Map the **approved live PRD** onto **this repo as it
is today**, so the spec is written against facts, not guesses. For every
PRD id the repo is either **in** (it must build or change something, with
the code that exists now as evidence) or **out** (with why). Every open item
found on the way is **routed**: product and domain items go to the PM as
questions; engineering items stay in the lane for `/write-spec`; mechanical
fixes are noted. Engineering decisions are never put to the PM
(`misrouted`, see `prayog-skills/references/manifest-core.md`).

This is not `/run-readiness` (PM quality on meta): do not score the PRD, do
not redraft it, do not write the spec.

## What it grounds on

**With a solution (rc.9, many repos).** When the item has a signed solution at
meta, this repo is in because the impact map says so: do not re-decide in or
out from scratch. Ground on the PRD **plus** the solution (the contracts this
repo provides or consumes) **plus** the signed contract versions it consumes —
in each provider repo beside this one,
`../<provider>/contracts/{id}-{contract}/v{version}/contract.md` (its stub beside
it), on the provider's integration branch.
If the repo cannot do its part as the solution says, raise it to the solution
owner (`/correct-course`). A repo the impact put in that turns out to have
nothing to do ends with outcome `out` (no change): its spec lane closes, and
closure skips it.


The item's kind path decides, never the kind's name: when the **prd gate**
is on the path (an initiative), ground on the approved PRD (§ Sequence as
written). When it is not (a bug, an enhancement, a data migration, …),
**ground the intake**: the triaged intake issue is the source — its body
with the board marker, and the triage stamp comment (contract
`gates.spec.upstream_else: intake`). In intake mode:

- step 2 reads the issue (`gh issue view {n} -R {owner/name} --json
  number,title,body,comments`) instead of a PRD, and writes the snapshot
  **grounding-intake** → `docs/grounding/{id}/intake.md` (§ Intake
  snapshot) instead of `prd.md`; the manifest records `intake_source {repo,
  issue}` instead of `prd_source`. On a local programme (no forge remote) the intake is the local intake
  file `docs/intake/{id}.md`: read it instead of the issue, and record `intake_source {local:
  docs/intake/{id}.md}` (the snapshot's `intake` the same);
- the snapshot mints the requirements: one `REQ-nn` per behaviour the issue
  states, each quoting the issue body it comes from (`unquoted-req`); a
  requirement the issue does not state is a question to its owner, never
  invented;
- step 4 maps those REQs (there are no CAPs, contracts or open PRD
  questions); product and domain questions go to the item's owner (the
  person who triaged it); `changes_prd` is not used;
- an untriaged issue (no triage stamp of this kind, or no board marker) is
  `untriaged-intake` / `unmarked-intake`: stop, `/triage-item {id}` first.

### Intake snapshot

```markdown
---
<the stamp of § Stamp>
---

# Intake — {id}: <the issue title>

## triage
<the triage stamp comment, verbatim>

## issue
<the issue body, verbatim, with its <!-- prayog-board: {id} --> marker>

## manifest
```

with a fenced `json` block: `{"intake": {"repo": "<owner/name>", "issue":
<n>}, "ids": {"reqs": [{"id": "REQ-01", "text": "<the requirement>",
"quote": "<the issue's words it comes from>"}]}}`.

Outputs (contract paths, walk-time, dropped at the spec gate):

- **grounding-prd** → `docs/grounding/{id}/prd.md` — a read-only snapshot of
  the approved PRD; every later spec-lane step reads the PRD from here (or,
  with no prd gate on the kind path, **grounding-intake** →
  `docs/grounding/{id}/intake.md`, the triaged intake issue; § What it
  grounds on)
- **grounding-report** → `docs/grounding/{id}/report.md`
- **grounding-questions** → `docs/grounding/{id}/questions.md` (only when
  there are product or domain items)

## Inputs

| Upstream (contract `steps.ground-prd.consumes`) | Mandatory |
|---|---|
| `prd` (`docs/prd/{id}.md`) | yes |
| `solution` (`docs/solution/{id}.md`) | no |
| `contract` (`contracts/{id}-{contract}/v{version}/contract.md`) | no |

Record each upstream you read in the manifest's `sources`, pinned to the commit
you read it at, and whatever was not as it should be (not signed yet, changed
since, partly read) in `callouts` — `prayog-skills/references/sources.md`. Only
a missing mandatory upstream stops the run.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only § Read scope, plus
   `prayog-skills/references/question-message.md` — every question in this
   run uses it.
2. **Resolve the approved PRD** — the facts decide, in this order; do not
   ask when they settle it:
   - the person named the merged PRD pull request → read `docs/prd/{id}.md`
     at its merge commit through the forge
     (`prayog-skills/references/forge-reads.md`) — no clone needed
     (`via: pr`);
   - otherwise a **meta clone** beside this repo has `docs/prd/{id}.md` on
     the integration branch → use it (`via: clone`). Record the commit **on the meta
     remote** that last changed the PRD (`forge-reads.md`), never the
     clone's local HEAD, so another team can resolve it;
   - neither → **ask** (`question-message.md` § Asking): options built from
     what you found (the meta repo the catalog or `AGENTS.md` names, the
     merged pull requests that touch `docs/prd/{id}.md`), each with pros and
     cons, your recommendation and why.
   Write it unchanged to `docs/grounding/{id}/prd.md` and record
   `prd_source {repo, via, sha, pr}` in the manifest. A PRD that is not
   merged on meta is `ungrounded-prd`; a `docs/prd/{id}.md` inside this
   service tree is `prd-not-from-meta`. Stop on either.
3. **Read the repo's layout** from `.harness/profile.yaml`: the tests
   directories, `adr_dir`, the as-built file if it names one; and
   the **programme's repos** from meta's `.prayog/programme.json` (on
   the clone, or through the forge on the integration branch) into `programme_repos`, this
   repo included — the run's ending sends the other ones to `/ground-prd`;
   outside systems a contract names are never repos (`bad-programme`). Read
   only what § Read scope allows.
4. **Map, id by id.** For every CAP, REQ and CTR in the PRD manifest, run
   G1–G4 in [references/grounding.md](references/grounding.md): in or out;
   for in, the **evidence** (path and symbol that exist now) or, when
   nothing exists yet, the paths you **searched**. Never cite a path or
   symbol you did not open.
5. **Assess the repo:** G5 (gaps, impact, harness, risks) against what the
   in ids need. For the harness, find the repo's test command and say whether
   it collects `tests/acceptance/`; if not, raise an engineering item.
6. **Route every open item** with G6: `product`, `domain`, `engineering` or
   `auto-fix`. Only `product` and `domain` become questions; the list's
   length is `{total}` in `Q{n} of {total}`. The signed PRD has no open
   product question (the prd gate refuses one), so grounding asks only what
   it finds in this repo.
7. **Ask Q1 only** (`question-message.md` § Asking) of the product and domain questions. In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{id} — {title} · round {r}, {i} of {k}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`). `blocks: true` only when `/write-spec` would
   otherwise guess what a user sees, is refused, or keeps after a failure.
8. **On each answer:** recap it in one sentence; pipe the question's body with a meta block (the answer, `raiser`,
   `blocks`, `round`; `applies-to: 1`, the default: one document; and, for
   the log's stamp on the first record, `actor`, `actor-type`, `model`) to `python3 prayog-skills/bin/prayog ask
   record docs/grounding/{id}/questions.md` — it checks the body and runs `prayog lint questions` — and fix
   every finding; then ask the next
   question **with the full body again**, exactly like Q1 — body in your
   reply, **End your turn**. Q2 and every later question carry the same full
   body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
   If the PM pauses, record each open question with `prayog ask record docs/grounding/{id}/questions.md --open` (empty `answer`) and stop (`needs-input`); the next run asks them in chat, one per turn, and its answer fills the open question in place.
   Mark the item `changes_prd: true` when the answer changes what the PRD
   says.
9. **Write** the report and its `## manifest` (§ Manifest); set the verdict
   from the facts (G7).
10. **Validate.** Run `python3 prayog-skills/bin/prayog check ground-prd {id}` (it runs this step's
   validator from the workflow) and fix every finding. Then stop and end
   the run (§ End of run).

### Read scope

Read: the approved PRD (meta clone or the merged pull request), the
programme's service catalog, and **anything in this repo** — its code at any
depth, tests, `docs/specification/` (as-built, ADRs), configs and build
manifest — with this initiative's own `docs/grounding/{id}/`. Never another
item's papers (their grounding, specs, …), `prayog-skills/` beyond this
skill's package and the shared references, or chat and agent transcripts
(`.claude/`, `.cursor/`) (`borrowed-answer`). Run the validator; do not read its source to learn a
format. Declare every file read in the manifest `read` list.

### Question message

Use `prayog-skills/references/question-message.md` for **every** question
— read it before Q1: full body in chat (question, scenario and example
built from **this** PRD and this repo, options with pros and cons,
recommendation and why), then end the
turn. Q2 and every later question
carry the same full body as Q1 (table with pros and cons, example,
recommendation and why); a shorter follow-up is a failed run
(`short-question`). **Never call a question tool** (no picker): the person replies in chat (`picker-call`). `raiser` is this lane's role (contract `lanes.spec.personas`). At most 10 questions.

## Verdict and next step

`prayog lint ground` derives the verdict and outcome from the facts; declare the
same ones.

| Facts (in this order) | `verdict` | Outcome → next |
|---|---|---|
| no PRD id is in for this repo | `out` | `out` → stop; this repo writes no spec |
| a `blocks: true` question has an empty `answer` | `needs-input` | `needs-input` → re-run this skill: it asks the open questions in chat, one per turn (step 8) |
| an answered item says `changes_prd: true`: the signed PRD is wrong, and this lane rejects it | `in` | `failed` (`prd-findings`) → stop with "PRD rejected: re-triage" (`prayog-skills/references/stop.md`); the PM re-triages the item as the next revision of its id and brings these answers to it |
| otherwise | `in` | `pass` |

When the verdict is `needs-input`, also post the unanswered blocking rows on
the meta PRD pull request as one comment (`body-from` this questions file;
evidence off-tree).

## End of run

Follow `prayog-skills/references/next-step.md`: **one line** (never a
paragraph) saying what this run produced, then the next steps `prayog check`
printed after `PASS` (the lines from `Next for …`), **verbatim**. Never
improvise the next step.

## Manifest

The report ends with `## manifest`: one fenced `json` block. Fields, rules
and an example are in [references/grounding.md](references/grounding.md)
§ Manifest. Shared fields (`read`, `handoff`) follow
`prayog-skills/references/manifest-core.md`.

Required report sections: `in-or-out`, `as-built`, `gaps`, `impact`,
`harness`, `risks`, `questions`, `manifest`.

## Stamp

Write these fields on both files. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | ground-prd |
| skill-version | 3.0.0-rc.9.2 |
| kind | a contract kind (the triaged kind; it decides PRD or intake grounding) |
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

0. **Settle every assumption the PRD carried to grounding** (`status: carried`, `confirm_by.stage:
   grounding`): check it against the code and record the close in the report with its ASM id, or ask it
   (`kind: assumption`) in `questions.md` (`carried-unsettled`). A refuted one is a product item for the PM.
1. Write only `docs/grounding/{id}/`. Do not edit the PRD (the snapshot
   is a copy, never a draft), the spec, tests or production code.
2. Every PRD CAP, REQ and CTR appears in the manifest (`uncovered-id`).
3. Cite only paths and symbols that exist in this clone (`missing-path`,
   `phantom-symbol`); an in id with nothing built yet names the paths
   searched (`unsearched`).
4. Route every open item; engineering items never become PM questions, and
   product items are never decided here (`misrouted`, `unasked-product`).
5. Clerk every answer into `questions.md`; chat-only answers do not count.
6. Do not call `/write-spec` unless the outcome is `pass`.
7. Do not require a code-graph tool; read the code.
8. Same skill for a person and an agent.
9. `sign-gate` at the spec gate deletes `docs/grounding/{id}/`
   (`drop-at: spec`).

## How to run

**Person.** Open this `SKILL.md` in the **service** repo, with the meta
clone beside it or the merged PRD pull request's link. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.
