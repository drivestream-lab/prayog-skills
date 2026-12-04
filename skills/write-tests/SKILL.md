---
name: write-tests
description: >-
  Write this initiative's acceptance tests from the spec and work-manifest,
  owned outside the coder: one or more tests per acceptance item and task
  proof, run red before any build, coverage declared. Writes
  tests/acceptance/{id}/. Use after write-spec, before review-spec. One
  skill for a person and an agent.
disable-model-invocation: true
---

# Write tests

## Job

The quality engineer writes the acceptance tests **before** anything is
built, from the spec and the work-manifest, so the builder cannot grade its
own work. Every acceptance item (`AT-nn`) and every task proof is covered by
a test or declared not covered with why. The tests are **run now** and must
fail for the behaviour that does not exist yet — a test that passes before
the build proves nothing new (the red run).

Outputs (contract paths, walk-time):

- **tests** → `tests/acceptance/{id}/` (folded into
  `tests/acceptance/{area}/` at the last sign on this service)
- **test-coverage** → `tests/acceptance/{id}/coverage.md` (dropped at the
  fold, never folded)

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Gate.** `docs/spec/{id}/spec.md` must pass `spec_lint.py`; otherwise
   stop (`unspecified`).
2. **List what must be proved:** every `AT-nn` in the spec manifest and every
   task in the work-manifest (its exit criteria and proof).
3. **Write tests** under `tests/acceptance/{id}/`, in the repo's test
   framework (from its build manifest and `tests/`), each asserting the
   behaviour — outcomes, refusals, the negative paths the spec names — not
   that code exists. Name each test so its covered ids are evident.
4. **Run them** with the repo's test command. Record the command and the
   result. Every test either fails now, or is declared
   `passes_already` with why (it covers behaviour the grounding showed is
   already built).
5. **Write** `coverage.md` with its `## manifest` (§ Manifest).
6. **Validate.** Run `python3 prayog-skills/scripts/tests_lint.py
   tests/acceptance/{id}/coverage.md` and fix every finding. Then stop.
   Next: `/review-spec`, **in a fresh chat**.

Do not write production code, and do not edit the spec, the work-manifest
or source files (`implement-production-code`). A gap in the spec is a
finding for `/review-spec`, not a reason to change it here.

### Read scope

Read only: `docs/spec/{id}/` (spec, work-manifest), `docs/grounding/{id}/`,
the live PRD on the meta clone, this repo's `source_roots` and `tests/`
(to find seams and the test framework), its build manifest and
`.harness/profile.yaml`. Never other initiatives' tests or specs,
`_compare/`, chat or agent transcripts, or the skills repo's `tests/`
(`borrowed-answer`). Declare every file read in the manifest `read` list.

## Manifest

`coverage.md` has the sections `coverage`, `red-run` and `manifest`; the
manifest is one fenced `json` block:

```json
{
  "spec": "docs/spec/INIT-XXX-001/spec.md",
  "read": ["docs/spec/INIT-XXX-001/spec.md", "docs/spec/INIT-XXX-001/manifest.yaml"],
  "tests": [
    {"id": "T-01", "file": "tests/acceptance/INIT-XXX-001/<file>", "name": "<test name in that file>",
     "covers": ["AT-01", "TASK-W1-01"]}
  ],
  "not_covered": [{"id": "<AT or TASK id>", "why": "<why no test can prove it here>"}],
  "red_run": {"command": "<the repo's test command>", "result": "failed",
              "failing": ["T-01"], "passes_already": [{"id": "<T id>", "why": "<built before>"}]},
  "handoff": {"stage": "write-tests", "outcome": "pass", "next": "review-spec"}
}
```

| Key | Rule |
|---|---|
| `tests[]` | `file` under `tests/acceptance/{id}/` and present (`outside-dir`); `name` occurs in that file (`phantom-test`); `covers` names spec `AT-nn` and work-manifest task ids that exist (`bad-cover`) |
| coverage | every `AT-nn` and every task id is covered by a test or listed in `not_covered` with why (`uncovered`) |
| `red_run` | `command`; `result` is a contract `red_result` and must be `failed`; every test is in `failing` or in `passes_already` with why (`no-red-run`) |
| `handoff` | `pass` → `review-spec` |

## Stamp

Write these fields on `coverage.md`. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-tests |
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | `owner/name` of this service repo |
| role | quality-engineer |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Write only under `tests/acceptance/{id}/`.
2. **Refuses implement-production-code**: no production code, no edits to
   `src/`, the spec or the work-manifest.
3. Every acceptance item and task proof covered or declared (`uncovered`).
4. The red run is recorded and failing (`no-red-run`).
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md` in the service repo. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.

## Enforcement profiles

Works in both `mandate` and `github`. Tests are repo files.
