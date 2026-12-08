---
name: ground-prd
description: >-
  Map the approved live PRD onto this service repo as it exists today:
  every CAP, REQ and contract in or out with evidence from the code, every
  open item routed, user-visible questions to the PM. Writes
  docs/grounding/{id}/. Use on each service after the prd gate, before
  write-spec. One skill for a person and an agent.
disable-model-invocation: true
---

# Ground PRD

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

The tech lead maps the **approved live PRD** onto **this repo as it
is today**, so the spec is written against facts, not guesses. For every
PRD id the repo is either **in** (it must build or change something, with
the code that exists now as evidence) or **out** (with why). Every open item
found on the way is **routed**: product and domain items go to the PM as
questions; engineering items stay in the lane for `/write-spec`; mechanical
fixes are noted. Engineering decisions are never put to the PM
(`misrouted`, see `prayog-skills/references/manifest-core.md`).

This is not `/run-readiness` (PM quality on meta): do not score the PRD, do
not redraft it, do not write the spec.

Outputs (contract paths, walk-time, dropped at the spec gate):

- **grounding-prd** → `docs/grounding/{id}/prd.md` — a read-only snapshot of
  the approved PRD; every later spec-lane step reads the PRD from here
- **grounding-report** → `docs/grounding/{id}/report.md`
- **grounding-questions** → `docs/grounding/{id}/questions.md` (only when
  there are product or domain items)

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
3. **Read the repo's layout** from `.harness/profile.yaml`: `source_roots`,
   the tests directories, `adr_dir`, the as-built file if it names one; and
   the **programme's repos** from meta's `config/service-catalog*.yaml` (on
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
   `auto-fix`. Only `product` and `domain` become questions. **Every open
   question still in the live PRD** (`ids.open_questions`) is confirmed with
   the PM, whatever its default: a `product` (or `domain`) item that names the
   `OPQ-*`, its question recommending the PRD's default with pros and cons,
   `blocks` as the open question says (`unconfirmed-open-question`). List
   these questions first; the list's length is `{total}` in `Q{n} of
   {total}`.
7. **Ask Q1 only** (`question-message.md` § Asking) of the product and domain questions. In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{n} of {total} — {title}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`). `blocks: true` only when `/write-spec` would
   otherwise guess what a user sees, is refused, or keeps after a failure.
8. **On each answer:** recap it in one sentence; pipe the question's body with a meta block (the answer, `raiser`,
   `blocks`, `round`; `applies-to: 1`, the default: one document; and, for
   the log's stamp on the first record, `actor`, `actor-type`, `model`) to `python3 prayog-skills/scripts/ask.py
   record docs/grounding/{id}/questions.md` — it checks the body and runs `questions_lint.py` — and fix
   every finding; then ask the next
   question **with the full body again**, exactly like Q1 — body in your
   reply, **End your turn**. Q2 and every later question carry the same full
   body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
   If the PM pauses, record each open question with `ask.py record docs/grounding/{id}/questions.md --open` (empty `answer`) and stop (`needs-input`); the next run asks them in chat, one per turn, and its answer fills the open question in place.
   Mark the item `changes_prd: true` when the answer changes what the PRD
   says.
9. **Write** the report and its `## manifest` (§ Manifest); set the verdict
   from the facts (G7).
10. **Validate.** Run `python3 prayog-skills/scripts/check.py ground-prd {id}` (it runs this step's
   validator from the workflow) and fix every finding. Then stop and end
   the run (§ End of run).

### Read scope

Read only: the approved PRD (meta clone or the merged pull request), this repo's `source_roots`, its
tests directories, its `docs/specification/` (as-built, ADRs), its
`.harness/profile.yaml`, `AGENTS.md`, `README.md` and its build manifest
(`pyproject.toml`, `package.json` or equivalent), and this initiative's own
`docs/grounding/{id}/`. Never other initiatives' grounding or specs,
chat or agent transcripts, or the skills repo's `tests/`
(`borrowed-answer`). Run the validator; do not read its source to learn a
format. Declare every file read in the manifest `read` list.

### Question message

Use `prayog-skills/references/question-message.md` for **every** question
— read it before Q1: full body in chat (question, scenario and example
built from **this** PRD and this repo, options with pros and cons,
recommendation and why), then end the
turn. Q2 and every later question
carry the same full body as Q1 (table with pros and cons, example,
recommendation and why); a shorter follow-up is a failed run
(`short-question`). **Never call a question tool** (no picker): the person replies in chat (`picker-call`). `raiser` is `tech-lead`. At most 10 questions.

## Verdict and next step

`ground_lint.py` derives the verdict and outcome from the facts; declare the
same ones.

| Facts (in this order) | `verdict` | Outcome → next |
|---|---|---|
| no PRD id is in for this repo | `out` | `out` → stop; this repo writes no spec |
| a `blocks: true` question has an empty `answer` | `needs-input` | `needs-input` → re-run this skill: it asks the open questions in chat, one per turn (step 8) |
| an answered item says `changes_prd: true` and the live PRD carries no `{source_stage: grounding, q, repo}` decision for it | `in` | `prd-findings` → the PM runs `/write-prd` revise-live on meta, then re-run this skill |
| otherwise | `in` | `pass` → `/write-spec` |

When the verdict is `needs-input`, also post the unanswered blocking rows on
the meta PRD pull request as one comment (`body-from` this questions file;
evidence off-tree).

## End of run

Follow `prayog-skills/references/next-step.md`: one line saying what this
run produced, then the `Next:` (and any `Also:` / `Notes:`) lines that
`check.py` printed after `PASS`, **verbatim**. Never improvise the next step.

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
| skill-version | 3.0.0-rc.8 |
| kind | a contract kind (`initiative` on this walk) |
| repo | `owner/name` of **this** service repo |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | the GitHub login that ran this skill |
| actor-type | human or agent (agent: an identity governance lists under `agents`) |
| model | recorded at run time for an agent; n/a for a person |

## NON-NEGOTIABLE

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
