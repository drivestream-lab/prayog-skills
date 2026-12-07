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
| Build task | software-engineer | `/build-task` | task branch `{kind}/{id}-{task}`, tests first, `docs/spec/{id}/tasks/{task}.md`; task PR into `feature/{id}` (integration branch on the single-task shortcut) |
| Review task | code-reviewer, not an author | `/review-change` | findings as a comment review on the task PR (never an approval) |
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

`python3 prayog-skills/scripts/check.py <step-or-gate> <id> [--repo DIR] [--ref SHA] [--kind KIND] [--task TSK-…] [--json]` runs the
validator the workflow names for that node (`validator:`) on the artifact it
hands off (`handoff_from`). That is the same check the skill's agent ran. Use it
to verify an agent's PASS: a developer in the IDE terminal, a reviewer, a
decider and an automated walker all get the same verdict, findings, `Next:` and
`Handoff:`. For any gate it checks the gate from its contract declaration
(`prayog-skills/references/gate-script.md`):

- the item's kind path;
- the repo role;
- the walk (the steps since the previous gate);
- the gate script's refusals;
- the signed artifacts;
- the drop paths, derived from `drop-at` and confined to their declared folders.

Tasks run in parallel, so an item can have several task records. A step whose artifact
has a `{task}` (or `{wave}`) reads the one `--task` names. Without `--task` it reads the
one the checked-out branch names (`{kind}/{id}-{task}`), or the only one. When several
tasks exist and none is named, it refuses `ambiguous-task` and names the fix. Waves run
one after another, so it reads the latest wave unless `--wave` names one. A gate that no
one signs (the task gate) ends with what its policy check needs at the repo's level,
not with a sign. It prints the drop paths and the accepted risks. `--ref` checks the attestation's
`facts-head` after the drop. `--json` prints the same result as versioned JSON
(`schema_version: 1`: node, kind, id, validator, verdict, findings
`[{code, message}]`, outcome, handoff `{path, artifact}`, next, drop,
accepted_risks).

`walk_check.py <gate> <id> [--repo DIR] [--json]` checks the walk to a gate as
far as it has got and writes the walk record. `attest.py <gate> <id> --pr N
--facts-ref SHA --signer LOGIN --actor-type human|agent` prints the
attestation. `receipt.py <gate> <id>` checks a gate's receipt (attestation,
digests, drops). A broken receipt names `/sign-gate <gate> <id> --repair`.

## Extending the workflow (a step, a gate, a ticket type, a kind)

Each extension is YAML plus, at most, one validator or gate script. No tool
changes: `check.py`, `attest.py`, `walk_check.py`, `receipt.py` and
`board_plan.py` name no step, gate or ticket type. After editing the YAML,
regenerate the lock with `scripts/gen_contract_lock.py`. `tests/test_extension_yaml_only.py`
walks a toy of each through every tool.

**Add a step.**

1. In `delivery-contract.yaml` `artifacts`, declare what the step writes: `role`,
   `path` (built from `{id}`; `{n}`, `{task}`, `{wave}` for several per item),
   `lifecycle` and `drop-at` (the gate id that drops it, or a step drop point).
2. In `workflow.yaml` `nodes`, add the step: `type: skill`, `lane`, `validator`
   (a script in `scripts/` with `lint(path) -> [findings]`, and optionally
   `after_pass(path)`, a `gate` keyword for its check inside a gate's walk, and
   `record(path, item, repo, checks)` for the walk record), `handoff_from` (the
   artifact whose manifest carries the handoff), and `outcomes`.
3. Put it on a kind graph (`kinds.<kind>.graph`, `block: step`). Every gate
   after it now checks it in its walk.

**Add a gate.**

1. In `delivery-contract.yaml` `gates`, declare it once: `decider` (or
   `decider_from`), `repo_role`, `merge`, `signs`, `upstream`, `script`,
   `enforced_by`, `labels`, `profiles`.
2. Point artifacts' `drop-at` at the gate id. The drop list is derived from them.
3. In `workflow.yaml`, add a `nodes.<gate>` entry with `type: gate`, `outcomes`
   and `forge`. Put it on a kind graph as `{block: gate, id: <gate>}`.
4. Write a script only for the judgement the walk and the signed artifacts do
   not cover: `gate(item, kind, repo, gate) -> [refusals]`. It never computes
   drops. Give it the shared CLI: `sys.exit(pm.gate_main(sys.argv, __file__, __doc__))`.

**Add a ticket type.** In `board.tickets`, declare `repo_role`, `source`
(`intake` or `work-manifest`), `key`, `title`, `parent`, and optionally
`labels`, `body`, `link` and `attributes`. In `board.derive.<type>`, map each
step to the state it sets. Only steps on the item's kind path count.

**Add a kind.** List it in `kinds` and give it a `kind_flows` entry (`flow`,
`integrate_decider`, `done_at`). Give it a graph in `workflow.yaml` `kinds`. A
kind can pass through any shared gate. Its walk to that gate is its own steps,
and an `upstream` gate that is not on its path is not required (for example,
the spec gate of a kind without a PRD).

The item's kind is the `kind:` stamp on its artifacts. `--kind` overrides it. An unstamped item without `--kind` is refused (`unknown-kind`), never guessed.
