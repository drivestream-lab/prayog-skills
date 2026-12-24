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

A gate is signed by its decider approving its pull request on the current
head (the native rulesets: one approval by someone who is not an author,
dismissed on a push). One required check, `prayog`, judges the rest: the
route, the labels a task needs (`task/verified` at the `verified` level),
the dropped papers, the harness paths and the hold label
([policy-checks.md](policy-checks.md)). The setup writes the check, rendered
by the pin, into every governed repo.

## Lanes

Skills are grouped into lanes; each lane is run by its personas, and a
decision is made by the persona that owns it (`delivery-contract.yaml`
`lanes` and `decision_kinds`; every artifact stamps its `lane`).

| Lane | Personas | Skills | Judge |
|---|---|---|---|
| pm | product-manager | write-outline, write-prd, run-delphi, write-prd-red, run-readiness, evaluate-prd, resolve-decisions | run-readiness |
| solution | tech-lead | map-impact, write-solution, write-solution-red, review-solution, evaluate-solution, resolve-solution | review-solution |
| contract | tech-lead | write-contract, review-contract | review-contract |
| plan | tech-lead | plan-build, review-plan | review-plan |
| ux | ux-researcher, ui-designer, ux-reviewer, product-manager | write-ux-brief, build-lofi-wireframe, plan-ux-validation, distill-ux-feedback, review-ux | review-ux |
| spec | tech-lead, quality-engineer | ground-solution, write-spec, write-tests, review-spec, resolve-spec | review-spec |
| build | software-engineer, code-reviewer, quality-engineer, security-engineer, tech-lead | build-task, review-change | review-change |
| integrate | tech-lead, software-engineer, quality-engineer | close-wave | — |
| ops | any core role | triage-item, commit-workspace, open-pr, sync-board | — |

Run each judge in a fresh chat or session, never in the one that wrote the
artifact. The pm lane has one persona, so readiness is a second pass by the
same role, not a different reader; the planted evals (`evals/planted/`) are
its independent check.

## Walking-skeleton initiative

| Step | Who | Skill | Artifact |
|---|---|---|---|
| Triage | product-manager | `/triage-item` | `kind/initiative`, the item id from the kind's format (INIT-SHOP-012) and the board marker `<!-- prayog-board: {id} -->` on the intake issue. The PM (a person, or an agent passing only text a person gave it) supplies the ask and the context as text: the programme objective, the actors, business facts with their sources, policies, a glossary. A missing part is a warning, never a refusal. The triage stamp records the intake's digest and the context check; the stored text is the intake (`docs/intake/{id}.md`), copied verbatim as the outline's first commit and never changed |
| Outline | product-manager | `/write-outline` | `docs/outline/{id}.md`: challenge C1–C12 in three rounds — problem truth and size (evidence, today's workaround, why now, the candidate shapes, listed but not chosen, then the appetite in weeks, then scope and phases: in, out, later, and a standalone first phase when the PM defers part of the job), the shape choice (job and shapes, actors, adjacent PRDs), states and outcome (domain states, lifecycle, kill rule, success and guardrail). The appetite is the PM's statement of what the item is worth, in whole weeks; no estimate is ever checked against it. The outline sets the **objective** (`references/objective.md`): the outcome, its measure, the lines every shape must hold, what the first release must carry, what may flex, and the programme objective and jobs it serves — carried word for word by every PRD candidate and met by every rival. The brief is only the intake; only what it leaves open is asked, and a question its context would have answered is tagged a context gap; every assumed fact a recommendation rests on is carried |
| PRD candidate 1 | product-manager | `/write-prd` | `docs/prd/{id}/1.md`: carries the outline, adds numbered journeys, domain states (`STA`) and the words of every message (`MSG`). Asks nothing: what nobody settled becomes an `OPQ` readiness asks |
| Delphi on candidate 1 | product-manager | `/run-delphi` | a panel of domain, technology and business experts (a specialist only when the domain needs one), each a separate agent, assesses candidate 1's key blockers independently with web research and a three-step solution walk (identical solution in the domain, practicality, feasibility); the assessments are shared, a discussion follows, and the round report scores the key blockers solved by consensus. Accepted above 80%; otherwise repeated, at most 3 rounds, then escalated. After each round the items left for the PM are asked one per turn and recorded in `docs/delphi/{id}/questions.md`; the panel never closes a kill assumption, the problem's evidence, scope appetite or the kill line. Rounds live in `docs/delphi/{id}/rounds/{n}/`, the summary in `docs/delphi/{id}.md`; candidate 1 is revised in place with `source_stage: delphi` |
| Readiness on candidate 1 | product-manager | `/run-readiness` **in a fresh chat** | judges candidate 1 alone at stage `candidate-1`: R1–R18, V1–V5, H1; a one-question interview with **scope hammering** — the outline's scope holds, discovered surface is put to the PM as cut / later / bring-in, and at the contract's cap (`loop.max-questions` per round, `loop.max-rounds` per stage) the escalation recommends cutting to what is ready. Findings go back to `/write-prd` (revise); handover yes passes it on. Catalogue seams only — not as-built |
| Answer questions | product-manager | chat, one question per turn | readiness records each answer with `prayog ask` (options, example, rec + why); answers given for the PM wait in the decision packet `docs/readiness/{id}/decisions.md`, which never holds a loop |
| Red team | product-manager | `/write-prd-red` | attacks each of candidate 1's load-bearing claims (by id, in its strongest form) with `strategy-red-team`, and writes `docs/prd/{id}/2.md`: the strongest rival shape for the same job, judged by readiness at `candidate-2` in its own loop — or the no-rival record that shows the attacks that failed |
| Evaluate | product-manager | `/evaluate-prd` **in a fresh chat** | compares the passed candidates on E1–E5, recommends one and asks the PM which to promote; `docs/readiness/{id}/evaluation.md` records `promote_decision` |
| Promote | product-manager | `/write-prd` | copies the chosen candidate to the live `docs/prd/{id}.md` from `promote_decision` (outcome `promoted`); the candidates and readiness papers stay until the prd pull request |
| Resolve decisions | product-manager, in person | `/resolve-decisions` | after promote, in one sitting: every open question, assumption and packet entry on the promoted PRD is answered or overridden, and the PM reviews the promoted PRD (gap closure). It records the answers and folds none. Defaults may be accepted together, owner decisions never |
| Readiness on the promoted PRD | product-manager | `/run-readiness` **in a fresh chat** | judges the live PRD at stage `promoted`, once the packet is resolved; a new owner decision is asked of the PM in that session. **Minor** (handover yes): the answers are folded. **Major** (handover no, or a changed root or kill assumption): the PRD returns to candidate 1 (`docs/prd/{id}/1.md`, `returned`) and the walk starts again; the earlier pass's papers stay until the prd pull request and count for nothing |
| Fold | product-manager | `/write-prd` | folds every answer of the judgement, the packet and the review into the live PRD (outcome `folded`, with the forge baton for the pull request) |
| Commit PRD papers | product-manager | `/commit-workspace` | only `forge.includable` (harness/pin stay unstaged) |
| Ask PRD | product-manager | `/open-pr` | **ready** PR into the integration branch |
| Sign PRD | intent-decider | approves the prd pull request | the outline, PRD candidates and readiness papers are dropped on it |
| UX intake (when UX lane enabled) | ux-researcher | `/write-ux-brief` | `docs/ux/{id}/ux-brief.md` and index `docs/ux/{id}.md` in the solution-design repo: actors, `J-nn` flows, screen inventory, six-state matrix, `OQ-nn` |
| Lo-fi wireframe | ui-designer | `/build-lofi-wireframe` | `docs/ux/{id}/prototype-manifest.md` and locked greyscale Figma frames, with REQ-50 field-prototype flags |
| Validation plan | ux-researcher | `/plan-ux-validation` | `docs/ux/{id}/test-plan.md`: PDT and field tasks, participant codes, synthetic data rules, REQ-51 fallback |
| Feedback synthesis | ux-researcher | `/distill-ux-feedback` | `docs/ux/{id}/validation-report.md`: evidence-backed findings, fallback flags, one Go/Iterate/No-Go proposal; plus the cross-lane UX final report `docs/reports/{id}-UX-{report_name}-{version}.md` for the next lane (status/signoff, PRD input hashes, Figma links, completed flows, open issues, gaps, handoff envelope) |
| Review UX | ux-reviewer, not the author | `/review-ux` **in a fresh chat** | `docs/ux/{id}/review.md` (C01–C36 checklist, HCI heuristics, WCAG baselines) |
| Sign UX | design-decider | approves the UX pull request | `{kind}/{id}-ux` |
| Map impact | tech-lead | `/map-impact` | `docs/impact/{id}.md` in the solution-design repo: every catalog repo in / maybe / out, with the code that shows it, and a best-effort estimate |
| Solution candidate 1 | tech-lead | `/write-solution` | `docs/solution/{id}/1.md`: the PRD's contracts across the repos, decisions, order, a best-effort estimate; every repo the impact map has in is ordered |
| Review solution | tech-lead, not the author | `/review-solution` **in a fresh chat** | `docs/solution/{id}-review.md` (D1–D8): one paper at its stage (`candidate-1`, `candidate-2`, `promoted`), each stage its own loop; never a comparison |
| Red team the solution | tech-lead | `/write-solution-red` | attacks candidate 1's load-bearing decisions (`SLD`/`CTR` ids, in their strongest form) with `strategy-red-team`, and writes `docs/solution/{id}/2.md`: a rival that differs in shape (other repos, interfaces or contracts, data owners) judged at `candidate-2`, or the no-rival record that shows the attacks that failed |
| Evaluate solution | tech-lead | `/evaluate-solution` **in a fresh chat** | compares the passed candidates on X1–X5, recommends one and asks which goes on (`solution-choice`); `docs/solution/{id}/evaluation.md` records `promote_decision` |
| Promote solution | tech-lead | `/write-solution` | copies the chosen candidate to `docs/solution/{id}.md` (outcome `promoted`) |
| Resolve solution | tech-lead or design-decider, in person | `/resolve-solution` | after promote, in one sitting: every open question and packet entry on the promoted solution is answered or overridden, and the owner reviews it (gap closure); folds none |
| Review the promoted solution | tech-lead, not the author | `/review-solution` **in a fresh chat** | stage `promoted`: **minor** → the fold; **major** → back to candidate 1 (`returned`) |
| Fold solution | tech-lead | `/write-solution` | folds the owner's answers and review edits (`folded`); outcome `folded`, with the forge baton |
| Sign solution | design-decider | approves the solution pull request | `{kind}/{id}-solution` |
| Contract | tech-lead of the provider | `/write-contract` | `contracts/{id}-{contract}/v{n}/` in the provider repo: typed fields, examples, and the OpenAPI or AsyncAPI spec that carries them |
| Review contract | tech-lead, not the author | `/review-contract` **in a fresh chat** | `docs/contracts/{id}/{contract}-review.md` (I1–I5) |
| Sign contract | design-decider | approves the contract pull request | `{kind}/{id}-contract-{contract}` |
| Ground solution | tech-lead | `/ground-solution` | `docs/grounding/{id}/` on **this service** (its share of the signed solution and contracts against the code, in/out + as-built + assumptions + questions) |
| Revise-live | product-manager | `/write-prd` | fold grounding WHAT answers into `docs/prd/{id}.md` when grounding blocks |
| Spec + manifest | tech-lead | `/write-spec` | `docs/spec/{id}/spec.md`, `manifest.yaml` with this repo's best-effort estimate (PRD from meta's integration branch) |
| Tests | quality-engineer | `/write-tests` | `docs/spec/{id}/test-cases.md` (cases, no code) |
| Review spec | tech-lead, not the spec's author | `/review-spec` **in a fresh chat** | `docs/spec/{id}/review.md`, posted on the spec pull-request |
| Resolve spec | tech-lead, in person | `/resolve-spec` | the lane's last clearing point: every open assumption, spike, unanswered question and `[assumed]` fact across the item is closed (or handed to the plan), and the owner reviews the spec; `docs/spec/{id}/decisions.md` |
| Sign spec | design-decider | approves the spec pull request | |
| Plan (many repos) | tech-lead | `/plan-build` | `docs/plan/{id}.md` in the solution-design repo: one order across the repos' waves, an estimate per wave and the critical path's total |
| Review plan | tech-lead, not the author | `/review-plan` **in a fresh chat** | `docs/plan/{id}-review.md` (P1–P6) |
| Sign plan | release-decider | approves the plan pull request | `{kind}/{id}-plan` |
| Build task | software-engineer | `/build-task` | task branch `{kind}/{id}-{task}`, tests first, `docs/spec/{id}/tasks/{task}.md`; task PR into `feature/{id}` |
| Review task | code-reviewer, not an author | `/review-change` | findings as a comment review on the task PR (never an approval), kept as `docs/spec/{id}/reviews/{task}.md` |
| Verify task | whoever verified, not an author | `task/verified` label | removed on any push |
| Close wave | tech-lead | `/close-wave` | `docs/spec/{id}/closeout/W{wave}.md` (REQ → task PR) on the closeout PR into `feature/{id}` |
| Review wave | tech-lead, not the author | `/review-wave` **in a fresh chat** | `docs/spec/{id}/closeout/reviews/W{wave}.md` (W1–W5), posted on the closeout PR |
| Accept wave | design-decider | per repo `wave_signoff` | `none`: required checks; `label`: `wave/accepted` on the wave ticket; `gate`: approves the closeout pull request |
| Sign integrate / release / closure | decider | approves the pull request | (integrate branch `{kind}/{id}-integrate`, cut from the tip of `feature/{id}`, → integration at integrate; the drop is committed on it; `feature/{id}` is deleted after the merge) |

Forge:
`/commit-workspace`, `/open-pr`, `/sync-board` (after each step that carries
it: the adopted intake issue from triage, wave and task
sub-issues at the spec gate, states and the verified attribute on each task
pull request, task and wave gate, integrate and closure).


## The solution lane

The solution lane runs in the solution-design repo, on its lane branch
`{kind}/{id}-solution`, after the PRD gate merges; the PRD is read from
meta's integration branch. It walks as the pm lane does:

1. `/map-impact` writes one impact map for both candidates: the superset of
   the repos either may touch.
2. `/write-solution` drafts candidate 1 (`docs/solution/{id}/1.md`);
   `/review-solution` judges it alone at `candidate-1`, in its own loop.
3. `/write-solution-red` attacks candidate 1's load-bearing decisions and
   writes candidate 2: a rival of another shape (repos, interfaces or data
   owners), judged at `candidate-2` — or a no-rival record, which goes
   straight to the comparison.
4. `/evaluate-solution` compares the passed candidates on X1–X5, blind, and
   asks which goes on; `/write-solution` promotes the answer to
   `docs/solution/{id}.md`.
5. `/resolve-solution`: the owner answers every open question and packet
   entry on the promoted solution, in person; nothing is folded yet.
6. `/review-solution` judges the promoted solution: minor → `/write-solution`
   folds and hands the pull request; major → back to candidate 1.
7. The design decider approves the solution pull request; the candidates,
   evaluation, logs and review drop on it. The impact map and solution stay
   until closure.

## Kinds

Every delivery kind — initiative, enhancement, bug, chore, incident-fix,
data-migration, deprecation — starts at `/triage-item` and then walks one
path, the initiative's: outline and PRD → solution → spec → build → closure,
done at closure. `/triage-item` takes intake text (usual for an initiative) or
an issue link (usual for a bug, an enhancement, a chore, …); both become the
same intake, `docs/intake/{id}.md`: the triage record, copied verbatim and never
changed (new facts arrive as answers; a re-triage is a new revision). An
initiative's intake also carries its context; other kinds bring none and state
only the objective's outcome and must-hold lines. The item id comes from the kind's format, such as BUG-API-31 for
a bug triaged from shop-api issue 31.

| Kind | Path |
|---|---|
| every delivery kind | the table above |
| rollout | `/triage-item` → the rollout gate |
| harness | the setup opens `harness/{id}` (a pin move or harness files) into the integration branch; the housekeeping decider signs (no build, no papers) |

`/write-prd` refuses only a kind with its own path (`wrong-kind`). Lane jump —
a kind naming lanes it skips — is provisioned, not built (contract `lane_jump`).

Each kind's flow and integrate decider are in the contract's `kind_flows`: the design decider signs the
integrate gate; only the release team approves into the release branch (its ruleset names that team's review).

## Papers vs evidence

No extra purge command. walk-time papers exist while the item is open.
No git file for a GitHub PR description. The drop is committed on the gate's
pull request in the touched repo (`/open-pr`), and the `prayog` check refuses
one that left a paper behind. The live PRD stays until **initiative closure**
on meta; the impact map, solution, plan and ux stay until closure on the
solution-design repo. Closure is one pull request per repo whose role holds a
paper it drops (policy.json `gates.closure.drops` lists that repo's own);
a service keeps nothing to closure. A stopped item (its owner chose stop, or
a step's outcome led to stop) runs nothing more: `prayog frontier` offers a
closure in each repo that still holds its papers, dropping them.

| Paper | Path | Keep? | Gone at |
|---|---|---|---|
| Outline | `docs/outline/{id}.md` | no | **prd** gate |
| PRD candidates, the red team's record | `docs/prd/{id}/{n}.md` | no | **prd** gate |
| Readiness, questions, decision packet, evaluation | `docs/readiness/{id}/` | no | **prd** gate |
| Grounding (per service) | `docs/grounding/{id}/` | no | **spec** gate |
| Live PRD | `docs/prd/{id}.md` | until close | **closure** gate on meta |
| Impact map, live solution, plan, ux | `docs/impact/`, `docs/solution/`, `docs/plan/`, `docs/ux/` | until close | **closure** gate on solution-design |
| Spec + manifest, task records, closeouts | `docs/spec/{id}/` | no | **integrate** gate |
| The team's tests | where the team keeps them | **yes** | — |
| GitHub PR / Approve / verify bundle | not a repo file | evidence-off-tree | — |

Do not add `pr-body.md`. Forge composes the PR body from the live artifact.

## Forge pull requests

Same style for every pull request (prd, spec, task, closeout, integrate):

1. Content skill emits `sdd-delivery/v3` `handoff.forge`: `title`,
   `body-from` the live artifact, `includable`. Task, closeout and
   integrate also fill `head_ref` and `base_ref`.
2. `/commit-workspace` stages **only** `includable`.
3. `/open-pr` opens a **ready** PR into its base (`feature/{id}` for task and closeout PRs, else the integration branch; the integrate PR is from `{kind}/{id}-integrate`, cut from the tip of `feature/{id}`). For a gate it refuses unless `prayog check` passes at the
   commit before the drop (its upstream check among the refusals), commits the drop, writes the
   decider summary into the description, and requests the decider team's review.
   GitHub description is composed from `body-from`. No `pr-body.md` in git.
   A person confirms the prd hop (`authorization: explicit`); the others are
   `automated` (forge nodes: `provider: github`). There is no mark-ready node.
4. The decider approves that pull request on its head; it merges once `prayog` passes.

| Gate | Baton from | `body-from` |
|---|---|---|
| prd | `/write-prd` fold | `docs/prd/{id}.md` |
| spec | `/review-spec` | `docs/spec/{id}/spec.md` |
| wave | `/close-wave` | `docs/spec/{id}/spec.md` |

## The board

The board is a one-way picture of how each item is handled and planned. Only `/sync-board` writes or closes a
ticket; no paper, gate or check reads the board; no pull request carries a closing keyword (they name their
tickets with plain `item:`, `repo:`, `wave:` and `task:` lines).

| Ticket | Lives in | One per | From | Done when |
|---|---|---|---|---|
| item | the intake repo (its issue, adopted) | work item | triage | the closure pull request merges (after meta and solution-design closed) |
| repo | that repo | repo the impact map puts `in` | the solution gate | that repo's integrate pull request merges |
| contract | the provider's repo, under its repo ticket | contract in the solution | the solution gate | its contract pull request merges |
| wave | its repo, under its repo ticket | wave of the work-manifest | the spec gate | its closeout merges |
| task | its repo, under its wave | task | the spec gate | its task pull request merges, verified |

Fields: **Lane** — the lane of the latest step the ticket reached (pm, solution, contract, spec, plan, build,
integrate …), so the board shows where each item is; **Contract** — `CTR@vN` on a contract ticket; **Order** —
the wave's place in the signed plan; **Appetite** — the item's weeks from the PRD; **Estimate** — the latest
lane's best-effort estimate (the item's plan, solution or impact map; a repo's work-manifest; a wave's row in the
plan); **Actual** — the item's weeks since the PRD gate merged, from merge dates; **Context** — an
initiative's context as triage found it: supplied, partial or missing. The board shows them side by side and
never compares them. The plan's `after` also becomes native blocked-by dependencies; where the
forge refuses one (across repos), Order alone carries the order. A wave that needs a contract (its
work-manifest's `needs: CTR-n@vN`) is blocked by that contract's ticket, and the contract's ticket lists the waves
that provide it; refused across repos, the wave's body carries the need. A contract no wave provides is reported,
never invented. The item's gate, closeout, integrate, release and
closure pull requests are Project items too, with their Lane and their merge state as Status. A closed ticket's
reason is `completed` when done, `not planned` when stopped. A task branch is cut linked to its task ticket.

A task ticket is **ready** when a builder may claim it: the plan is signed (with one service repo there is no
plan, and the spec is), its wave is blocked by no open ticket (the plan's order, the contracts it needs), every
task of the repo's earlier waves has merged, and nobody is assigned. The build grows one task at a time, by a
person or an agent alike:

1. **Ready view** — pick a `ready` task ticket on the board.
2. **Claim** — assign yourself to it; an assigned ticket is no longer ready.
3. **Build** — `/build-task {id} {task}`. `prayog lint task plan` refuses a task that is not ready, naming
   what it waits for: the unsigned plan, the wave the plan puts first, the earlier wave's open task, or a contract
   its wave needs that is not published on its provider's integration branch (that contract is read there, as
   signed, and recorded in the task's sources).
4. **Pull request** — the task pull request into `feature/{id}`.
5. **Verify** — someone who is not an author sets `task/verified` (where the repo's task gate level asks).
6. **Merge** — the task gate merges it into `feature/{id}`; the ticket is done, and the next wave's tasks
   become ready once every task before them has merged.

## Sign

The decider approves the gate's pull request on its current head. A
Request-changes review sends the work back to its producer and counts as a
gate round; a push dismisses an approval. A gate is done when its pull request
has merged. No skill approves.

The pull request's description carries what the decider approves (`prayog check <gate> {id} --json`
`summary`): the papers it signs, the callouts, the accepted risks, the open items, and two lines shown and
never checked — the **comparison** (`appetite 8 wk · impact … · solution 6 wk (2027-W05–2027-W10) · spec … ·
plan … · actual 3 wk (…)`: the PM's appetite, every lane's best-effort estimate, "not estimated" where a lane
gave none, and the actual weeks from merge dates) and, for an initiative, the **context** line (the intake's
context check and the context gaps). The prd gate also calls out the **facts to supply next time**: each
context part a question needed and the intake lacked, with the questions that showed it.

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
not with an approval. It prints the drop paths, the accepted risks and the decider summary. `--ref` checks
the step at a commit before the drop. `--json` prints the same result as versioned JSON
(`schema_version: 1`: node, kind, id, validator, verdict, findings
`[{code, message}]`, outcome, handoff `{path, artifact}`, next, drop,
accepted_risks, summary, forge_refs, warnings, unchecked). A warning is information, not a
finding (papers not committed yet); an `unchecked` entry is a read this session could
not make (`NOT CHECKED HERE`), never a pass. After a gate drops the papers, the kind comes
from the checked-out branch (`{kind}/{id}-integrate`) or the papers as they were
before the drop, so `--kind` is needed only when those disagree.

`prayog check <gate> <id> --record` adds the walk record: how far the walk to the gate has
got and what its papers say (questions, rounds, candidates, the promote decision, the review
loop, where the lane stands). On `feature/{id}`, where several task records
exist, name the task with `--task` (else `ambiguous-task`); `--wave` names a wave the same way.
`prayog upstream <step> <id> [--contract CTR]` checks a step's upstream: every paper it consumes that
another gate signs, read on its repo's integration branch (programme.json's `branches.integration`, fetched
first), refused `unsigned-upstream` when not there and `stale-upstream` when it changed since the step read it
(`references/sources.md` § Upstream). `prayog claim` runs it before a step starts; every gate runs it again.
`prayog receipt <gate> <id>` reads a gate's merged pull request for the item, by hand.
