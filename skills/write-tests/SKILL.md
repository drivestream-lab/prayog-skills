---
name: write-tests
description: >-
  Write this initiative's acceptance test cases from the spec and
  work-manifest, owned outside the coder: given / when / then at the
  service's boundary for every acceptance item and task proof. Writes
  docs/spec/{id}/test-cases.md; /build-task turns each case into a test
  first. Use after write-spec, before review-spec. One skill for a person and
  an agent.
disable-model-invocation: true
---

# Write tests

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Decide **what is tested** before anything is built,
so the builder cannot grade its own work. The output is **test cases, not
test code**: each case states, at the service's **boundary**, what is given,
what happens, and what must be observed there — whatever kind of interface
the spec defines (a call and its result, a message, a scheduled run, a file),
and the state another caller can see. Cases never name
modules, classes or functions: that is the build's design, not the test's.
In the build lane `/build-task` turns each case into an executable test
**first**, then writes the code; `/review-change` checks every case has a test
that matches it.

Output (contract path, walk-time, dropped at the last wave):

- **test-cases** → `docs/spec/{id}/test-cases.md`

## Inputs

| Upstream (contract `steps.write-tests.consumes`) | Mandatory |
|---|---|
| `spec` (`docs/spec/{id}/spec.md`) | yes |

Record each upstream you read in the manifest's `sources`, pinned to the commit
you read it at, and whatever was not as it should be (not signed yet, changed
since, partly read) in `callouts` — `prayog-skills/references/sources.md`. Only
a missing mandatory upstream stops the run.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Gate.** `docs/spec/{id}/spec.md` must pass `prayog lint spec`; otherwise
   stop (`unspecified`).
2. **List what must be proved:** every `ACT-nn` in the spec manifest and every
   task in the work-manifest (its exit criteria and proof).
3. **Write cases** `TCS-nn`: for each, the **boundary** it is observed at (a
   contract the spec's interfaces section defines, or a behaviour `BEH-nn`
   whose effect is observable from outside), then **given / when / then** in
   the spec's terms — inputs, the action, the observable outcome, and the
   data. Cover the negative paths the spec names (`negative` cases).
   Never name a module, class, function or file of the work-manifest
   (`internal-detail`).
4. **Coverage.** Every `ACT-nn` and every task is covered by a case, or
   listed in `not_covered` with why (`uncovered`).
5. **Write** `docs/spec/{id}/test-cases.md` with its `## manifest`
   (§ Manifest).
6. **Validate.** Run `python3 prayog-skills/bin/prayog check write-tests {id}` and fix every finding. Then stop and end the
   run (§ End of run).

Do not write test code or production code, and do not edit the spec or the
work-manifest (`implement-production-code`). A gap in the spec is a finding
for `/review-spec`, not a reason to change it here.

### Read scope

Read only: `docs/spec/{id}/` (spec, work-manifest), `docs/grounding/{id}/`
(with the PRD snapshot), and this repo's `tests/` README to learn the
harness. Never other initiatives' papers, chat or agent
transcripts, or the skills repo's `tests/` (`borrowed-answer`). Declare every
file read in the manifest `read` list.

## End of run

Follow `prayog-skills/references/next-step.md`: **one line** (never a
paragraph) saying what this run produced, then the next steps `prayog check`
printed after `PASS` (the lines from `Next for …`), **verbatim**. Never
improvise the next step.

## Manifest

`test-cases.md` has the sections `cases`, `coverage` and `manifest`; the
manifest is one fenced `json` block:

```json
{
  "spec": "docs/spec/<id>/spec.md",
  "round": 1,
  "read": ["docs/spec/<id>/spec.md", "docs/spec/<id>/manifest.yaml"],
  "cases": [
    {"id": "TCS-01", "covers": ["ACT-01", "TSK-W1-01"], "boundary": "CTR-01", "path": "happy",
     "given": "<state before, in the spec's terms>", "when": "<the action at the boundary>",
     "then": "<what must be observed at the boundary>"}
  ],
  "not_covered": [{"id": "<AT or TASK id>", "why": "<why no case can prove it here>"}],
  "handoff": {"stage": "write-tests", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `cases[]` | `boundary` is a contract in the spec's interfaces or a spec behaviour `BEH-nn` (`bad-boundary`); `path` is a contract `case_path` (`happy`, `negative`); `given`, `when`, `then` are non-empty; no work-manifest file path or module name appears in them (`internal-detail`); each case id appears in the `cases` section |
| `covers` | spec `ACT-nn` and work-manifest task ids that exist (`bad-cover`) |
| coverage | every `ACT-nn` and task covered or in `not_covered` with why (`uncovered`) |
| `round` | the spec's `round`: revise the cases with the spec (`round-mismatch`) |
| `handoff` | `pass` → `review-spec` |

## Stamp

Write these fields on `test-cases.md`. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-tests |
| skill-version | 3.0.0-rc.9.1 |
| kind | initiative (or the recorded kind) |
| repo | `owner/name` of this service repo |
| role | quality-engineer |
| lane | spec (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/spec/{id}/test-cases.md`.
2. **Refuses implement-production-code**: no test code, no production code,
   no edits to `src/`, the spec or the work-manifest.
3. Cases at the boundary, never internal names (`internal-detail`).
4. Every acceptance item and task proof covered or declared (`uncovered`).
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md` in the service repo. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.
