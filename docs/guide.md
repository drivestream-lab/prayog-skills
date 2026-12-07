# Human guide — sdd-delivery/v3

Our names. Not BMAD-compliant. Artifacts answer the same questions (why,
capabilities, constraints, non-goals, success) under **our** headings.

Works with **Cursor**, **Claude Code**, PI, and OpenCode. After
`launchpad apply-harness --apply`:

| Runtime | Skills live at | Invoke |
|---|---|---|
| Cursor / PI / OpenCode | `.agents/skills/<name>/` | `/<name>` |
| Claude Code | `.claude/skills/<name>/` | `/<name>` |

Open the **repo root**. Clone + apply-harness is required; `.claude/skills/*`
is gitignored.

Gates are enforced by generated checks, not native approval counts: a task PR
merges at its repo's `task_gates` level (`policy-review`); a gate PR merges on
a decider-team approval or an attestation `autonomy` allows (`policy-gate`).
Enforcement profiles and `mandate/gate-decision` are gone. rc.8, in progress:
launchpad generates these checks.

## Lanes

Skills are grouped into lanes; each lane is run by its personas, and a
decision is made by the persona that owns it (`delivery-contract.yaml`
`lanes` and `decision_kinds`; every artifact stamps its `lane`).

| Lane | Personas | Skills | Judge |
|---|---|---|---|
| pm | product-manager | write-outline, write-prd, run-readiness | run-readiness |
| spec | tech-lead, quality-engineer | ground-prd, write-spec, write-tests, review-spec | review-spec |
| build | software-engineer, code-reviewer, quality-engineer, security-engineer, tech-lead | build-task, review-change | review-change |
| integrate | tech-lead, software-engineer, quality-engineer | close-wave | — |
| ops | any core role | triage-item, sign-gate, check-stale, eval-skill, review-learnings, commit-workspace, open-pr, sync-board | — |

Run each judge in a fresh chat or session, never in the one that wrote the
artifact.

## Walking-skeleton initiative

| Step | Who | Skill | Artifact |
|---|---|---|---|
| Outline | product-manager | `/write-outline` | `docs/outline/{id}.md` |
| PRD candidate | product-manager | `/write-prd` | `docs/prd/{id}/{n}.md` (`n`=1..4) |
| Readiness | product-manager | `/run-readiness` | score; grilling interview; after handover yes on one `n`, **red-team** a rival shape. Catalogue seams only — not as-built |
| Answer questions | product-manager | grilling chat, or edit `questions.md` | fill `answer` on every `blocks: true` row (options, example, rec + why) |
| Fold answers | product-manager | `/write-prd` | **revise** latest `n` from those answers |
| Red-team rival | product-manager | `/write-prd` | `n+1` from the named rival shape (or answer readiness's red-team skip question) |
| Promote | product-manager | `/run-readiness` asks, `/write-prd` executes | readiness asks the promote question (recommendation, pros/cons, your why); `/write-prd` promote writes live `docs/prd/{id}.md` from that answer |
| Commit PRD papers | product-manager | `/commit-workspace` | only `forge.includable` (harness/pin stay unstaged) |
| Ask PRD | product-manager | `/open-pr` | **ready** PR into the integration branch |
| Sign PRD | intent-decider | `/sign-gate` | approve-review-body attestation |
| Ground PRD | tech-lead | `/ground-prd` | `docs/grounding/{id}/` on **this service** (in/out + as-built + questions) |
| Revise-live | product-manager | `/write-prd` | fold grounding WHAT answers into `docs/prd/{id}.md` when grounding blocks |
| Spec + manifest | tech-lead | `/write-spec` | `docs/spec/{id}/spec.md`, `manifest.yaml` (PRD from meta's integration branch) |
| Tests | quality-engineer | `/write-tests` | `docs/spec/{id}/test-cases.md` (cases, no code) |
| Review spec | tech-lead, not the spec's author | `/review-spec` **in a fresh chat** | `docs/spec/{id}/review.md`, posted on the spec pull-request |
| Sign spec | design-decider | `/sign-gate` | attestation |
| Build task | software-engineer | `/build-task` (rc.8, in progress; replaces `/build-wave`) | task branch `{kind}/{id}-{task}`, `docs/spec/{id}/tasks/{task}.md`; task PR into `feature/{id}` |
| Review task | code-reviewer, not an author | `/review-change` (rc.8, in progress; replaces `/review-code`) | GitHub review on the task PR |
| Verify task | whoever verified, not an author | `task/verified` label | removed on any push |
| Close wave | tech-lead | `/close-wave` | `docs/spec/{id}/closeout/W{wave}.md` (REQ → task PR) on the closeout PR into `feature/{id}` |
| Accept wave | design-decider | per repo `wave_signoff` | `none`: required checks; `label`: `wave/accepted` on the wave ticket; `gate`: `/sign-gate wave` |
| Sign integrate / release / closure | decider | `/sign-gate` | attestation (`feature/{id}` → integration at integrate) |

Helpers: `/check-stale`, `/eval-skill`, `/review-learnings`. Forge:
`/commit-workspace`, `/open-pr`, `/sync-board` (after each step that carries
it: the adopted intake issue from triage or the PRD gate, wave and task
sub-issues at the spec gate, states and the verified attribute on each task
pull request, task and wave gate, integrate and closure).

In-flight work keeps its stamp `skill-version`. A skill bump canaries
**new items only**.

## Daily kinds (P2)

Start with `/triage-item` (kind + attributes). Then:

| Kind | Path |
|---|---|
| enhancement | `/ground-prd` → spec for one repo → tests → tasks → integrate |
| bug | failing test first → tasks → integrate; one task takes the shortcut (task PR straight into the integration branch) |
| chore | tasks + existing tests; no new PRD; one task takes the shortcut |
| spike | `docs/spike/{id}.md`; **no merge** |
| harness | launchpad opens `harness/{id}` (a pin move or harness files) into the integration branch; the housekeeping decider signs (no build, no papers) |
| initiative | table above; first programme initiative is the walking skeleton |

Each kind's flow and integrate decider are in the contract's `kind_flows`.

## Papers vs evidence

No extra purge command. walk-time papers exist while the item is open.
No git file for a GitHub PR description. `/sign-gate` on the touched
repo is the only drop. The live PRD stays until **initiative closure**
on meta.

| Paper | Path | Keep? | Gone at |
|---|---|---|---|
| Outline | `docs/outline/{id}.md` | no | promote (with the candidates) |
| PRD candidates | `docs/prd/{id}/{n}.md` | no | promote |
| Readiness + questions | `docs/readiness/{id}/` | no | `/sign-gate` **prd** |
| Grounding (per service) | `docs/grounding/{id}/` | no | `/sign-gate` **spec** |
| Live PRD | `docs/prd/{id}.md` | until close | `/sign-gate` **closure** on meta |
| Spec + manifest, task records, closeouts | `docs/spec/{id}/` | no | `/sign-gate` **integrate** |
| `{id}` tests | `tests/acceptance/{id}/` | fold then drop | `/sign-gate` **integrate** → `tests/acceptance/{area}/` |
| LEARN | `docs/records/{id}/learnings.yaml` | no | harvest |
| Spike | `docs/spike/{id}.md` | until close | closure |
| Domain tests, quarantine, incidents | as contracted | **yes** | — |
| GitHub PR / Approve / verify bundle | not a repo file | evidence-off-tree | — |

Do not add `pr-body.md`. Forge composes the PR body from the live artifact.

## Forge pull requests

Same style for every pull request (prd, spec, task, closeout, integrate):

1. Content skill emits `sdd-delivery/v3` `handoff.forge`: `title`,
   `body-from` the live artifact, `includable`. Task, closeout and
   integrate also fill `head_ref` and `base_ref`.
2. `/commit-workspace` stages **only** `includable`.
3. `/open-pr` opens a **ready** PR into its base (`feature/{id}` for task and closeout PRs, else the integration branch); `{gate}/revised` only when it updates an existing PR.
   GitHub description is composed from `body-from`. No `pr-body.md` in git.
   A person confirms the prd hop (`authorization: explicit`); the others are
   `automated` (forge nodes: `provider: github`). There is no mark-ready node.
4. `/sign-gate` on that reviewable PR. A draft (hand-made) is refused.

| Gate | Baton from | `body-from` | Label |
|---|---|---|---|
| prd | `/write-prd` promote | `docs/prd/{id}.md` | `prd/revised` |
| spec | `/review-spec` | `docs/spec/{id}/spec.md` | `spec/revised` |
| wave | `/close-wave` | `docs/spec/{id}/spec.md` | `wave/revised` |

## Sign

`/sign-gate` writes a fenced YAML `attestation` on the Approve review body or a
PR comment (`item`, `kind`, `gate`, …). `stamp.repo` and
`attestation.repo` are both `owner/name`. REVIEWERS is read from the integration branch.
Catch-all `* @x blocking` is rejected.

## Frozen v2

This pin is a **clean slate**. Frozen packages live on **tag `v0.5.6`**, not
here. In-flight v0.5.6 programmes stay on that tag. New programmes use this
walk.

## Board plan (interface for walkers)

`python3 prayog-skills/scripts/board_plan.py --id <id> --kind <kind> --meta <owner/meta>
--facts <facts.json> [--prd <meta>/docs/prd/<id>.md] [--manifest <repo>/docs/spec/<id>/manifest.yaml
--repo owner/name …] [--flow <override>]` prints the board projection as versioned
JSON (`schema_version: 2`): `id`, `kind`, `flow` (`shortcut` when the kind flow
resolves to one), `held`, `repos` (owner/name → keys: one key map per repo per
run) and `tickets`, parents before children. Each ticket has `key` (also in a
created body as `<!-- prayog-board: KEY -->`), `kind` (a `board.tickets` type:
`item`, `wave`, `task`), `repo_role`, `repo`, `adopt` (`intake`: the item is the
intake issue, never created, body untouched), `title` (null: keep the issue's),
`body`, `labels`, `parent` (the key it is a sub-issue of), `state` (`planned`,
`in-progress`, `blocked`, `done`, `stopped`), `closed`, `held`, `link` (a task's
pull request), `attributes` (a task's `verified`: actor, actor-type, at, label)
and `progress` (children total, done, per attribute). The facts file is what
happened on the forge (reached steps per item, repo and ticket key; hold;
stop records); the script's help documents it. Every ticket type is read from
the lock, so a new type in `board.tickets` needs no code. `/sync-board` applies
the plan with `gh`; a walker that writes tickets itself applies the same plan.
A change to the shape raises `schema_version`.

## Checking a step (people and walkers)

`python3 prayog-skills/scripts/check.py <step-or-gate> <id> [--repo DIR] [--ref SHA] [--json]` runs the
validator the workflow names for that node (`validator:`) on the artifact it
hands off (`handoff_from`) — the same check the skill's agent ran. Use it to
verify an agent's PASS: a developer in the IDE terminal, a reviewer, a
decider, or an automated walker get the same verdict, findings, `Next:` and
`Handoff:`. For a gate (`prd`, `spec`) it runs the gate's validator and the
walk record and prints the drop paths and accepted risks; `--ref` checks the
attestation's `facts-head` after the drop. `--json` prints the same result as versioned
JSON (`schema_version: 1`: node, kind, id, validator, verdict, findings
`[{code, message}]`, outcome, handoff `{path, artifact}`, next, drop,
accepted_risks).
