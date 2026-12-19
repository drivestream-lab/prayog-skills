# Human guide — sdd-delivery/v3

Our names. Not BMAD-compliant. Artifacts answer the same questions (why,
capabilities, constraints, non-goals, success) under **our** headings.

Works with **Cursor**, **Claude Code**, PI, and OpenCode. After the setup
applies the repo's manifest (`docs/setup-interface.md`):

| Runtime | Skills live at | Invoke |
|---|---|---|
| Cursor / PI / OpenCode | `.agents/skills/<name>/` | `/<name>` |
| Claude Code | `.claude/skills/<name>/` | `/<name>` |

Open the **repo root**. The skill links are committed (relative symlinks into
the `prayog-skills` submodule), so a clone with its submodule has them — no
setup tool, no token:

```bash
git clone --recurse-submodules <repo>     # or: git clone <repo> && git submodule update --init
git config --global submodule.recurse true   # once: pull and checkout keep prayog-skills in step
```

Without `submodule.recurse`, a `git pull` that moves the pin leaves
`prayog-skills` behind: run `git submodule update`.

**On Windows**, Git checks the links out as text files unless symlinks are on
and the skills silently do not load: turn on Developer Mode, run
`git config --global core.symlinks true`, then clone again — or use WSL. In a
clone made without it: `git config core.symlinks true` and
`git checkout -- .harness .claude .agents`.

Gates are enforced by generated checks, not native approval counts: a task PR
merges at its repo's `task_gates` level (`policy-review`); a gate PR merges on
a decider-team approval or an attestation `autonomy` allows (`policy-gate`).
The setup writes both checks, rendered by the pin, into every governed repo.

## Lanes

Skills are grouped into lanes; each lane is run by its personas, and a
decision is made by the persona that owns it (`delivery-contract.yaml`
`lanes` and `decision_kinds`; every artifact stamps its `lane`).

| Lane | Personas | Skills | Judge |
|---|---|---|---|
| pm | product-manager | write-outline, write-prd, run-readiness, resolve-decisions | run-readiness |
| spec | tech-lead, quality-engineer | ground-prd, write-spec, write-tests, review-spec | review-spec |
| build | software-engineer, code-reviewer, quality-engineer, security-engineer, tech-lead | build-task, review-change | review-change |
| integrate | tech-lead, software-engineer, quality-engineer | close-wave | — |
| ops | any core role | triage-item, sign-gate, check-stale, review-learnings, commit-workspace, open-pr, sync-board | — |

Run each judge in a fresh chat or session, never in the one that wrote the
artifact. The pm lane has one persona, so readiness is a second pass by the
same role, not a different reader; the planted evals (`evals/planted/`) are
its independent check.

## Walking-skeleton initiative

| Step | Who | Skill | Artifact |
|---|---|---|---|
| Triage | product-manager | `/triage-item` | `kind/initiative`, the item id from the kind's format (INIT-SHOP-012) and the board marker `<!-- prayog-board: {id} -->` on the intake issue |
| Outline | product-manager | `/write-outline` | `docs/outline/{id}.md`: challenge C1–C12 in three rounds — problem truth and size (evidence, today's workaround, why now, the candidate shapes with the repos each touches, listed but not chosen, then the budget priced from them, then scope and phases: in, out, later, and a standalone first phase when the job does not fit the budget), the shape choice within the budget (job and shapes, actors, adjacent PRDs), states and outcome (domain states, lifecycle, kill rule, success and guardrail). Only what the brief leaves open is asked; every assumed fact a recommendation rests on is carried |
| PRD candidate | product-manager | `/write-prd` | `docs/prd/{id}/{n}.md` (`n`=1..4): carries the outline, adds numbered journeys, domain states (`STA`) and the words of every message (`MSG`). Asks nothing: what nobody settled becomes an `OPQ` readiness asks |
| Readiness | product-manager | `/run-readiness` | score R1–R18, V1–V6, H1; one-question interview with **scope hammering** — the outline's scope holds (frozen once, in the outline), discovered surface is put to the PM as cut / later / bring-in, and at the contract's cap (`loop.max-questions` per round, `loop.max-rounds`) the escalation recommends cutting to what is ready; after handover yes on one `n`, **red-team** a rival shape (required, within a smaller budget, for a large item). Catalogue seams only — not as-built |
| Answer questions | product-manager | chat, one question per turn | readiness records each answer with `prayog ask` (options, example, rec + why) |
| Resolve decisions | product-manager, in person | `/resolve-decisions` | when agents ran the rounds for the PM, every owner decision they (or an answer policy) answered waits in **one decision packet** `docs/readiness/{id}/decisions.md` (readiness writes it: roots first, at most `decision_packet.cap` owner decisions before it recommends a smaller phase). The PM confirms, changes or **sends back** each entry, one per turn; defaults may be accepted together, owner decisions never. Readiness routes the answers: a changed answer is folded (`/write-prd` revise, `source_stage: owner`), a changed root goes back to the outline. The prd gate refuses until the packet is resolved and every answer in it is the PM's |
| Fold answers | product-manager | `/write-prd` | **revise** latest `n` from those answers |
| Red-team rival | product-manager | `/write-prd` | `n+1` from the named rival shape (or answer readiness's red-team skip question) |
| Promote | product-manager | `/run-readiness` asks, `/write-prd` executes | readiness asks the promote question (recommendation, pros/cons, your why); `/write-prd` promote writes live `docs/prd/{id}.md` from that answer |
| Commit PRD papers | product-manager | `/commit-workspace` | only `forge.includable` plus the promote drops (harness/pin stay unstaged) |
| Ask PRD | product-manager | `/open-pr` | **ready** PR into the integration branch |
| Sign PRD | intent-decider | `/sign-gate` | approve-review-body attestation |
| Map impact (many repos) | tech-lead | `/map-impact` | `docs/impact/{id}.md` at meta: every catalog repo in / maybe / out, with the code that shows it |
| Solution | tech-lead | `/write-solution` | `docs/solution/{id}.md` at meta: the PRD's contracts across the repos, decisions, order; ledger claims |
| Review solution | tech-lead, not the author | `/review-solution` **in a fresh chat** | `docs/solution/{id}-review.md` (D1–D8) |
| Sign solution | design-decider | `/sign-gate` | attestation (`{kind}/{id}-solution`) |
| Contract | tech-lead of the provider | `/write-contract` | `contracts/{id}-{contract}/v{n}/` in the provider repo: typed fields, examples, and the spec every example runs against, served as the stub |
| Review contract | tech-lead, not the author | `/review-contract` **in a fresh chat** | `docs/contracts/{id}/{contract}-review.md` (I1–I5) |
| Sign contract | design-decider | `/sign-gate` | attestation (`{kind}/{id}-contract-{contract}`) |
| Ground PRD | tech-lead | `/ground-prd` | `docs/grounding/{id}/` on **this service** (in/out + as-built + questions) |
| Revise-live | product-manager | `/write-prd` | fold grounding WHAT answers into `docs/prd/{id}.md` when grounding blocks |
| Spec + manifest | tech-lead | `/write-spec` | `docs/spec/{id}/spec.md`, `manifest.yaml` (PRD from meta's integration branch) |
| Tests | quality-engineer | `/write-tests` | `docs/spec/{id}/test-cases.md` (cases, no code) |
| Review spec | tech-lead, not the spec's author | `/review-spec` **in a fresh chat** | `docs/spec/{id}/review.md`, posted on the spec pull-request |
| Sign spec | design-decider | `/sign-gate` | attestation |
| Plan (many repos) | tech-lead | `/plan-build` | `docs/plan/{id}.md` at meta: one order across the repos' waves |
| Review plan | tech-lead, not the author | `/review-plan` **in a fresh chat** | `docs/plan/{id}-review.md` (P1–P6) |
| Sign plan | release-decider | `/sign-gate` | attestation (`{kind}/{id}-plan`) |
| Build task | software-engineer | `/build-task` | task branch `{kind}/{id}-{task}`, tests first, `docs/spec/{id}/tasks/{task}.md`; task PR into `feature/{id}` (integration branch on the single-task shortcut) |
| Review task | code-reviewer, not an author | `/review-change` | findings as a comment review on the task PR (never an approval), kept as `docs/spec/{id}/reviews/{task}.md` |
| Verify task | whoever verified, not an author | `task/verified` label | removed on any push |
| Close wave | tech-lead | `/close-wave` | `docs/spec/{id}/closeout/W{wave}.md` (REQ → task PR) on the closeout PR into `feature/{id}` |
| Review wave | tech-lead, not the author | `/review-wave` **in a fresh chat** | `docs/spec/{id}/closeout/reviews/W{wave}.md` (W1–W5), posted on the closeout PR |
| Accept wave | design-decider | per repo `wave_signoff` | `none`: required checks; `label`: `wave/accepted` on the wave ticket; `gate`: `/sign-gate wave` |
| Sign integrate / release / closure | decider | `/sign-gate` | attestation (integrate branch `{kind}/{id}-integrate`, cut from the tip of `feature/{id}`, → integration at integrate; the drop is committed on it; `feature/{id}` is deleted after the merge) |

Helpers: `/check-stale`, `/review-learnings`. Forge:
`/commit-workspace`, `/open-pr`, `/sync-board` (after each step that carries
it: the adopted intake issue from triage, wave and task
sub-issues at the spec gate, states and the verified attribute on each task
pull request, task and wave gate, integrate and closure).


## Daily kinds (P2)

Start with `/triage-item` (kind + attributes + the item id from the kind's
format, such as BUG-API-31 for a bug filed as shop-api issue 31). Then:

| Kind | Path |
|---|---|
| enhancement | `/ground-prd` → spec for one repo → tests → tasks → integrate |
| bug | failing test first → tasks → integrate; one task takes the shortcut (task PR straight into the integration branch) |
| chore | tasks + existing tests; no new PRD; one task takes the shortcut |
| spike | `docs/spike/{id}.md`; **no merge** |
| harness | the setup opens `harness/{id}` (a pin move or harness files) into the integration branch; the housekeeping decider signs (no build, no papers) |
| initiative | table above; first programme initiative is the walking skeleton |

The PM lane (outline, PRD, readiness) is the initiative's path only, not the
path of daily work. An enhancement that changes what users see is flagged at
`/triage-item` and goes through `/ground-prd`; `/write-prd` refuses any other
kind (`wrong-kind`).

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
3. `/open-pr` opens a **ready** PR into its base (`feature/{id}` for task and closeout PRs, else the integration branch; the integrate PR is from `{kind}/{id}-integrate`, cut from the tip of `feature/{id}`); `{gate}/revised` only when it updates an existing PR.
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
`attestation.repo` are both `owner/name`.
Catch-all `* @x blocking` is rejected.

## Stops and holds

A skill that cannot go on stops: it posts a comment on the pull request (or
the ticket) that mentions the owning team, names the fix and the command that
resumes (`NEXT:`), and the board shows the item `blocked`. Fix it and run the
step again. A `hold` label on the item stops skills the same way (they check
it at the start and before each forge action). Detail: [`references/stop.md`](../references/stop.md).

## When something changes mid-way

Found a change partway through — a repo the impact map missed, a contract that
must change, a spec that cannot be built as written, a broken order, a blocker,
or work that is really another kind? Run `/correct-course {id}` in the repo
where you found it. It asks what changed in one sentence, raises one question of
the right kind to its owner (the contract's `decision_kinds`) in the log of the
lane that reopens, and stops; the frontier then shows the question as blocking
and who answers it. It never decides the change. Its route table is in
[`skills/correct-course/SKILL.md`](../skills/correct-course/SKILL.md); every row
is walked in `tests/fixtures/correct-course/routes.json`.

## Checking a step (people and walkers)

`python3 prayog-skills/bin/prayog check <step-or-gate> <id> [--repo DIR] [--ref SHA] [--kind KIND] [--task TSK-…] [--json]` runs the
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
accepted_risks, forge_refs, warnings, unchecked). A warning is information, not a
finding (papers not committed yet); an `unchecked` entry is a read this session could
not make (`NOT CHECKED HERE`), never a pass. After a gate drops the papers, the kind comes
from the checked-out branch (`{kind}/{id}-integrate`) or the papers as they were
before the drop, so `--kind` is needed only when those disagree.

`prayog check <gate> <id> --record` adds the walk record: how far the walk to the gate has
got and what its papers say (questions, rounds, candidates, the promote decision, the review
loop, where the lane stands). On `feature/{id}`, where several task records
exist, name the task with `--task` (else `ambiguous-task`); `--wave` names a wave the same way. `prayog attest <gate> <id> --pr N
--facts-ref SHA --signer LOGIN --actor-type human|agent` prints the
attestation. `prayog receipt <gate> <id>` checks a gate's receipt (attestation,
digests, drops). A broken receipt names `/sign-gate <gate> <id> --repair`.
