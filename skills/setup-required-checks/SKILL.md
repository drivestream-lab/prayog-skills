---
name: setup-required-checks
description: >-
  Enabler. Wire a repo's CI to the check names the programme's delivery file
  requires (repos.<repo>.required_checks per branch role): pick a tool per
  name for the repo's toolchain, write the workflow in the programme's repo,
  and prove the names match with prayog required-checks. Use when a repo is
  onboarded, when the delivery file adds a required check, or when a pull request
  waits on a check that never reports. Never changes rulesets or the delivery file
  and never bypasses a gate.
disable-model-invocation: true
---

# Setup required checks

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

An **enabler**: it helps a team do its own delivery; it is not on a delivery
lane and signs nothing. The programme's delivery file names the checks a repo
must pass (`repos.<repo>.required_checks`, `{branch-role: [check-name]}`),
and the setup writes them into the repo's rulesets next to the contract's own
`prayog` check. Until a workflow in the repo reports each name, every pull
request into that branch waits. This skill closes that gap: for each required
name it helps the team choose a tool for the repo's toolchain, writes one
workflow job that reports exactly that name, and proves the wiring with
`prayog required-checks`.

The workflow is the **programme's** file, written in the programme's repo on
its harness branch (`.github/` is a harness path). Nothing is written in the skills repo or the setup's.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

1. The repo name (without the owner) and its working tree.
2. The meta repo's delivery file (`.prayog/delivery-<org>.yaml`) and
   `.prayog/programme.json` (the repos and branch names). Read them from a
   clone, or as "a file on a branch" (`references/forge-reads.md`).
3. `recipes.yaml` beside this file: toolchain detection and tool options per
   purpose. It is a starting point; the team's choice wins.
4. The repo's existing `.github/workflows/`.

## Sequence

Follow these steps in order.

1. **Hold check.** If the item or task carries the contract's `hold` label,
   say it is held and end the run (a pause, not a stop: no stop comment).
2. **Read what is required.** From the meta repo's `.prayog/programme.json`,
   list the repo's `required_checks` per branch role — the set its ruleset
   requires (the delivery file's `repos.<repo>.required_checks`, else the CI
   checks the setup facts name). A check an app posts (`check_apps`) is wired
   in that app, not here. If nothing is left to wire, stop. Say which file and
   key you read. Never add, rename or remove a required check yourself: a
   change to the list is a delivery-file change the PM makes.
3. **Detect the toolchain.** Use the repo's harness profile
   (`.harness/profile.yaml`, `profile:`) and the manifest files in
   `recipes.yaml` `detect`; the manifest files win when they disagree. A
   repo with two toolchains gets a job per toolchain only where a check name
   needs it.
4. **Map each name to a purpose and a tool.** Use `recipes.yaml` `names` to
   guess the purpose (tests, lint, security-scan, …). Look first for what the
   repo already runs: an existing workflow job, a task runner target, a
   script in the manifest. Reuse it. When a name has no obvious purpose, or
   the purpose has more than one fitting tool and the repo shows no
   preference, ask the team: one question per name, options from
   `recipes.yaml` with a recommendation and why, asked as
   `prayog-skills/references/question-message.md` § Asking defines.
5. **Write the workflow.** One file, `.github/workflows/required-checks.yml`
   (or extend the repo's existing CI workflow when it has one). For every
   required name, one job whose `name:` is **exactly** the check name. Rules
   that keep the check honest (`prayog required-checks` refuses each one):
   - trigger on `pull_request` with a branches filter that covers every role
     the name is required on (integration, `feature/**`, release); never
     `pull_request_target`;
   - no job-level `if:`, no `continue-on-error`: a skipped or forgiven
     check counts as passed;
   - no matrix on the named job; if the team wants a matrix, name the matrix
     job differently and add the named job that `needs` it with
     `if: always()` and a first step that fails unless every needed job
     succeeded;
   - a job with `needs` always carries `if: always()` and that failing step;
   - never name a job after the check the contract owns (`prayog`): a job of
     that name posts a check run of that name, which the required check must
     never be confused with (`prayog required-checks` refuses `reserved-name`);
   - add `merge_group` to the triggers of integration checks so the merge
     queue can be turned on later.
   Put the stamp (below) as a comment block at the top of the file.
6. **Run the tools once locally** where the toolchain is available, so the
   first CI run is not the first run. Report what failed; do not change
   tests or code to make a new check pass — that is a task of its own.
7. **Validate.** Run
   `python3 prayog-skills/bin/prayog required-checks --meta <meta-repo> --repo <repo>`
   (the branch names come from `programme.json`) and fix every
   refusal. Warnings are reported to the team, not hidden.
8. **Hand off.** `.github/` is a harness path (`harness_paths`): only a
   harness pull request (`harness/{id}`, the harness gate) may change it, and
   the `prayog` check refuses any other pull request that touches it. Commit
   the workflow on the harness branch and open its pull request
   (`/commit-workspace`, `/open-pr`); the harness gate's decider team approves
   it. Say so, and end with the `next:` line `prayog required-checks` printed.

## NON-NEGOTIABLE

1. Never edit rulesets, branch protection, the delivery file, the generated
   `prayog` workflow (`.github/workflows/prayog.yml`) or `.github/prayog/`.
2. Never mark a check as passing without running it: no `if:` skips, no
   `continue-on-error`, no empty jobs, no jobs that exit 0 whatever the
   tool says.
3. Never request a bypass, admin merge or ruleset change to get the first
   pull request in. The first run is red until the code passes; that is the
   point.
4. Never write in the skills repo or the setup's.
5. Same skill for a person and an agent.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Stamp

Write these fields as a comment block at the top of the workflow file.
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | setup-required-checks |
| skill-version | 3.0.0-rc.9.2 |
| kind | the recorded kind (chore when there is no item) |
| repo | `owner/name` of this repo |
| role | platform-engineer |
| lane | none (enabler; not on a delivery lane) |
| act | configure |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## How to run

**Person.** `/setup-required-checks` in the repo's working tree.
**Agent.** Same; answers to step 4 questions come from the team.
