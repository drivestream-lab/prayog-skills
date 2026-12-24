# Changelog

All notable changes to prayog-skills are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]

## [3.0.0-rc.9.2] — 2026-12-22

### Fixed — triage's ending names the commit and the next step

- `prayog check triage-item` ended `Next: nothing for <id> … — /triage-item pass` and asked no commit (walk 2,
  F12, F13). A step whose own outcome ends its hop now names the item's next step in its kind graph (the
  workflow's order, never the item's state). A step whose contract asks a board sync starts the chain with
  `/sync-board`. A step with no handoff file lists its uncommitted papers in `Commit first:`.

### Changed — NEXT comes from the step that ran; the frontier and claims are removed

prayog gives paper shapes, the checks that guarantee them, and the gates where people sign; the person or agent
using it does the delivery and decides what runs when. The frontier had become an orchestrator: it inferred the
item's state from file times, rounds, claims and loops, and a live walk found many wrong routings from it.

- **NEXT is one line, from the step that just ran.** On PASS, `prayog check <step> <id>` ends with
  `Commit first: <the step's uncommitted papers>` when there are some, then one
  `Next: <command with the id> in <repo> — <why>` line. The command is the step's own handoff outcome through the
  contract (a chain through `/commit-workspace → /open-pr →` a gate stays one line); the why is the outcome and the
  paper's own reason (a judge's failing rows and its reasons). The JSON `next` carries the same lines; the
  `frontier` key is gone. Nothing is inferred: no file or commit times, no Loop / Pending / Done lists.
- **`prayog frontier` is removed.** What some checks needed from it is kept in `prayog/item_facts.py`, named for
  what it is: `ItemFacts.holds` (a kind-graph condition, for the upstream checks), `gate_signed` (a gate's papers on
  the branch it merges into), `wave_waits`, `unmerged_tasks` and `wave_closed` (build follows the signed plan's wave
  order) and `item_here` (the item from the branch or the repo). `pm.setup_needed` (only the frontier read it) is
  removed.
- **`prayog claim` is removed.** A claim lived in one checkout's git config, so another clone never saw it: it could
  not stop two people starting one step. Its two real guarantees move to `prayog upstream <step>`, which every
  step's Start runs (`references/next-step.md` § Start): an unsigned or stale upstream is refused, and so is a lane
  step on any branch but its lane's (`wrong-branch`, naming the lane's branch). The item id is optional there, as in
  `prayog check`.
- **A check judges a paper against the inputs it had.** The readiness rule no longer keeps a committed reshape
  report standing once the outline carried its answer, and no longer leaves `outline-amended` to the revise: both
  existed only because the frontier re-ran every step's check against later papers. The round cap and the
  escalation are unchanged.

### Fixed — walk 1 (peela) scripts: the PM lane's checks and routing

- **A closed id no longer blocks the check.** An answered question of an earlier round is history: its
  `targets` may name an open question a later revise closed (`bad-target` checks the current round only).
- **A reshape routes upstream.** After `/run-readiness` reshapes, NEXT names `/write-outline`, then `/write-prd`
  (the revise), then `/run-readiness`. Before, the decision packet made the step after look reached, and NEXT
  skipped the reshape.
- **A stale candidate is refused after a reshape.** A candidate is checked against the outline as it stands: an
  outline question the reshape added needs a decision (`outline-amended`), and a reshape sends its readiness
  answers to the revise (`answer-unfolded`). The readiness judge leaves `answer-unfolded` to the revise's check.
- **An uncarried reshape answer is refused.** A readiness answer with `supersedes: outline Q<n>` that no outline
  question carries (`carried_from`) is refused by `prayog lint outline` (`uncarried-reshape`).
- **The person an agent worked for is credited.** The `uncredited` warning compares a commit's identities (its
  name, its noreply login, its email's local part) with the stamp's people.
- **`prayog ask record` makes the log's folder** on the first record, and removes it again if the record is
  refused.
- **`prayog ask amend Q<n> --open`** corrects an open entry and keeps it open.
- **A quoted source holding `;` stays one fact** in `rests-on`.
- **The ask help text matches what record does** when the log already has a finding elsewhere.
- **An intake cite of a sentence the intake wraps over two lines matches it** (`bad-intake-cite`).
- **A bare id is refused when its name is not right before it** (`unnamed-id`). Before, a name anywhere in the 40
  characters before the id counted. A list that shares one name passes ("requirements REQ-07, REQ-09 and REQ-10").
- **The readiness report that sends a candidate back is not refused for it.** The judge lints the candidate it
  sends to a revise or a reshape; that candidate owes the report's answers (`answer-unfolded`), and the revise's
  check holds it, so the judge no longer reports it as `lint-overruled`.
- **`--help` prints help.** `prayog lint <paper> --help` prints the paper's rules (it gave a traceback), and
  `prayog stamp --help` prints its usage (it was refused).
- **A lint prints no `Next:` line.** Only `prayog check` names the next step.

### Fixed — at the cap only the escalation question is the owner's; granted rounds run on

- The question rule took every question of the cap round, and of every round the owner granted (`extend`), as an
  escalation: each was forced to the loop's escalation kind and answered by the owner in person. It now matches
  the judge: the escalation question is the one the report names (`escalation.q`), plus any question past the
  effective cap (`max-rounds` plus the rounds granted, `pm.granted`, shared with `check_escalation`). A routine
  question of the cap round or of a granted round stays routine.

### Fixed — a staged loop's cap counts the round within its stage

- A question's round is the log's overall round; the staged judges (`/run-readiness`, `/review-solution`) count
  their cap per stage. From overall round 5, a question in candidate 2 or the promoted stage was taken as raised on
  a capped loop and refused unless it was an escalation answered by the owner (`prayog lint questions`, `prayog
  ask`, closeout). The rule now asks the judge's own count (`round_at`, read from its report beside the log); an
  unstaged loop keeps the log's round. NEXT names the round within the stage ("round 2 of 5", not "round 7 of 5").

### Fixed — labels fit GitHub

- The `hold` label's description was 109 characters; GitHub refuses a label description over 100, so a setup
  stopped at the labels. It is shortened, and the contract proof refuses a label name over 50 characters or a
  description over 100.

### Changed — rc.9.2: every handover starts from the integration branch (X2)

A lane reads its upstream only from the producing repo's integration branch, as programme.json names it, at the
commit its gate merged; papers inside one lane (candidates, question logs, reports) stay on the lane's branch.

- **Upstream gates are derived from `consumes`**, never declared: a step's upstream is each consumed artifact
  that a gate other than its own signs (`pm.step_upstream`); a gate's is its steps' (`pm.gate_upstream`, which
  keeps X1's hand-over past a gate whose `when` does not hold). `gates.<gate>.upstream` is removed
  (`lock_schema` 14; prove_contract refuses it). Consumes now cover what each skill reads: `write-spec` and
  `plan-build` add `contract`, `build-task` adds `plan`, `run-readiness` adds `prd` (the promoted stage),
  `evaluate-prd` adds `outline`, `evaluate-solution` adds `prd` and `impact`, `write-tests` and `review-spec` add
  `work-manifest` and `grounding-report` — all optional, required where present.
- **One shared check, `prayog upstream <step> <id> [--contract CTR] [--repo PATH]`.** It reads each upstream
  paper, instance by instance (the PRD on meta; impact, solution and plan on solution-design; each contract the
  repo provides or consumes on its provider; the spec lane's papers of this repo, or of each covered repo), with
  `git show <integration>:<path>` after a fetch when the repo has a remote. It refuses `unsigned-upstream`,
  `stale-upstream` (the commit a paper recorded no longer matches the branch), `unfetched-upstream`,
  `no-integration-branch` and `missing-integration-branch`, and prints the `source:` rows to record. `prayog
  claim` runs it, so a step never starts without its upstream; every gate runs it for the steps it signs,
  replacing `gate_source_risks` (its callouts stay: `pm.gate_callouts`). `prayog lint task plan` uses it in place
  of `unsigned-plan` and `unpublished-contract`. An input of the lane's own gate (the grounding report for
  `/write-spec`) is never checked as upstream.
- **`pm.integration_ref` is programme.json's integration branch only**: `origin/<name>` with a remote, else
  `<name>`; never `origin/HEAD`, the release branch or `HEAD`. A missing one refuses (`pm.IntegrationError`,
  caught once by the CLI). Every reader of a signed upstream goes through it: the spec lint's contract waves, the
  assumption ledger (`pm.item_registers(item, <gate>)`: a paper of the reader's own gate is read where it is,
  every other as signed), the spec and plan gates' open-assumption check, the contract gate and lints, the plan
  lint and gate, the solution lint's PRD. A directory that is no git checkout is still read as it is.
- **Skills.** Every step's Inputs table is its `consumes`, both ways, with where each is read from (`prove_skills`
  `inputs-mismatch`), citing `references/sources.md` § Upstream, the one sentence on where an upstream is read.
  `/build-task`, `/close-wave`, `/review-change` and `/open-pr` no longer run `prayog receipt`: the claim and the
  gate check the upstream (`references/next-step.md` § Start). `prayog receipt` stays a read by hand.

### Changed — rc.9.2: the build lane starts from the signed plan (X1)

A person or an agent builds ticket by ticket: pick a `ready` task ticket, claim it, `/build-task`, the task
pull request, verify, merge into `feature/{id}`.

- **The task gate's upstream is the plan** (`gates.task.upstream: plan`). A gate off the item's path, or whose
  `when` does not hold, hands over its own upstream (`pm.gate_upstream`): with one service repo there is no
  plan, and a task waits for the spec. The wave and integrate gates keep the spec (their receipt reads the
  spec's drops in the service repo).
- **`prayog lint task plan` refuses** a task that may not start, naming what it waits for: `unsigned-plan`,
  `wave-waiting` (the frontier's `plan_waits`, one implementation), `earlier-wave-open` (the frontier's
  `open_tasks`) and `unpublished-contract`. It prints the receipt to check (`prayog receipt plan {id} --repo
  <solution-design>`) and each needed contract's file, provider and commit. The frontier reads the plan as
  signed on the solution-design repo's integration branch, never the working tree.
- **A consumer's contract is a build input.** `steps.build-task.consumes` adds `contract`: each contract the
  task's wave `needs`, read as signed on its provider's integration branch and recorded in the task record's
  `sources` (`missing-source` otherwise).
- **Ready on the board.** A new board state `ready` (`board.tickets.task.ready: {from: planned, to: ready,
  gate: task}`): the item reached the task gate's upstream, the wave is blocked by no open ticket, every task of
  the repo's earlier waves is done, and nobody is assigned (facts `tickets.{key}.assignees`). The setup adds the
  Status option; the guide's "The board" gives the builder's path.

### Changed — rc.9.2: objective, appetite and kickoff context (P1)

The PM states what an item is worth and what it is for; every lane publishes a best-effort estimate; the
three are shown side by side and never compared. No backward compatibility. `lock_schema` 13, setup
`manifest_schema` 2.

- **Weeks (P1.1).** `prayog/manifest/_weeks.py`: whole weeks and ISO week ranges (`2027-W05–2027-W12`); a
  malformed value is refused (`malformed-weeks`), a missing estimate reads "not estimated".
- **No fit checks (P1.2).** The appetite is whole weeks (`budget.weeks`, optional `by`, information only);
  removed: outline `shapes[].waves` and `budget.waves`, the wave-pricing round, `shape-over-budget`,
  `budget-grown-unasked`, `scope.fit`, the impact map's `over-appetite` and `cost`, the PRD's discovered cost,
  evaluate-prd E2's budget fit and readiness R1's budget-fit text.
- **One intake (P1.3).** `docs/intake/{id}.md` replaces `intake-local`: the triage stamp (with
  `intake-digest` and `context-check`), `## intake` and, for an initiative, `## context` (objective, actors,
  facts, policies, glossary — the PM's text, never a file) and `## context-check`. On a forge it is the triage
  comment's verbatim copy, committed first by `/write-outline`; it never changes (`intake-changed`). The brief
  is only the intake; a context line is cited `[observed: intake § Context, <line>]`. `has-remote` is gone.
- **The objective (P1.4).** `references/objective.md`: the outline sets `objective {outcome, measure,
  must_hold[OBJ-nn], first_release_must, may_flex, serves}`; every PRD candidate carries it word for word
  (`objective-changed`), a rival meets it with another shape, readiness R1 fails a narrower PRD. Outline
  questions name `targets` (C1–C12, OBJ ids); the PM lane never names repos (`repos-in-pm-lane`).
- **Estimates and actuals (P1.5).** The impact map, the solution, each work-manifest and the plan (per wave,
  and the critical path) carry an optional `estimate {weeks, calendar}`. The gate summary's `comparison` line
  shows the appetite, every estimate and the actual weeks from merge dates (the PRD gate's merge to the
  closure's; each wave's closeout week); NOT CHECKED HERE without a forge.
- **The board (P1.6).** New fields Appetite (number), Estimate and Actual (text) and Context (single select:
  supplied, partial, missing); `prayog board-plan --intake-text` and the facts' `merged` days fill them. The
  setup renders a single select's literal `options`; launchpad creates them and reports a field of the wrong
  type without changing it.
- **Context gaps (P1.7).** A question the context would have answered carries `context-gap: <part>`, counted
  per round in the outline and the readiness report (`context_gaps`); `serves.programme: "not stated"` is the
  gap `objective`. Warnings only: the prd gate calls out the facts to supply next time with their sources;
  every gate summary of an initiative carries the `context` line. Refused only for bad shape
  (`bad-context-gap`, `bad-intake-cite`).
- **Finish (P1.8).** A question's heading names `(targets: …)` (was `(checks: …)`); the meta's `targets:`
  wins. map-impact, write-solution, write-spec and plan-build ask for the best-effort estimate. Evals:
  planted `objective-changed`, `repos-in-pm-lane` and `context-gap` (the `context_gap` expectation), and the
  `triage-context` case's `intake_from_prompt` check (an agent PM passes only text a person gave it).

### Changed — rc.9.2: minimal governance (one check, native approvals)

Signing a gate is its decider approving the gate's pull request on the current head. GitHub's rulesets
enforce it (one approval by someone who is not the author or last pusher, stale approvals dismissed, merge
commits only, no bypass); one required check, `prayog`, judges the rest. No backward compatibility: the old
model's text, codes, fields and files are gone. `lock_schema` 11, setup `manifest_schema` 2, `policy.json`
`schema_version` 3 (`org`, `deciders`).

- **One check.** `prayog` is a commit status from `.github/workflows/prayog.yml` (on `pull_request_target`,
  never running pull-request code), with five rules: routing, labels, papers, harness, hold
  (`bindings.github.check`; [docs/policy-checks.md](docs/policy-checks.md)). A push removes `task/verified`.
  `.github/` and `.prayog/` change only from a `harness/{id}` branch. A repo job named `prayog` is refused
  (`reserved-name`).
- **The frontier reads the forge.** Approvals, Request-changes reviews and merges come through `gh`: a gate is
  done when its pull request has merged; its next step is "<decider team> approves PR #N"; a Request-changes
  review sends the work back and counts as a gate round; a stale revision is derived from the upstream's
  integration tip; the item hold is read from the ticket; closure fans out per repo.
- **`/open-pr` readies a gate's pull request**: it refuses unless `prayog check` passes at the commit before
  the drop and the upstream gate has merged (`prayog receipt`, after a fetch), commits the drop, writes
  `upstream: owner/name#N@head` and the decider summary (`prayog check --json` `summary`: what the gate signs,
  callouts, accepted risks, open items) into the description, and requests the decider team's review.
- **`prayog receipt`** is the gate's merged pull request for the item (an open one is no receipt; an unread
  list is `UNCHECKED`, exit 4).
- **The outline** is checked at `/write-outline` and dropped and signed with the prd pull request.

#### Removed

- `/sign-gate`, `/check-stale`, `/review-learnings`; `prayog attest`, attestations and `records.attestation`;
  `--repair`
- the `policy-branch-name`, `policy-merge-source`, `policy-review`, `policy-gate` and `policy-audit` checks,
  their workflows and team reads (`token_secret`)
- gate labels (`{gate}/approved`, `{gate}/revised`, the pins' `revise_labels`); `hold`, `task/verified` and
  `wave/accepted` are the labels left
- the shortcut flows (`shortcut`, `shortcut-if-single-task`); `kind_flows` are `feature` and `none`
- `autonomy.verify`, `autonomy.sign`, `autonomy.accept`, `verifiers`, `verify_independent`,
  `task_gates.guarded_paths` and the `open` task level (levels: `reviewed`, `verified`)
- the `spike` kind, its `finding` paper (`docs/spike/{id}.md`), the `spike-record` gate and `kind/spike`
- the outline gate; gate `blocking` and the advisory, optional-gate frontier lines
- LEARN rows: `learnings.yaml`, `records.learning`, the closeout's `learnings`, the `learning-log` artifact,
  `close.step_drops`
- the `decision` artifact

### Changed — rc.9.2: the PM lane by stage (red team, evaluation, resolve after promote, return)

The PM lane walks `/write-prd` (candidate 1) → `/run-readiness` (candidate-1) → `/write-prd-red` →
`/run-readiness` (candidate-2) → `/evaluate-prd` → `/write-prd` promote → `/resolve-decisions` →
`/run-readiness` (promoted) → `/write-prd` fold → the prd pull request. A major judgement of the promoted PRD
returns it to candidate 1. No backward compatibility: the old flow's text, codes and fields are gone.

- **Graph by stage.** Staged nodes (`skill@stage`, `workflow.yaml` `stage`); each stage's outcomes in
  `steps.<step>.stages`; the frontier tracks each skill@stage from the walk's papers, counts rounds per stage
  and names the stage in its Loop and Done lines. `lock_schema` 9.
- **`/write-prd-red`** (new) attacks candidate 1's load-bearing claims, by id and in their strongest form, with
  `strategy-red-team`, and writes candidate 2: a rival that differs in shape, or the no-rival record that shows
  the attacks that failed (`red_team` in candidate 2's manifest; `unanchored-attack`, `same-shape`,
  `thin-no-rival`, N from `steps.write-prd-red.red-team.no-rival-min-attacks`).
- **`/evaluate-prd`** (new) compares the passed candidates blind on E1–E5, recommends one and asks the PM the
  promote question; `docs/readiness/{id}/evaluation.md` records `promote_decision`. It never edits a candidate.
- **`/run-readiness`** judges one paper at its stage (`candidate-1`, `candidate-2`, `promoted`; `bad-stage`);
  the decision packet never holds a candidate loop. On the promoted PRD: minor (handover yes) is folded, major
  (handover no, a changed root or kill assumption) returns it; a new owner decision is asked of the PM in
  session (`promoted-packet-cycle`); it is judged only once the owner resolved (`judged-before-resolved`).
- **`/write-prd`** writes candidate 1, promotes from `promote_decision` (`promote-unasked`, outcome `promoted`,
  no forge), folds every answer into the promoted PRD (outcome `folded`, the forge baton; `answer-unfolded`,
  `owner-unfolded`, `review-unfolded`, `fold-after-major`) and returns it after a major judgement
  (`docs/prd/{id}/1.md` with `returned`; `returned-live-left`). The earlier pass's papers stay until the prd
  pull request and count for nothing (`superseded-candidate`, `superseded-evaluation`). Walk gaps: `kill-drift`,
  `bad-raised-by`, `refines` (`bad-refines`), `knock_on`; a revise reads the outline and the brief.
- **`/resolve-decisions`** runs after promote, in one sitting with the review of the promoted PRD, and records
  the answers without folding (`resolve-before-promote`); `references/decision-packet.md` § When the owner
  resolves.
- **Evals**: planted `red` and `evaluate` lanes, a control and a planted defect each.

Removed:

- From readiness: the red-team step, the rival it named, the promote question and the comparison; V6 (rival
  integrity) — the V rows are V1–V5; `recommend_action` `draft-rival`, `promote` and `owner-decides`.
- The red-team skip (`red_team_skip`, `red-team: skip`), `unred-teamed-prd`, `large_item`, `rival-max-rounds`
  and candidates beyond 2 (`n-max: 2`; no `n+1` rival drafted by `/write-prd`).
- From the promote block: `readiness_recommended` and `answers`; the `red-team` source stage (now
  `write-prd-red`).
- The frontier's `forward_papers`, `handed_on`, `pass_hands_back` and the resolve-before-gate case.
- `/resolve-decisions` applying a review answer's edit to the PRD (the fold applies it).

### Changed — rc.9.2: solution-design (the design lanes' own repo, the solution lane by stage)

A programme has exactly one `solution-design` repo, at the same pin as meta, where the design lanes run: the
impact map, the solution, the plan and ux live there; meta keeps the PRD lane. No backward compatibility: the
old flow's text, codes and fields are gone.

- **The role.** `solution-design` is a repo role with its own profile (`role_profiles`), layout and code owners
  (`/docs/impact/`, `/docs/solution/` and `/docs/ux/` → the design decider, `/docs/plan/` → the release decider);
  `.prayog/programme.json` lists it and the lanes find it there (`pm.design_repo`: `no-design-repo`,
  `design-not-cloned`). The solution, plan and ux gates run there on lane branches `{kind}/{id}-{lane}`; each
  repo's policy.json `branches.accepts` lists only the head kinds its role's gates merge. The intent decider's
  team reads solution-design and the design decider's team reads meta with `triage`.
- **The solution lane by stage**, as the PM lane: `/map-impact` (one map, the superset of both candidates) →
  `/write-solution` (candidate 1) ⇄ `/review-solution` (candidate-1) → `/write-solution-red` ⇄
  `/review-solution` (candidate-2; skipped on no-rival) → `/evaluate-solution` → `/write-solution` promote →
  `/resolve-solution` → `/review-solution` (promoted) → `/write-solution` fold → the solution pull request. A
  major judgement of the promoted solution returns it to candidate 1. It runs for every initiative, one
  service or many.
- **New skills.** `/write-solution-red` (a rival that differs in shape by repos, contracts or data owners, or a
  no-rival record; `same-shape`, `unanchored-attack`, `thin-no-rival`); `/evaluate-solution` (blind X1–X5, the
  promote question, `promote_decision`); `/resolve-solution` (after promote, by the owner in person; the sweep
  `prayog lint solution-gaps`).
- **Papers.** Candidates `docs/solution/{id}/{n}.md` and `docs/solution/{id}/evaluation.md` drop at the solution
  gate with the logs, the review and the decision packet; the live solution, the impact map, the plan and ux
  drop at closure in solution-design.
- **Closure per repo.** A gate's drops in policy.json are the papers of the repo's own role; closure runs in
  each repo that holds a paper it drops (meta: the PRD; solution-design: impact, solution, plan, ux). A stopped
  item closes where its papers are: the frontier offers the closure pull request, naming what it drops.
- **Contracts without a ledger.** A contract's version is the next after `latest_version` (the standing
  solutions and the contracts merged on the provider's integration branch); the solution gate refuses
  `contract-conflict` (another standing solution names the same interface version).
- **Ids.** Test case ids take three digits (`TCS-{nnn}`).
- **Evals.** The design base is split into `eval-meta` (PRD, catalogue, programme.json) and `eval-design` (impact
  map, solution, candidates), where the solution lanes run; planted `solution-red` and `solution-evaluate` lanes.

Removed:

- The contract ledger and its claims, `published`, `ledger-conflict` and `superseded-claim`.
- The design papers in meta: `docs/impact/`, `docs/solution/` and `docs/plan/` there, and the design skills on
  the meta profile.
- `services_gt_1` on the solution lane (the plan keeps it).
- `/write-solution --rival`, the `solution-rival` artifact (`docs/solution/{id}-rival.md`), `missing-rival`,
  rival scoring and `solution-choice` in `/review-solution` (the promote question is `/evaluate-solution`'s), and
  `/review-solution`'s forge baton (the fold hands the pull request).
- `judge_context` `key: author`.
- A closure in a repo with nothing of its role to drop.

### Changed — rc.9.2: one delivery path for every kind

Every delivery kind — initiative, enhancement, bug, chore, incident-fix, data-migration, deprecation — starts at
`/triage-item` and walks the initiative's graph: outline and PRD → solution → spec → build → closure. The kinds
share one definition (`workflow.yaml` `graph: &delivery` / `*delivery`) and are done at closure
(`kind_flows.<kind>.done_at`). Rollout and harness keep their own paths and never reach the PM lane.
`/triage-item` takes an issue link or intake text; both converge on the same intake. Lane jump — a kind naming
lanes it skips — is declared provisioned (contract `lane_jump`); nothing reads it. Item ids and the board plan
are unchanged.

Removed:
- intake grounding: the `grounding-intake` artifact, `gates.spec.upstream_else`, `/ground-prd`'s intake mode
  and its findings (`ungrounded-intake`, `unmarked-intake`, `untriaged-intake`, `unquoted-req`); the spec gate
  refuses an item with no approved PRD snapshot (`ungrounded-prd`) for every kind.
- the chore path without a work-manifest: task records as waves (board plan, close-wave, the integrate gate,
  task scope), `pm.produces_on_path`, `pm.grounding_source` and `pm.grounding_snapshot`.

### Changed — rc.9.2: zero open assumptions by build (A4: every question names what it clears)

- **`targets:`** Every question (every lane's logs and packets) names the ids it clears in its meta: an assumption
  register entry (`ASM-*`), an open question, a decision (`PDC`/`SLD`/`SDC`) or a rubric row. `prayog lint
  questions` refuses `untargeted` and `bad-target` (not one of those, or not defined in the item's papers). A
  review entry is targeted by its `from`; an intake question has none. Readiness's `unasked-open-question`,
  `unasked-kill-assumption`, `unasked-unknown`, `re-asked`, `asked-to-mismatch`, the refuted-kill reshape and
  `grouped-close` read targets, never an id mentioned in the text: mentioned is not settled.
- **`[assumed: ASM-nn]`.** A fact a recommendation rests on as assumed names its entry in the lane paper's
  register (`unregistered-assumed`); the solution and spec sweeps match by that id.
- **The PRD's status is the answered close** (`close-mismatch`, prayog lint prd): on the live PRD, and on a
  candidate for each answer it folded; an owner's packet answer replaces the provisional one, a later answer an
  earlier one.
- **The packet holds choices.** A fact closed confirmed or refuted by the role that checks it
  (`answered-by: <the asked-to role>`, `checked-by`) is that role's answer, never owed to the packet
  (`fact-in-packet`; `role-answered-choice` for any other role's answer). A fact the PM brings (`brought-by`)
  waits there as a fact, outside `packet-over-cap`.
- **One order in readiness**: the open questions and assumptions first (roots leading), then the failing rows
  no assumption or question stands behind.
- **A consistency round is not spent**: a readiness round whose only failures are lint-fixable consistency
  (`manifest-drift`, `dangling-id`, `unqualified-external-id`, `carried-words-changed`) is marked
  `consistency: true` in the ledger and not counted against the cap (`bad-consistency-round`).
- Fixtures and evals migrated by script; planted `mentioned-not-settled` and `checker-fact` cases
  (`asked_target`, `packet_lacks`).

### Added — rc.9.2: zero open assumptions by build (A3: /resolve-spec)

- `/resolve-spec`, the spec lane's last clearing point, after `/review-spec` and before the spec gate: the
  owner closes every open assumption, spike, unanswered question and `[assumed]` fact still open across the
  item, in the lane's decision packet (`spec-decisions`, `docs/spec/{id}/decisions.md`, kind
  `spec-assumption`), and reviews the spec (`gates.spec.review: papers.spec_gaps` — `open-assumption`,
  `open-spike`, `open-question`, `assumed-rests-on`; recorded in the spec's manifest `review`). The spec gate
  refuses `owner-decisions-unresolved` and `review-unresolved`.
- The work-manifest registers what is handed to spec (`assumption-unregistered`, replacing
  `assumption-unclosed` there); the gate refuses one still open.
- The forge baton on `/review-spec`'s review serves the spec pull request across `/resolve-spec`
  (a resolve step whose packet keeps no manifest).

### Changed — rc.9.2: the spec lane grounds the signed solution (A3: `/ground-solution`)

- `/ground-prd` is `/ground-solution`; `/ground-prd` is gone. The spec lane starts after the solution and
  contract lanes: the prd gate leads to `/map-impact`, the solution gate (skipped) and each contract gate to
  `/ground-solution`, and the spec gate to `/plan-build`. Per impacted repo it grounds the repo's share of the
  signed solution and impact map, and every contract the repo provides or consumes, against the repo's code;
  what the code leaves unsettled is an open entry of the grounding report's `assumptions` register, which the
  work-manifest's register must hold (`assumption-unregistered`) and `/resolve-spec` clears before the gate.
- The snapshot is the solution's: `grounding-solution` (`docs/grounding/{id}/solution.md`), `solution_source`
  (vocab `solution_via`). The signed solution, impact map, contracts and PRD are read as merged on their repos'
  integration branches (`pm.signed_text`), never a clone's working tree. `prayog lint ground` refuses
  `ungrounded-solution`, `stale-solution`, `ungrounded-contract` (a role, version or file the signed solution
  does not give the repo, or no `sha256`), `stale-contract` and `bad-register`; contract coverage comes from the
  solution, CAP and REQ coverage from the PRD on meta. An answer that changes the signed solution fails the
  step (`ground_outcome` `solution-findings`, item field `changes_solution`).
- The spec gate refuses `ungrounded-solution`, `stale-solution` and `stale-contract`, replacing
  `ungrounded-prd`, `stale-prd` and `prd-source-unchecked`; `write-spec` consumes the grounding report and the
  solution. `pm.approved_prd` and `pm.meta_clone_prd` are gone (`pm.grounded_solution`,
  `pm.design_solution`, `pm.item_prd`); `pm.other_repos` takes the impact map's repos. `lock_schema` 11.

### Changed — rc.9.2: zero open assumptions by build (A3: every gate refuses what is open)

- The solution, contract, spec and plan gates refuse `assumption-open-at-gate`: an entry of a register of
  their lane or an earlier one still open, or handed to a lane up to theirs and closed nowhere
  (`pm.open_at_gate`). The spec and plan gates read every register of the item's signed papers (PRD, impact
  map, solution, contracts — `pm.item_contracts` — and the work-manifests) and refuse `unanswered-question`:
  any question of a log they drop with no answer, a default too (accepting it records the answer).
- Spikes: every gate from the solution on refuses `open-spike` — a spike not closed while an entry it closes is
  neither closed nor handed on (`pm.open_spikes`); `blocking` no longer exempts one.
- Sweeps: `solution-gaps` adds `open-assumption`, `open-spike` and `assumed-rests-on` (an `[assumed]` fact a
  question rests on that the register does not hold). The contract gate gets a review
  (`gates.contract.review: papers.contract_gaps`, `open-assumption`, `open-question`), resolved through
  `/resolve-decisions` and recorded in the contract's manifest `review` (`review-unresolved`).

### Changed — rc.9.2: zero open assumptions by build (A2: a register in every lane)

- The impact map, solution, contract, work-manifest (the spec lane's) and plan keep an assumptions register
  (`assumptions`), in the PRD's ASM shape (`pm.register_problems`: `bad-register`, `carried-not-code`,
  `carried-backwards`, `unchecked-close`, `unsettled-fact-accepted`).
- One ledger across the item's signed papers (`pm.item_registers`, `pm.handed_to`, `pm.unclosed`): what an
  upstream register hands to a lane is closed in that lane's own register, or handed on to a later lane
  (`assumption-unclosed`). Naming an id is no longer settling it: `pm.carried_unsettled` and `carried-unsettled`
  are gone (impact, grounding, spec).
- A solution spike names the register entries it closes (`closes: [ASM-nn]`, `unlinked-spike`).

### Changed — rc.9.2: zero open assumptions by build (A1: the reference, kinds, lanes)

- `references/assumptions.md`: the register, an assumption's kind (`fact` a role can check now, `code` only the
  code shows, `bet` only real use settles), its statuses and its lifecycle; every judge and resolve skill cites it.
- Contract: `assumption_kind`; `confirm_stage` is `readiness`, a later lane, or `release`; `carry_lane` [impact,
  solution, contract, spec, plan] replaces `carry_stage`. `spike`, `promote`, `prd-gate` and `grounding` are no
  longer targets.
- PRD: only a code fact is carried (`carried-not-code`); only a bet is accepted as a risk
  (`unsettled-fact-accepted`) and only a bet waits for release (`release-not-bet`). Readiness refuses handover
  while an assumption is open and nobody checks it (`unchecked-assumption`, R8); an open code fact handed to a
  later lane with its checker is not asked again in the rounds (it replaces the spike exemption).

### Fixed — rc.9.2: ids grow past their width

Every id pattern is built from the contract's format: `{nn}` is at least two digits and grows (`REQ-100`,
`ASM-100`, `ACT-100`, `BEH-100`, `TSK-W1-100`), `{nnn}` at least three (`TCS-1000`). The hard-coded two-digit
patterns are gone (`pm.ID`, `pm.DEF_ROW`, `pm.TASK_ID`, `pm.CONTEXT_ID`, the PRD's prose references, the task
gate's branch, ADR citations and file names, the board's title trim, and every `ASM-`/`REQ-`/`SLD-`/`CTR-` pattern
in the papers' rules); `pm.id_fragment`, `pm.ANY_ID` and `pm.PRODUCT_ID` build them. Findings list ids by their
numbers (`pm.id_key`: `REQ-99` before `REQ-100`). prove_contract refuses a hand-written digit count or a registered
prefix spelled with its digits in any id pattern.

### Changed — rc.9.2: only the release team approves into main; the design decider signs integrate

- Contract `bindings.github.rulesets.roles.release.required_reviewers`: the release decider's team must approve
  every file of a pull request into the release branch; the integration and feature rulesets name no reviewers.
  The setup manifest carries it symbolically (`team`, `file_patterns`, `minimum_approvals`); the setup resolves
  the team.
- `kind_flows.<kind>.integrate_decider` is `design-decider` for every delivery kind (was the release decider).

### Added — rc.9.2: board traceability

The board is a one-way picture: only `/sync-board` writes or closes a ticket, no paper, gate or check reads it,
and no pull request carries a closing keyword. Its tree is item → repo → contract / wave → task (guide § The
board).

- Contract `board`: a `repo` ticket per impact-map repo (`{id}/{repo}`, done when that repo's integrate merges),
  a `contract` ticket per solution contract (`{id}/contract/{CTR}`, in its provider's repo, linked to its contract
  pull request), waves under their repo ticket ordered by the signed plan; fields `Lane`, `Contract`, `Order`;
  `close_reasons` (done → completed, stopped → not planned).
- `prayog board-plan` schema 3: `--programme`, `--impact`, `--solution`, `--plan`; every ticket's `fields`,
  `blocked_by` and `close_reason`; the fork lanes (solution) count on the board.
- `prayog board-links`: `prs` (the item's gate, closeout, integrate, release and closure pull requests as Project
  items, with Lane and Status) and `deps` (the plan's blocked-by as native dependencies; `ORDER-ONLY` when the
  forge refuses one, never a failure).
- `/open-pr` writes `item:`, `repo:`, `wave:`, `task:` lines and never `Closes`/`Fixes`/`Resolves`; `/build-task`
  cuts the task branch linked to its ticket (`gh issue develop`, from forge-reads.md).
- Setup: the board's `Order` field is a number; every programme repo has its issues on.
- Waves and contracts: a wave that `needs` a contract is blocked by its ticket (the wave's body carries
  `needs:`; `BODY-ONLY` when the forge refuses the cross-repo link); a contract's ticket lists its `provided by:`
  waves; board-plan's `notes` report a ref no ticket has (`unknown-ref`) and a contract nothing provides
  (`unprovided`), never invented (contract `board.tickets.contract.ref`, `wave.refs`).

### Fixed — the brief the person provides, and an ask given as text

- `references/sources.md` § The brief: the brief is the intake and any file the person points at as part of it,
  declared `brief:<name>` and cited by name and section. `/write-outline`, `/write-prd` and `/run-readiness` cite
  it; readiness's read scope now admits it (it refused the file the outline and the candidate had declared), and
  V5 allows citing it. Test: every PM step reads `brief:<name>`; a bare outside path stays `borrowed-answer`.
- `/triage-item` § An ask given as text: with a forge remote the text is filed as the intake issue on the repo
  that owns the kind (its intake form, labels; a daily kind's id takes the new issue's number) before the marker
  and stamp; without one it is the local intake. Triage never runs on an ask that lives only in chat.

### Added — planted evals for the design judges (#220)

- `evals/planted/design/base/`: a meta repo and three service repos, seeded as git repos at build so citations
  read back. `evals/planted/solution/` plants one defect per row D1–D8 for `/review-solution` (D5 also scored by
  a disagreed out); `evals/planted/contract/` plants I1–I5 for `/review-contract`. Each lane has a clean control
  the judge must pass.
- `tools/eval/planted.py` builds the design lanes (`also` edits a second file, e.g. a repo's code) and keeps the
  judge's papers lint-clean; `run_evals.py planted` runs the judge in the meta or the provider repo.

### Changed — prayog gives the artifacts and their guarantees; the team owns the toolchain (audit gaps)

Pressure-tested against programmes far from a web service (an RTOS agent on a board, firmware, a mobile app):
every rule that assumed one toolchain, one test layout or one regulation is now stated in the team's own words
and checked for structure and traceability. Domain fit is the judge's and the owner's.

- Contracts: the spec is in any machine-readable format the team uses (`bad-spec` is gone). Breaking is computed
  from the fields alone, the same on every machine (no oasdiff). A field may say `in: request|response`; a new
  required response field does not break consumers. The rollout is free text its owner answers.
- Plan: an order entry may name `after: [{repo, wave}]`, so a reader is live before the writer switches on
  (`early-enable`); a library orders by when its code is built.
- PRD: the data's destination and lawful basis (or `not-personal`), untrusted-input handling, requirement
  evidence and the acceptance proof are stated in the team's words. The closed lists `data_to`, `data_basis`,
  `input_handling`, `req_evidence` and `proof_kind` are gone.
- Build: a task proof is `{kind, expected, command or where}` — a rig, a schedule or a store review is a
  `where`. A case test lives wherever the team keeps its tests (this repo or a sibling), named with its case id.
  No test-runner parsing (`unknown-case-test`, `proof-misses-case` are gone). `failed-first: false` needs a why
  saying how it is known the test can fail.
- Removed: `tests/acceptance/{id}` and `tests/quarantine.yaml` seeding, the work manifest's `area`, the
  integrate fold (`prayog fold`, `fold-conflict`); integrate drops only `docs/spec/{id}/` and the migration plan.
  `harness-gap` asks whether the repo can run the item's acceptance tests where it keeps them.
- `/write-tests` learns the harness from the grounding report, not a fixed `tests/README.md`.
- `prayog required-checks` reads the set the ruleset requires (the setup writes each repo's resolved
  `required_checks` and `check_apps` to programme.json); a check an app posts is NOT CHECKED HERE. Its PASS
  line names the contract's guarded-path decider.
- The meta repo is the sibling holding programme.json, whatever its name: `../{meta}/` replaces `../*-meta/`
  in the read scopes, and frontier drops the `*-meta` fallback.
- The hold check reads any GitHub host (Enterprise included) under the programme's org.
- Removed declarations nothing read: `records.deployment`, `incident`, `online-signal`, `task-context`;
  `artifacts.deployment`, `incident` (and the seeded `docs/incident`); `recorded_decisions`;
  `merge_queue: optional`; `independence.not_authors` (the rule stands in the code); `defaults.max-attempts` and
  `on-exhausted` (contract and workflow.yaml). The migration plan is wired: `artifacts.migration-plan.kinds:
  [data-migration]`, `/write-spec` writes `docs/migration/{id}.md` with stated `steps`, `undo` and `check`
  (`missing-migration-plan`).
- Wording: the spec disposition `tdd-only` is `spec-only` (the spec holds the decision, whatever the method).
  Removed web- and tool-bound text: "app factory", Spectral, MADR on solution decisions (ADRs keep MADR 4.0, the
  file format prayog checks), "Use on Friday", `*-lgtm` labels and ForgeClient (neither exists), a flag or a
  route as the only example. `/write-tests` speaks of this repo's boundary, not a service's.
- PM lane: a fold may define an id it `closes` (N2); an answered `replaces` question lets a refuted kill
  assumption go forward revised (N3); `from_outline` may list merged assumptions (N4); readiness counts rounds
  per stage, each with the loop's cap (N1).

### Added — the ledger's publication and release, catalogue drift, impact amendments (#218, #219)

- #219: an api or event contract carries its machine-readable promise, with the contract's examples in it
  (`missing-spec`). How a consumer verifies against it (a mock served from the
  spec, the provider's build, any tool) is the team's verification strategy: the contract check runs nothing and
  names no tool. I3 is now judged: one example per operation and per error, each in the spec unchanged. The stub
  file, `stub_run` and `missing-stub` are gone.
- #219: the ledger records `published: {repo, commit}` on a claim once its contract gate is signed. The plan lane
  writes it from the gate's receipt (the signer never commits), and the plan gate refuses a covered provider's
  unpublished contract (`unpublished-contract`). The closure gate has a script: the item's claims move to
  `released` (`unreleased-claim`, `unpublished-release`). `latest_version` counts released rows.
- #219: `ledger-conflict` names both items' owners (from each solution's stamp).
- #218: the impact map records each row's catalogue entry fingerprint (`catalog`). The impact lint, the solution
  gate (through its walk), the contract gate and the plan gate refuse a change since (`catalog-drift`). A signed
  map changes by an amendment (`amendments: [{n, repos, why}]`, `bad-amendment`) and is re-signed at the solution
  gate (map-impact § Amend).
- Fixed: `prayog check`'s usage listed `<id>` twice.

### Added — consumer sign-off, scope beyond the PRD, a rival design (#246 D4, D9, D13)

- D4: each consumer team signs off a contract version through its fit question (decision kind `contract-fit`,
  `asked-to` the consumer repo, fits / misfits), brought back by the provider's owner in person; the contract gate
  refuses until every consumer answered fits (`unsigned-consumer`). An unread consumer is that open question
  (`unasked-consumer`), never a callout.
- D9: an in or maybe repo outside the signed PRD's `scope.repos` is the PM's `scope-change` question with its cost
  (`beyond_scope`; `beyond-scope`). Bring in: a callout the solution gate's decider sees. Cut or later changes the
  signed PRD: map-impact stops with "PRD rejected: re-triage" (outcome `failed`).
- D13: a rival design, written in a fresh context from the PRD and the impact map only (`/write-solution {id}
  --rival`, artifact `solution-rival`, dropped at the solution gate; `author`, `differs`; `same-as-solution`,
  `leaked-brief`, `borrowed-answer`). write-solution hands over only with it (`missing-rival`); review-solution
  scores it on D1–D8 and the owner chooses (decision kind `solution-choice`, `rival {q, chosen, kept}`;
  `unchosen-rival`); the rival chosen sends the work back (`findings`). references/judge-context.md covers the
  rival's author.
- Fixed: a read of this item's own `docs/solution/{id}-rival.md` (or `-review`, `-questions`) was refused as
  another item's paper (`borrowed-answer`): the shorter `{id}.md` template read it as item `{id}-rival`'s.

### Changed — the solution's one-way doors, interface and carried facts (#246 D5, D10, D11)

- D5: a contract's rollout, and a breaking contract's new version, are owner decisions: decision kinds `rollout`
  and `breaking-change` (`ask: always`); the contract names the answered question (`asked.<kind>`;
  `unasked-owner-decision`).
- D10: write-solution's `api` must be among its provider's `providesApis` in the catalog (a new interface starts
  at v1; `unknown-api`), and its version the next after the latest of that api another item holds — the ledger
  and the provider's contracts (`stale-version`).
- D11: `impact` joins `carry_stage` and `confirm_stage`: the PRD may carry a code fact to /map-impact, the first
  step that reads the code, which settles it or asks it (`carried-unsettled`). run-readiness points code facts
  there first.

### Changed — the design judges: fresh context, shared asking, read scope, owned questions (#246 D14–D17)

- D14: references/judge-context.md defines the fresh-context rule and the fixed sub-agent brief once (review-spec's
  copy now cites it). Every row judge (review-solution, review-contract, review-plan, review-wave, review-spec)
  records `judge {mode, brief, at?}` and is checked by one `pm.judge_context` (`leaked-brief`); prove_contract
  requires it of every step whose validator scores rows.
- D15: review-solution, review-contract and review-plan ask their questions (an accepted row, the escalation)
  through question-message.md § Asking and record them with `prayog ask record` in the lane's log.
- D16: every solution- and contract-lane paper declares `read` (code-access.md § Read scope): its repo and the
  clones beside it, never another item's papers, the harness or the runtimes (`borrowed-answer`;
  `pm.read_scope(…, siblings=True)`).
- D17: a contract-lane question names a contract-lane decision kind (its owner) and a lane persona as raiser
  (`unowned-question`).

### Changed — the design judges' evidence is read back (#246 D12)

- A judge's row quote must occur verbatim in one of its source papers, or the row cites the code it rests on
  (`evidence`, read back with git): `unquoted-verdict` for review-solution, review-contract, review-plan and
  review-wave.
- review-solution: an agreed out records the judge's own `searched`, run again on the repo's integration branch
  (`out-contradicted`); a disagreed out cites the code that links the repo, read back.
- review-contract: a consumer's fit or misfit citation is read back (`unverified-evidence`).
- The read-back helpers (`read_back`, `citation_problems`, `search_code`) moved from the impact lint to
  prayog/manifest (references/code-access.md).

### Added — one code-access reference (#245, #246 D18)

- references/code-access.md: the order (a code-graph tool in the session → the workspace → forge code search),
  the stop and its fix, what is never evidence, recording the source, the evidence read back whatever the tool,
  and a link text cannot settle stays a `maybe` for its owner. map-impact, write-solution, review-solution,
  write-contract, review-contract and ground-prd cite it (ground-prd's "do not require a code-graph tool" is gone).
- Every design paper (solution, contract and both reviews, as the impact map) names its `code_access`
  (`no-code-access`, one shared check).
- No forge command in a skill's text: map-impact's code search, triage-item's intake search and ground-prd's issue
  read are operations in forge-reads.md; prove_skills refuses a `gh` command outside the forge skills.

### Changed — loop caps, enforcement and escalation kinds from the contract (#247 U6–U10)

- Caps live in the contract (U6): ground-prd drops its unenforced "at most 10 questions"; review-spec,
  run-readiness and sign-gate cite `steps.<judge>.loop` and references/escalation.md for the way out instead of
  restating it. prove_skills refuses a restated cap (`max-rounds`, "at most N questions", "plus one extension").
- Every declared loop is enforced (U7): plan_review and wave_review call `pm.judge_loop` (lost-history,
  dropped-finding, unescalated-exhaustion; accept → pass, upstream → failed, stop → failed). review-plan and
  review-wave gain the owner's-choice Outcome rows and a loop check; upstream there is a stop naming the signed
  paper that holds the cause. The integrate lane gains its question log, contract artifact `wave-questions`
  (`docs/spec/{id}/closeout/questions/W{wave}.md`, dropped at the integrate gate), produced by review-wave: the
  wave escalation and the rows its owner accepts had nowhere to be recorded. escalation.md lists all six loops.
  prove_contract: a step with a `loop` has a skill that cites escalation.md and `steps.<s>.loop`, a validator
  that enforces it, and a row in escalation.md.
- Escalation kinds from the contract (U8): question-message.md and stop.md say "every `decision_kinds` kind with
  `escalation: true`" instead of a list that named five of ten; prove_skills refuses a hand list.
- Stale references (U9, U10): prompt-architecture.md cites § Asking and § End and lists decision-packet.md;
  manifest-core.md drops its lanes table (four lanes missing) for the contract's `lanes`.

### Changed — every run ends by citing next-step.md § End (#247 U2, U3)

- The End of run sections (12) and the rc.9 skills' ending sentences (8) are one line citing
  references/next-step.md § End, plus only what is the skill's own (resolve-decisions' resolved counts,
  review-change's check). The paraphrases had dropped the `NOT CHECKED HERE` lines and the no-forge-block rule.
- sign-gate, setup-required-checks, check-stale, triage-item, review-learnings gain an End of run;
  correct-course cites it.
- prove_skills: every skill outside forge/ cites § End and never restates it.

### Changed — asking cited, not copied (#247 U1, U4)

- The asking turn is defined once, in references/question-message.md § Asking. Twelve skills (write-outline,
  run-readiness, resolve-decisions, map-impact, write-solution, write-contract, ground-prd, write-spec, review-spec,
  plan-build, triage-item, build-task) replace their copy of it, and their `### Question message` subsections, with
  the citation plus what is theirs: the log, the kinds, the meta fields, the body's own lines. The copies had
  drifted (none carried the governed-session rule).
- correct-course, setup-required-checks and open-pr (its authorization question) ask through § Asking.
- prove_skills: the guards that required the copied phrases are reversed — a skill that asks cites § Asking and
  never carries the procedure's phrases — and the asking guards run over every skill this repo writes, not only
  the workflow's.

### Changed — `produces` declared once (#247 U11)

- A step's artifacts are declared only on the contract step (`steps.<s>.produces`); workflow.yaml's kind graphs
  carry none (prove_contract refuses one). The lock's `skills.<s>.produces` and `pm.produces_on_path` derive from
  the steps; kind graphs lose `produces` (lock_schema 6).
- Reconciled the drift: triage-item produces `intake-local`, write-spec also `migration-plan` (data-migration's);
  review-spec (`spec-review`), review-ux (`ux-review`) and sign-gate (`decision`) now appear in the lock's skills.

### Removed — revise-live: a later lane rejects a signed PRD (#248 D/E)

- A signed PRD is never rewritten. `/write-prd` has no revise-live mode, reads no service repo, and a PRD
  decision can no longer come from `grounding` or `spec-review` (`manifest.source_stages`; lock_schema 5).
- The lanes that found the PRD wrong now reject it: `/ground-prd` (an answered `changes_prd: true` item:
  `prd-findings` → `failed`), `/review-spec` (S10 FAIL, or the owner's upstream at the cap: `stop`; the
  `back-to-pm` action and `product` outcome are gone) and `/review-solution` (the owner's upstream: `failed`;
  the `product` outcome is gone). Each stops with "PRD rejected: re-triage" (references/stop.md, mentioning the
  prd gate's decider team); the PM re-triages the item as the next revision of its id.
- prove_contract: no step outside the pm lane routes into it. prove_skills: the three lanes name the stop reason;
  no skill or reference names a live revision.
- The prd gate lets another live PRD's touch on a revision's predecessor carry over (`cites-superseded-prd`
  still refuses a cross-initiative supersede; its fix is that PRD's re-triage).
- references/escalation.md: `upstream` into the PRD is the rejection; at the circuit breaker a design lane's
  cut is out of the item (the PM triages it as a new item).

### Added — a revision restarts its item (#248 C)

- A revision's PRD supersedes the item before it (`unsuperseded-revision`). Every paper of the items it supersedes
  (its base id and lower revisions) drops at its PRD gate in the meta repo and its spec gate in each service repo
  (`item_id.superseded_drop_at`, checked to name gates); their ledger claims are released at its solution gate
  (`superseded-claim`) and never count as a `ledger-conflict`. A cross-item `supersedes` (one initiative's PRD
  replacing another's) is unchanged: it drops the other PRD only.

### Added — revision ids (#248 B)

- `item_id.revision` (`-{rrr}`): every kind's id format may end with a three-digit revision. A PRD a later lane
  rejected is re-triaged as the next revision of its id (`INIT-XXX-010` → `INIT-XXX-010-001`); a revision keeps
  its base id's number, so the next new id skips it. references/ids.md § Revisions.
- `prayog ids propose --revision-of <id>`; `pm.next_revision`, `pm.revision_base`.
- The evaluator reads the revision from policy.json (`item_id_revision`, rendered by the setup).
- /triage-item § Re-triage: a rejected PRD.

### Fixed — an item id is matched exactly (#248 A)

- `pm.names_item`: an id names an item as a whole token, never as the start of a longer id (`INIT-TST-010` is not
  `INIT-TST-010-001`). The frontier's uncommitted papers and the merged pull requests (`prayog/facts/pr.py`) use
  it; they matched the id as a substring.
- The branch readers (`kind_from_branch`, the check's `--task` / `--wave` from the branch) read only the item's
  own branches (`item_from_branch`): the old id read `…/INIT-TST-010-001` as task `001` of `INIT-TST-010`.

### Added — the owner decides at the design gates (#246 D3)

- The solution and contract lanes adopt the decision packet: review-solution writes
  `docs/solution/{id}-decisions.md`, review-contract `docs/contracts/{id}/{contract}-decisions.md`, with every
  owner decision of the lane answered for the owner (`acting`, `policy`); the owner resolves it with
  /resolve-decisions; the author folds a changed answer (`folded`); the gates refuse until it is resolved
  (`owner-decisions-unresolved`). One reference for both lanes: references/decision-packet.md.
- The judges refuse `pass` with an owner decision answered for the owner left out of the packet
  (`owner-decisions-unpacked`), and send an owner's changed answer the author has not folded back (`findings`).
- `owner_unresolved` is shared (`pm.owner_unresolved`), scoped to one contract where a lane has one paper per
  contract.

### Fixed

- A path is its most specific artifact: `docs/solution/{id}-review.md` was read as the solution (`{id}` matched
  `<id>-review`), so a paper's producing lane and a packet's own rules could be the wrong ones.

### Fixed — the design lanes pause and their gates hold (#246 D1, D2)

- write-solution and write-contract pause on an unanswered question with `needs-input` (back to themselves on
  the next run), which their Outcome tables already wrote: the workflow declared `findings` instead, so a paused
  write-solution failed its handoff (`bad-handoff`). `lock_schema` 4 (the authors' `findings` outcome is gone).
- tools/prove_skills.py checks every skill's Outcome table against the outcomes the workflow declares for it,
  both ways.
- The solution gate refuses an open blocking question in every question log it drops (impact and solution); the
  contract gate in the contract's own log. Both read the logs from the contract (`drop-at`), as the plan gate now
  does.

## [3.0.0-rc.9.1] — 2026-12-18

Lane release: prayog-skills owns the rules and releases on its own (#234). Set up with any setup supporting
`sdd-delivery/v3`, lock schema 3 and manifest schema 1. The PM-lane agent evals on the `.prayog/` layout (#240)
run with rc.9.2.

### Added — the manual steps in the manifest (the first setup on real GitHub)

- `manual_steps`: what the setup cannot do — the org secret the policy checks read the teams with, and people in
  the decider teams — each with its fix, so the setup names and checks them instead of a programme looking set up
  while every policy check fails.
- `change_request`: the setup lands content on an existing repo through a `harness/{id}` pull request, one id per
  repo, so the branch checks accept it and the harness gate signs it (it opened `setup/prayog-<ref>`, which no
  branch role accepts).

### Fixed — the rc.9.1 audit

- CI runs the tests with pytest: without it, prove.sh fell back to unittest, which skips the hook that keeps team
  reads offline (tests/conftest.py), so the gate tests read real teams and failed. prove.sh now needs pytest.
- `prayog delivery` refuses a catalogue entry for a repo `.prayog/programme.json` does not list, once the setup
  has written it (#239).
- docs/setup-interface.md says how `skills` are mounted: the pin as a submodule, committed relative links (#238).

### Changed — the developer's clone

- The skill links are committed by the setup: `git clone --recurse-submodules` has them, with no setup tool and no
  token. The guide names `submodule.recurse` (a pull that moves the pin) and, on Windows, `core.symlinks`.

### Fixed

- A missing policy token is logged as its refusal and fix, not a traceback; an unexpected exception keeps its
  traceback.

### Fixed — rc.9 follow-ups (#214)

- The review's `moot-assumption` matches by ASM id, never shared words: a dropped item names it, it is the
  unchosen rival's bet, or another candidate's kill assumption the chosen PRD does not hold (walk 5 D3).
- An empty stamp field is refused on every paper (`bad-stamp`); `prayog ask` stamps `repo` from the programme
  when the checkout has no origin (walk 5 M2).
- Readiness: message wording is a two-way door, never an owner question alone; a message that presumes a
  surface the PRD lacks is scope (`scope-grew`), not wording (walk 5 R6, R7).
- `/correct-course` is in the guide; `tests/fixtures/correct-course/routes.json` walks every route (#196).
- `tests/test_tooling_gaps.py` traces each readiness tooling gap of #207 item 4 to its resolution and test.

### Changed — releases name schemas, never a setup release (#212)

- `tools/release.py prepare` keeps a VERSION already set on the base (no empty commit); `rc.N.M` lane releases
  order between rc.N and rc.N+1.
- Release notes say "set up with any setup supporting `sdd-delivery/v3`, lock schema N, manifest schema M"; notes
  that pair the release with a setup release are refused. README and docs say "the setup".
- `tools/prove_setup_files.py` also refuses a setup tool by name in what prayog ships.

### Added — the repo lifecycle in the lanes (#241)

- No new work lands in an archived repo, and an external repo is a reference only: the chosen outline shape, the
  impact map's in and maybe rows and the plan refuse them (`archived-repo`, `external-repo`). A repo the setup has
  not created yet may be named.
- Build in such a repo waits on the setup: the frontier's `waiting-on-setup` names the repo, its role, stack and
  owner team, and clears once the repo is live and cloned.
- A paper a newer prayog wrote (stamp `skill-version` or `contract-version` past this pin) is refused
  (`newer-paper`), naming the fix: raise the repo's pin. `pm.version_key` orders rc.N < rc.N.M < rc.N+1 < final.

### Changed — lanes read `.prayog/programme.json` (#240)

- The PM lane's service repos (outline budget C10 and `shapes[].repos`, map-impact coverage), the frontier's
  meta repo, service repos and integration branch, `role_branch`, `ground-prd`'s `programme_repos` and
  `sync-board`'s board come from the meta repo's `.prayog/programme.json` (planned and live repos; archived and
  external take no work). The read scopes add it beside the catalogue, which keeps the APIs.
- The ux lane switch is the contract governance key `ux_lane` (delivery file); the condition
  `catalog.services_gt_1` is `programme.services_gt_1`: `lock_schema` 3.
- `prayog required-checks --meta DIR` and `prayog ids --meta DIR` read the delivery file and programme.json
  (`--governance` and `--branch` are gone: the branch names are programme.json's).
- The renderer refuses a stack skill the pin does not carry; community skills are opted into per stack in the
  delivery file (`docs/community-skills.md`).
- `tools/prove_setup_files.py`: no script, skill or doc reads a setup configuration file.

### Added — the setup renderer (#238)

- `prayog render-setup --facts F --meta M --repo R` (`prayog/setup/`): the setup facts, the delivery file and the
  catalogue → one repo's manifest (`docs/setup-interface.md`): its files (policy.json, evaluator, workflows,
  CODEOWNERS, issue forms, PR template, profile, and `.prayog/programme.json` in the meta repo), folders, skills,
  protected branches, labels, board and the GitHub rulesets and event policies with symbolic ids. The setup
  applies it and renders nothing itself. Parity with the setup's former renderers checked on the example.
- `profiles/generic.yaml`: what a repo mounts when its stack has no profile (the renderer warns).

### Changed — the code host's needs are a binding (#239)

- The contract's `github:` section is `bindings.github` (labels, code owners, rulesets, policy checks, the
  evaluator, workflows, provenance, decider source, policy.json); another host gets its own binding beside it.
  The lock carries `bindings.github` instead of those top-level keys: `lock_schema` 2. Readers go through
  `pm.binding()`.
- **The delivery file and the service catalogue** (`docs/delivery-file.md`, examples in `docs/examples/.prayog/`):
  `delivery-<org>.yaml` holds the decider team per role, the contract's governance keys (programme scope at the
  top, repo scope under `repos.<name>`) and extra skills per stack; `service-catalog-<org>.yaml` holds owner,
  type and the APIs and dependencies of each repo, never stack, teams or status. `prayog/delivery.py` checks both
  against the pin (a key the pin does not know is a warning); `prayog delivery [META_DIR]` runs it.
- Skills, references, rules and the contract name "the setup", never a setup tool: a guarded harness, a
  missing policy.json and the board binding say what to apply, not which tool (`preflight: setup`,
  `set_by: setup`).

### Changed — the lock declares what it is (#213)

- The lock carries `contract`, `lock_schema` and `manifest_schema` (declared in the contract), so a reader is
  compatible by version, never by tag. Adding a key, field or list member keeps `lock_schema`; renaming or
  removing one needs a bump: `tools/gen_contract_lock.py` refuses otherwise, against the last shape in
  `tools/lock-shape.json`.

### Changed — the programme's files live in `.prayog/`, guarded in every repo

- The meta repo's `config/` (harness, governance, service catalog) is now `.prayog/`; every read, skill and
  fixture follows. A repo's own `config/` is its own again: nothing of prayog's lives there.
- `task_gates.guarded_paths` guards `.prayog/` in every repo, beside `.github/`; a guarded path takes no
  `roles` (prove_contract refuses one).

### Changed — one entry point, the product apart from the repo's tooling

- **`bin/prayog <command>`** replaces the 50-odd `scripts/*.py`: `check`, `frontier`, `ids`, `stamp`, `ask`,
  `claim`, `attest`, `send-back`, `receipt`, `board-plan`, `fold`, `required-checks`, `policy`; a paper's
  rules run as `prayog lint <paper>` and a gate's refusals as `prayog gate <gate>`. Every skill, reference and
  doc names the command; `prayog help` lists them.
- **The contract names rule modules, not files**: `validator: papers.<paper>`, `script: gates.<gate>`,
  `review: papers.<paper>` (`prayog/rules/papers/`, `prayog/rules/gates/`). The walk record names each check
  the same way.
- **`prayog/` is the product, `tools/` is this repo's own** (proofs, `prove.sh`, lock generator, release, the
  eval runner). Layout: [docs/architecture.md](docs/architecture.md).

### Changed — shared code without copies

- **`prayog/manifest.py` (2,400 lines) is the package `prayog/manifest/`**: one module per concern (the
  contract, paper text, ids, read scope, the repo, forge reads, shared checks, loops, judges, grounding,
  send-back, sources). Callers still use the one namespace `pm`.
- **One runner per rule kind:** `prayog lint` and `prayog gate` run a rule module through the shared runner
  unless it has its own flags; 25 copy-pasted `main`s are gone. The four row judges share their ending
  (`pm.judge_close`).

### Changed — `prayog walk` is `prayog check <gate> --record`

- `prayog check <gate>` already checks every step of the walk to the gate; `/sign-gate` ran `prayog walk` as
  well, so every check ran twice. `prayog walk` is gone: `prayog check <gate> <id> --record` adds the walk
  record (phase, questions and rounds, candidates, the promote decision, the review loop, where the lane
  stands) from the same run, in text and `--json` (`record`). The eval harness reads it.

### Added — session modes: attended and governed

- **A run is attended or governed, declared by `PRAYOG_GOVERNOR`** ([docs/governor.md](docs/governor.md)).
  A governor sets `PRAYOG_ON_BEHALF_OF` (the person accountable for the run: the stamp's `on-behalf-of`) and
  `PRAYOG_MODEL`; `prayog stamp` takes them, and refuses a governed run that lacks either.
- **`prayog session`** prints the mode, the person, the stamp and whether the session reads the forge.
- **One forge seam** (`prayog/facts/forge.py`): every `gh` call goes through it. A governed run reads the
  forge only with `PRAYOG_FORGE=gh`; otherwise gh never runs.
- **What a session cannot read is `NOT CHECKED HERE`, never a pass.** The hold label (`prayog check`,
  `prayog lint task plan`) and whether the pull request is open (`frontier`, the grounding's next step) used to
  read as "not held" / "none open" when gh failed; they now say they were not checked. `prayog receipt` with no
  forge and no `--pr-json` prints `UNCHECKED` and exits 4.
- **A governed question is recorded open and the run pauses** (`prayog ask record --open`); the governor
  routes it and re-runs the step. Every skill learns its mode at the start of a run (`references/next-step.md`).

### Changed — one rule set: the local commands judge as CI does

- **`attest`, `receipt` and `gate task` call `prayog/rules/policy.py`**, the rules the CI checks run, through
  `prayog/facts/pr.py` and `prayog/facts/repo.py`; their own copies of the signer, independence, digest and
  review rules are gone. Where the copies had drifted, the local answer now matches CI:
  - a bot `agents` does not list never signs (the copies let it sign as a person);
  - an author's attestation counts only where `gate_self_sign` is on **and** it says `self-signed: true`;
  - `attest` prints the fenced ```` ```yaml ```` block `records.attestation.format` requires;
  - a signer typed in another case is matched to the login `policy.json` and the team spell.
- **`policy.json` carries the merge rule** (`merge_commits`, `merge_exempt_committers`, `merge_exempt_requires`,
  from the lock's `independence`), so a GitHub merge is judged the same everywhere.
- **A team a command cannot read is `NOT CHECKED HERE`**, not a refusal: the command judges everything else and
  CI reads the team. A declared agent signer reads no team at all.

### Changed — prayog-skills owns enforcement (#210)

- **The policy checks live here.** `prayog/rules/policy.py` (the rules) and `prayog/ci/github.py` (the GitHub
  adapter the workflows run, `prayog policy`) moved from launchpad with their tests. The contract names the files
  the setup copies (`bindings.github.evaluator`: under `.github/prayog/` with the package layout kept, run as
  `PYTHONPATH=.github/prayog python3 -m prayog.ci.github <mode>`), and the lock carries their text, so the setup
  copies the code of the commit whose contract it renders and keeps no copy of its own. The rules name no forge API, so another code host is another adapter. What the checks enforce:
  [docs/policy-checks.md](docs/policy-checks.md).
- **Decider teams are read live and fail closed.** `policy.json` (schema 2) names teams, never people
  (`decider_source: read: live`, `token_secret`). A missing token, or one that cannot read a team, fails every
  check and names the secret. `prayog attest`, `prayog receipt` and `prayog gate task` read the same teams through `gh`
  (`prayog/facts/teams.py`); `gate task` refuses when it cannot, `attest` and `receipt` say `NOT CHECKED HERE`.
- **No agent signs through a team.** A bot `agents` does not list never verifies, reviews or signs; a listed agent
  signs only where `autonomy.sign` lets it, whatever team it sits in.
- **CODEOWNERS routes reviews only.** The `code-owner` task gate level and `policy.json` `owners` are gone; a
  `policy.json` still on that level is refused.
- **`.prayog/` is guarded in every repo** (`task_gates.guarded_paths`; a guarded path takes no `roles`): a change
  to the programme's files needs the release decider's approval at every level.

## [3.0.0-rc.9] — 2026-12-15

Pre-release for v3 programmes only (sdd-delivery/v3). Programmes on v2 stay on
v0.5.x. Paired with launchpad v0.5.40-rc.9; needs `channel: pre-release`.
`main` and the Latest release are unchanged.

rc.9 adds the solution, contract and plan lanes (many repos, coordinated), the graph v2
engine, the frontier and NEXT box, session stamps, and the PM lane's quality bar,
proven in agent and human walks of a playground programme.

### Fixed — PRD quality from walks 5a–5c

- **Each identity field has one purpose (walk 5c).** `on-behalf-of` is only the stamp's person, whose session an
  agent works in. The role an owner answers for is now `declared-by` on the answer and `declared_by` in a review
  entry (was `on-behalf-of` / `on_behalf_of`), the same name the PRD already uses. Who checks a fact is the
  assumption's `confirm_by.who`; a question's `asked-to` is its copy, and `asked-to-mismatch` (readiness_lint)
  refuses another name. The owner who will bring an answer later answers in person (`answered-by: owner`) with the
  close `open`; it waits in the decision packet like an acting answer, and `acting` again means only someone
  standing in for the owner.
- **A readiness round asks up to 15 questions (was 10; walk 5c, E1).** A first round of a real PRD (12 open
  questions and 13 assumptions in walk 5c) hit the 10-question cap and spent the loop's one extension in round 1.
  `nodes.run-readiness.loop.max-questions` is 15 for now; the escalation at the cap is unchanged.
- **An accepted risk is a bet only real use settles (walk 5c, G1b).** Readiness offered "accepted risk, the log is
  read before the PRD gate" for the operations lead's desk log, which is a checkable fact relabelled as a risk.
  `checkable-accepted` refuses it twice: `questions_lint` on record, when a question `asked-to:` someone offers an
  accepted-risk close; and `prd_lint` on the paper, unless the assumption names `confirm_by.stage: release` (new
  `confirm_stage`) and `shown_false_by`. The PM brings a checkable fact's answer, or the question waits `open` in the
  decision packet for `/resolve-decisions`.
  `question-message.md` no longer calls accepted-risk "the last option" for a checkable fact. The planted eval
  `checkable-fact-as-risk` is now a lint test.
- **The PM brings every outside party's answer; nothing is carried "as a planned check before signing" (walk 5b,
  G1).** `carried-to-outside-party` (prd_lint) refuses a carried assumption whose `confirm_by.who` is not a
  delivery role (the core roles but the PM's own). Legal's, security's or operations' answer is declared on their
  behalf (`evidence: declared`, `declared_by`). When the PM does not have it yet in readiness, the recommended
  close is recorded `acting`, waits in the decision packet, and the PM brings it at `/resolve-decisions`;
  promote waits (`owner-decides`).
- **A refuted kill assumption with its replacement decided revises instead of reshaping (walk 5b, R4).** A
  `scope-change` or `shape` answer carrying `replaces: ASM-nn` decides the new shape inside the same job in the
  round, so `/run-readiness` sends the candidate to `/write-prd` revise, not back to `/write-outline`. Without one,
  refuted still reshapes. `bad-replaces` refuses a `budget` answer that replaces, and a `replaces` naming an
  assumption that is not a refuted kill assumption.
- **A reshape records each readiness answer once (walk 5b, R15).** `/write-outline` on a reshape reads this item's
  `docs/readiness/{id}/questions.md` and carries each answered question with `carried_from: "readiness Q<n>"`;
  `/write-prd` copies it onto the decision, and `/run-readiness` counts the answer as recorded instead of sending the
  candidate back to record it again. `bad-carried-from` refuses one that names no answered readiness question.
- **Programme YAML with an apostrophe reads without PyYAML.** The stdlib reader (`miniyaml`) opened a quote at any
  `'`, so a one-line catalogue entry like `description: Rides API; a ride's lifecycle` crashed the next-steps
  script (seen on develop once the PRD papers are there, in a Python without PyYAML). A quote now opens only where a
  scalar starts; `''` and `\"` escapes stay inside their quotes, and a flow-map entry with no `:` is a key with a
  null value, as in YAML. The reader matches PyYAML on every programme YAML file in the lab.
- **Folds are checked against the candidate promote copies.** When the PM promotes an earlier candidate (over a
  refused rival, or over a rival that also passed), readiness checks each fold's targets, and which answers still
  need a fold, against that candidate instead of the latest one. Walk 5b's judge had to drop six targets and mislabel
  two new ids to pass.
- **An open question answered in place keeps its place in the round.** `ask.py` keeps the open entry's `i of k`
  instead of renumbering it, which used to refuse an answer given while later entries were still open (walk 5b).
- **A refused rival is closed, not revised; the red team is still never skipped.** When the red team's rival
  is judged and fails while an earlier candidate passed, readiness asks the promote question with "revise the
  rival" as an option. Choosing the earlier candidate promotes it as it is; the owner's later answers fold at
  promote, as any fold does. The refusal is recorded in the owner's words (`promote_decision.rival {n, why}`,
  `rival-refusal-unrecorded`), and promote copies it onto the live PRD (`promote-mismatch`). Promote still
  needs a judged rival or the owner's skip (`unred-teamed-prd`, `missing-candidate`, `rival-required`).
  Walk 5 had to rewrite the refused rival into the earlier candidate's shape, which cost its last round.
- **A gate review's `edit` column survives `ask.py`.** `ask.py` reads the chat options table by its header row,
  so a review question's `Edit` column is persisted as an `edit` column in the packet instead of being folded
  into cons. Before, no review written by the packet's only writer could pass `bad-review-entry`, and no PRD
  reached its gate (walk 5).
- **Next steps name every step to a signed gate, and the gate check leaves signing to `/sign-gate`.**
  Before a gate an `open_pr` action leads to, the next steps show `/open-pr <id>` (a ready pull request from
  the gate's head branch into its base) until one is open — a repo with no remote has none — and the gate
  waits for it; the gate is then `/sign-gate <gate> <id>`, signed by its decider team. For the prd gate the
  pull request opens after the owner's review. A plain `check.py <gate>` prints its facts (PASS, refusals,
  `drop:` paths) and no signing procedure — `/sign-gate` § Drop, then sign owns it; the `--ref` re-check at
  the drop's head still prints where to sign. "Pending in the lane" comes from the contract: the lane's
  steps through its gate, with promote, the gate's review and the pull request. Any uncommitted paper of
  the item is "Commit first", named by the step that wrote it (a packet left untracked after
  `/resolve-decisions` included). The loop line stays until the author hands the paper on (a pass that drafts
  the rival is still the loop), and "Done" keeps the pair with its rounds so far. A judge runs "in a new chat
  or a sub-agent given only the files". Reasons read as whole words with the rule code and count in brackets,
  never cut mid-word. The advisory outline gate is offered only right after the outline. Every skill's end of
  run says one line (never a paragraph), then the next steps verbatim.
- **The ux lane opens its own pull request.** `review-ux` passes to `ux-pr-action` (open_pr, `ux/revised`),
  which leads to the ux gate, as every other lane gate; the lane's review is the artifact `ux-review`
  (`docs/ux/{id}/review.md`, dropped at the ux gate). Provisioned, like the rest of the ux lane.
- **Next steps are told from the lane of the next step.** The header names the lane; a loop line shows only
  while the loop is live (`/write-prd ↔ /run-readiness, round N of cap`); "Commit first" names the step that
  changed the papers (the owner's answers in the packet: `/resolve-decisions`) and every uncommitted paper;
  "Pending in the <lane> lane" lists the lane's steps through its gate; "Done in the <lane> lane" lists what is
  done there, a finished loop as one pair with its rounds, and the owner's review once the PRD records it. When a
  lane has just opened, one line closes the lane before it. The "Waiting: N more steps" count is gone (`--full`
  still lists every waiting step), and an advisory gate whose paper was dropped is no longer offered.
- **A one-person team may sign its own gate, when the programme says so.** Governance `gate_self_sign` (off by
  default) lets a gate's decider sign papers they authored; `attest.py` writes `self-signed: true` on the
  attestation and the receipt accepts it. Launchpad must write the key into policy.json.
- **The owner reviews the promoted PRD before the prd gate (gap closure).** After promote, the next step is
  `/resolve-decisions`, a human skill the owner runs in person, every time. `prd_review.py` sweeps the live PRD:
  a con of the chosen promote option the PRD does not carry (`unowned-con`), a promote reason that is an option
  letter (`reason-not-given`), a rival's bet that is not an assumption (`rival-bet-missing`), a closed assumption
  about an item the shape dropped (`moot-assumption`), whether the guardrail fits the shape (`guardrail-fit`),
  and the gate refusals later lanes rely on. Each is an ask-format entry in the decision packet with an edit per
  option; the skill applies the answered edits to the PRD (never a root) and records the review in the PRD's
  manifest (`review`), so the record outlives the drop. The prd gate refuses without it (`review-unresolved`);
  the packet check refuses a gap never asked (`unreviewed-gap`), an option with no edit (`bad-review-entry`) and
  a resolved review the PRD does not record (`review-unrecorded`). The owner may answer on a role's behalf
  (`on-behalf-of`); a declared fact is evidence (`evidence: declared`, `declared_by`); `legal` joins the
  optional roles; a role the registry lacks is a warning (`unknown-role`), never a refusal. A planted eval
  (`evals/planted/review`) scores the review from its packet.
- **A rival carries what is settled; readiness never asks it twice.** A rival does the same job: `/write-prd`
  carries every assumption an earlier candidate closed and every readiness decision (`q`), and names in `reopens`
  `[{ref, why}]` — by id (`ASM-nn`, `PDC-nn`), never a question label — only what its shape changes and replaces —
  dropping an item never reopens the decision on the rest (`uncarried-answer`, `bad-reopen`). `/run-readiness` asks a rival only what it
  reopens and what its shape newly raises (`re-asked`).
- **Next steps follow readiness's recommendation when it passes.** A lone ready candidate recommends the red
  team's rival: the next step is `/write-prd` drafting candidate n (with the rival's shape), never promote; once
  candidate n exists, readiness judges it.
- **A local programme commits on the work branch too.** `/commit-workspace` with no remote commits on the bound
  head, the work branch `{kind}/{id}` (created from the integration branch when missing), never on the integration
  branch; `check.py` warns `on-integration` when a walk paper is written there, and the commit line names the
  work branch.
- **A local programme has a designed intake.** When the repo has no forge remote, `/triage-item` writes the
  intake issue as a file — contract `intake-local`, `docs/intake/{id}.md`: title, labels, body with the board
  marker, and the triage stamp — checked by `intake_lint.py` (`has-remote`, `unmarked-intake`,
  `unlabelled-intake`, …); every kind's triage step produces it, so `/commit-workspace` commits it and the walk
  reads the item's kind from it. `/sync-board` is a no-op there; `/ground-prd` grounds a daily kind on it
  (`intake_source {local}`). Nothing changes on a forge.
- **A close needs a check, and the PRD is not its own evidence.** A confirmed or refuted assumption has
  `evidence: observed` (`unevidenced-close`), and an answer that cites only the candidate itself in `checked-by:`
  is refused (`unchecked-close`) — deciding without a check is overridden. `/write-prd` self-checks that each
  negative path names a requirement with that path's trigger; readiness reasons never cite answers awaiting a fold.
- **Readiness brings the PRD to clarity.** Every round asks every open assumption up to its question cap
  (`unasked-unknown`): kill assumptions first, then those a decision rests on, then the rest (low-stakes ones in one
  question). A confirmed or refuted close names who checked it and the source (`checked-by:`, `unchecked-close`);
  deciding without a check is overridden or accepted-risk. A fact only the code settles is carried to grounding
  (tech lead), where `/ground-prd` checks it; `/write-prd` names that checker when it drafts.
- **Assumptions by when their truth can be known.** A fact knowable now is checked by whoever can check it; a
  feasibility fact a later lane checks may be **`carried`** (a new status: `confirm_by.stage` in `carry_stage` —
  spike, grounding, spec — with `who`, `if_false` and a callout; `carried-without-plan`), and `/ground-prd` and
  `/write-spec` must settle what was carried to them (`carried-unsettled`); a market bet is `accepted-risk` tied to
  the kill threshold; low-stakes ones are accepted together before promote.
- **Readiness asks kill assumptions in the round, not at promote** (`unasked-kill-assumption`, R8). An open
  assumption that kills the shape is asked with the blocking open questions; an answer that refutes it reshapes at
  once, a confirmed or accepted one is a fold (`closes: [ASM-nn]`). A fact the code, catalogue or a contract can
  settle is asked of whoever can check it. One a spike confirms keeps its planned check; non-kill assumptions are
  still closed before promote.
- **Readiness closes plain answers in the round; only reshaping answers loop.** An answer to a root kind
  (`decision_packet.roots`: scope-change, budget, shape) still sends the candidate back to `/write-prd` revise.
  Every other answer is a **fold** in the report (`folds`: question, option, exact change, target ids, new ids,
  open questions closed); its rows are scored as settled and the candidate moves on (rival or promote). The
  recap sentence after each answer is the fold, so the person sees the change as they answer. The judge's own
  check refuses a bad or missing fold in the same run (`bad-fold`, `fold-missing`); promote applies the folds as
  recorded and `prd_lint` refuses a live PRD that did not (`fold-unapplied`, back to the author).
- **Readiness asks the PM's blocking open questions in the round** (`unasked-open-question`, R9). A row never
  passes on a blocking open question's default, and the question is not left for promote: an owner answer settles
  it, an `acting` answer goes to the decision packet. Only non-blocking defaults wait for the promote question.
- **`message-link` in prd_lint:** a message that requirement rows show must name one of them. A stale link left by
  a revision that split or renumbered requirements is caught by the author's own check, not by a judge round.
- **Next steps are plain, informative lines, not a box.** A person and an agent read the same output in any
  runtime: where a review loop stands (round of cap, decision packet status); "Commit first" for a written step
  whose check passed (it is finished, never re-listed as the step to run); the next step as an exact command with
  the item id, the repo, who runs it, and why (a revise names what the last round found); optional (advisory) gates
  after the required step; what waits behind; what is done. `/commit-workspace` reports "committed locally" when
  the repo has no remote (never "published") and ends with the item's next steps.
- **R12 is "whole product considered", not "add surface".** The row used to PASS only with a journey, actor,
  negative or adjacent surface the brief and outline never named. Together with R18 (discovered surface is never
  absorbed), that forced a scope question on every full candidate and rewarded invention. Now each surface the
  shape plainly meets (its actors, negative paths, neighbouring products, and what exists when it lands) is
  covered, out (Won't or Later, with why) or discovered; new surface is R18's, never an R12 pass. `/write-prd`
  says to consider the whole product, not add to it. Planted eval `surface-silent` (R12); the planted base now
  says what happens to requests already in the desk inbox.
- **PM support skill `strategy-red-team`** (curated wrapper of phuryn/pm-skills v2.3.0, MIT; `lanes.pm.support`).
  `/run-readiness` runs it at the red-team step when the programme mounts it, by name, never by path. The
  grilling compose path and the vshrinath/virtual-product-factory reference are removed (no LICENSE file at the
  pin). `prove_community.py` refuses a lane support skill that is not an active registry entry.
- Borrowed ideas, credited: the red team attacks the strongest form of each claim and says what holds, ranked by
  impact × likelihood × cheapness to test (phuryn/pm-skills `strategy-red-team`, MIT); the decision packet ranks
  by impact × uncertainty after its roots (github/spec-kit `clarify`, MIT); look a fact up before asking, only
  decisions go to a person (mattpocock/skills `grilling`, MIT).

### Fixed — one way to ask, one stamp, the PM lane for initiatives only (rc.9)

- **The documented question parses (#185).** `references/question-message.md`
  § Body is the only example of a question. Its template lines hold nothing
  except the template, so the filled body records through `ask.py record`
  (`tests/test_ask.py`). A skill's log block is labelled as what `ask.py`
  writes, never something to type. The `questions_lint.py` header describes
  the options table it actually parses.
- **No picker on any runtime, tested on each.** `tests/fixtures/traces/` has
  one chat transcript and one picker transcript for Cursor (`AskQuestion`)
  and one of each for Claude Code (`AskUserQuestion`). The chat transcripts
  pass, and each picker transcript fails with `picker-call`.
- **One command for scripts.** `references/next-step.md` § Scripts. When
  `prayog-skills/scripts/` is missing, the skill stops with the line that
  `check.py` prints for a missing validator. That line now names the next
  step: `launchpad apply-harness`, then run the step again.
- **`wrong-kind` (prd_lint).** A PRD whose stamp kind has no write-prd on
  its `kind_graphs` path is refused. The PM lane is the initiative's path
  only: triage routes an enhancement that changes what users see to
  `/ground-prd`.
- **Readiness is a second pass by the same role.** The pm lane has one
  persona, so the run-readiness skill, the contract's lane comment and the
  guide now say so. The planted evals are the independent check.
- **Stamp kind.** Every PM skill stamps the item's kind as triage recorded
  it. The guard against walk-specific wording now catches "on this walk",
  and the outline's manifest-honesty pointer names H1. The PRD schema's
  examples use `{id}`.
- VERSION is now 3.0.0-rc.9.

### Changed — N/A comes from the shape

- **No durable entity.** `lifecycle: {entity: null, why}` makes the
  lifecycle and the `STA` states N/A: there are no stages and no states
  (`state-without-entity` in outline_lint and prd_lint).
- **No human-facing actor.** `user_facing: false` makes `messages` empty
  and R16 N/A (`message-without-user`). A system actor's journey is its
  inputs and outputs, scored under R14 and R4.
- **`na-scored-fail` (readiness_lint).** Refuses a row the shape makes N/A
  when it is scored PASS or FAIL instead of N/A.

### Changed — the outline prices the budget before choosing a shape; one heading set

- **Outline order.**
  - Round 1: the evidence, why now, and the candidate shapes, each with the
    repos it touches (listed, not chosen). Then the budget, priced from those
    shapes, and the scope.
  - Round 2: the shape choice (C1, C3), within the budget, with actors and
    adjacent PRDs.
  - Round 3: states and lifecycle (C8, C9), then kill, success and guardrail.
  - C10 is rewritten to recommend a budget, not a shape.
- **New outline_lint codes.** `unpriced-shape`: every shape names
  `shapes[].repos` (`[]` only for a no-build shape). `shape-over-budget`: the
  chosen shape touches more repos than the budget without a `budget-raised`
  fit. All outline fixtures were converted (`repos` added to each shape) and
  keep identical finding codes, checked before and after against the
  previous commit.
- **One heading set.** outline_lint accepts the canonical heading or its
  alias: `job`/`problem`, `actors`/`users` and `non-goals`/`out-of-scope`
  (`missing-section: actors (or its alias users)`). This is a relaxation:
  both names are no longer demanded. The manifest is the checked copy, and
  prose cites ids. No field is required in both prose and manifest
  (prompt-architecture, write-outline for scope and states, write-prd).

### Changed — carry what the outline decided; say what happens next

- **Carried, not re-judged** (checks rule 8). Rows R1, R8, R15, R17 and R18
  pass on what the outline settled when the candidate cites the outline
  decision and its words still match. They fail when that decision was
  dropped or changed. Readiness opens a question only for a fact that no
  answered outline question settled.
- **C12 can be settled by the brief.** This applies when the brief names
  every in, out and later item and the job fits (`scope.settled_by: brief`,
  `fit: fits`).
- **C10 is not asked for a single-repo catalogue.** When the service
  catalogue names one repo, the budget is 1 repo and 1 wave, with
  `settled_by: catalogue` (outline_lint and prd_lint).
  `catalog_services` moved into `prayog_manifest` (impact_lint uses it).
- **R16 asks for the situation and the next action.** Every `MSG` says what
  happened and what the person can do next. Exact words are optional. On a
  candidate, a message nobody settled waits on a blocking `user-visible`
  `OPQ`; prd_lint refuses a non-blocking one with `unsettled-message`.
  "Exact notice text" is no longer listed as spec HOW.

### Changed — one cap, the contract's

- **The question cap is in the contract.** The run-readiness loop gains
  `max-questions: 10`, next to `max-rounds`. readiness_lint refuses a round
  that asks more than the cap with `over-question-cap`. Escalation, promote
  and red-team-skip questions do not count toward it.
- **At either cap, the escalation recommends the cut.** That recommendation
  is accept with the scope cut to what is ready; extend and upstream
  (reshape) remain the other options.
- **Skills cite the lock** for the question cap, `n-max` and `nfr_areas`
  instead of restating the numbers.
- **One scope freeze.** The scope is the outline's. Readiness's "freeze after
  round 1" is gone; its handling of discovered surface (cut, later or
  bring-in) stays.
- **Removed `rounds-not-shrinking`** (readiness_lint, along with its fixture
  and CLI case). A per-round ceiling replaces the round-over-round
  comparison: a round could shrink and still ask too much, or grow because
  the PM answered with new surface.

### Added — agents run the PM lane; the PM decides once, in a decision packet

- **Owner items wait on a typed question.** A PRD item whose decision is the
  owner's may wait on an `OPQ` typed with that decision `kind`
  (`open_question`, `bad-pending`); `/write-prd` still asks nothing.
- **Decision packet** (contract `decision_packet`: `cap: 5`, `roots:
  [scope-change, budget, shape]`, `send_backs: 2`; artifact `decision-packet`
  `docs/readiness/{id}/decisions.md`, the prd gate's `packet`). Owner
  decisions answered for the PM (`answered-by: acting` or `policy`) stand
  provisionally; at promote or the round cap readiness writes them into one
  packet — roots first, each entry with `from` and `provisional` — and
  recommends **`owner-decides`** (outcome `needs-input`). Header `status`
  (`packet_status`: awaiting-owner / sent-back / resolved), `cycle`,
  `checked-at`; `ask.py` keeps it in step. New codes: `bad-packet-header`,
  `packet-status-drift`, `bad-packet-entry`, `not-owner-answer`,
  `batched-owner-decision`, `roots-not-first`, `packet-over-cap`,
  `send-back-limit`, `owner-decisions-unpacked`, `owner-decisions-unresolved`.
- **`/resolve-decisions`** (pm lane, act `decide`): the PM, in person, one
  entry per turn — confirm, change, or send back; defaults may be accepted
  together; facts re-checked when a repo moved since `checked-at`. The
  frontier shows it runnable (`owner`: the kinds' owner) while the packet
  awaits its owner.
- **Readiness routes the owner's answers**: a changed answer is folded by
  `/write-prd` revise as a `source_stage: owner` decision (`replaced_by` on
  the provisional one); a changed root → `reshape`; a changed promote is the
  owner's (`promote_decision.owner_q`).
- **The prd gate** refuses until the packet is resolved and every owner
  decision answered for the PM has the PM's answer in it
  (`owner-decisions-unresolved`); nothing answered for the PM, no packet,
  passes as before.
- **Outline questions** record `answered_by` (`owner` or `acting`; `policy`
  is `unrecorded-policy`). `question-message.md` § Who answers: a reply that
  says `Answered by: acting` is recorded so, never as the owner's.
- Eval plant `owner-decision-by-policy` (spec `overlay` support in
  `planted.py`).

### Changed — the PM lane writes PRDs to a benchmarked quality bar

- **Outline (`/write-outline`)**: four new challenge checks — C8 domain
  states, C9 lifecycle (create, change, retire, dependency lost), C10 budget
  (repos and waves), C11 problem evidence and today's workaround. C2 (no
  trigger is the PM's call), C6 (the kill names the shape's wrong behaviour)
  and C7 (a guardrail) are tightened. Checks run in three rounds: problem
  truth, shape, outcome. A check the brief settles is quoted, not asked.
- **What a recommendation rests on**: every question carries `rests-on`
  (`<fact> [observed: <where>]; <fact> [assumed]`); an assumed fact is carried
  into the outline's assumptions and on into the PRD as an `ASM`.
- **PRD (`/write-prd`)**: new sections `states` (`STA`) and `messages`
  (`MSG`); budget in `constraints`, guardrail in `success-measure`, the
  problem's evidence in `job`. The skill asks nothing: an unsettled product
  fact becomes an `OPQ` readiness asks. New lint codes `missing-budget`,
  `missing-guardrail`, `problem-lost`, `undecided-state`, `undecided-stage`,
  `outline-assumption-lost`.
- **Readiness (`/run-readiness`)**: new rows R16 (user-facing detail) and R17
  (states and lifecycle); R1, R8 (a proxy never confirms), R14, R15, V1, V6
  (rivals judged within the budget) and H1 (`state_checks`) are tightened.
- **Scope discipline** (from the ride-allocation walk: the outline took on the
  whole problem space and readiness never converged):
  - *Outline*: C12 scope and phases, asked in round 1 after the budget — the
    intent, in-scope items (`SCP-{nn}`), out of scope and later with why, and
    a fit test against the budget (`fits` / `phased` / `budget-raised`, decision
    kind `scope-change`). A phased fit recommends a standalone first phase;
    the chosen shape, states and lifecycle stages cite an `SCP`. Lint
    `missing-scope`, `out-of-scope-item`, `budget-grown-unasked`.
  - *PRD*: one phase per PRD; `non-goals` splits into Won't and Later;
    discovered surface is named with its cost and put to the PM as cut / later
    / bring-in (contract `scope_choice`), never absorbed. Lint `missing-scope`,
    `scope-lost`, `scope-grew`, `in-scope-only`,
    `repos-beyond-budget-without-bring-in`, `undecided-scope`.
  - *Readiness*: row R18 (scope fit); scope frozen after round 1; one-way doors
    block, two-way doors become an `OPQ` default; each round asks fewer
    questions or escalates (`rounds-not-shrinking`); the circuit breaker
    recommends cutting to what is ready; a large item (3+ repos, more than one
    wave, an unobserved kill assumption, scope brought in) cannot skip the
    rival, which fits a smaller budget (`rival-required`, `rival-over-budget`).
  - *Checkable facts*: an assumption question on a fact nobody checked names
    who checks it (`asked-to`) and offers confirmed and refuted
    (`no-confirm-option`, `unrouted-check`); R8 fails a checkable fact closed as
    accepted-risk.
  - *Question log*: options are persisted as a table (`| **A** | text | pros |
    cons |`, plus `closes` on an assumption question), not nested lists.
  - *Planted evals*: `scope-absorbed` (R18) and `checkable-fact-as-risk` (R8).
- **Product-free prompts**: examples are placeholders; the walk-3 scenario
  was removed from eleven prompts and its nouns added to the guard.
- **Planted evals**: a fuller base (a self-service booking candidate with
  states, lifecycle, messages and budget), ten new judge-only defects and a
  clean control that a fair judge hands over.

## [3.0.0-rc.8] — 2026-12-09

Pre-release for v3 programmes only (sdd-delivery/v3). Programmes on v2 stay on
v0.5.x. Paired with launchpad v0.5.40-rc.8; needs `channel: pre-release`.
`main` and the Latest release are unchanged.

### Added — build and integrate, one repo on contract

- **The implement lane is split into build and integrate** (#155, #157).
  Build: `/build-task` (tests first, one task PR) and `/review-change`.
  Integrate: `/close-wave` and the integrate gate. `build-wave`,
  `review-code` and `wave-pr-action` are retired.
- **Task PRs go straight to `feature/{id}`.** The task gate level is set per
  repo: `open`, `verified`, `reviewed` (default) or `code-owner`.
  `task/verified` is added by whoever verified and removed on every push.
- **Wave sign-off** is `none`, `label` or `gate` per repo.
- **Integrate branch** `{kind}/{id}-integrate`, cut from the feature tip
  (#168). The drop and any develop merge are committed there, so
  `feature/{id}` stays PR-only and is deleted after the merge.
- **Kind flows** (#149): `feature` for initiative and enhancement; `shortcut`
  (one PR into develop) for bug and chore while they have one task, and always
  for incident-fix. A kind with no PRD grounds its spec on the triaged intake
  issue (`/ground-prd` intake mode).

### Added — a declarative contract

- **Gates, ticket types (item / wave / task), labels, kind flows, task
  gates, autonomy, agents, stops, hold and receipts are declared once** in
  `delivery-contract.yaml` / `workflow.yaml` and compiled into the lock
  (#149, #150, #156). The scripts read them, so a new step, gate, ticket type
  or kind is added in YAML alone.
- **Generic `check.py`, `attest.py` and `walk_check.py`** (#153). Every gate
  leaves a receipt; `/sign-gate --repair` (`receipt.py --repair`) restores a
  missing one.
- **Item ids per kind** (#171), e.g. `INIT-{prog}-{nnn}`,
  `BUG-{repo}-{issue}`. `/triage-item` proposes the id, and the gates refuse an
  id that doesn't match its kind.

### Added — mixed teams

- **Autonomy** decides, per gate and kind, whether a human or an agent may
  sign, review, verify or accept (#149, #160). Stamps record the act, the
  actor, the actor type and the model.
- **Independence:** reviewers, verifiers and signers are never authors. Merge
  commits count as authorship, except merges GitHub made and signed (#178,
  #180).
- **Attestations carry digests** that the forge verifies (`item`, `kind`,
  `digest-algorithm`, `digests`, `artifact-paths`). `attest.py` refuses a
  signer the gate doesn't allow (#180).
- **Stops** mention the owning team, write a stop record and give a NEXT.
  `hold` pauses an item and the forge enforces it.
- **Question records** carry `answered-by` (`owner`, `acting`, `policy`).
  Escalations and any question on a capped loop are answered by their owner
  in person (#160, #164).

### Added — board v2 and the skills catalog

- **Board v2** (#151): the intake issue becomes the item ticket, with wave
  and task tickets as sub-issues. States: planned, in-progress, blocked, done,
  stopped. `board_plan.py` is schema v2 with `--intake`.
- **`setup-required-checks`** enabler skill, a community-skill policy, and
  curated TDD and two-axis review skills (#152).
- **`scripts/release.py`** with production guards (#147): an rc is never
  Latest and never touches main.

### Fixed

- **`supersedes` is confined to an item id** under `docs/prd/` (#148), and
  the prd gate refuses `bad-supersedes` (a path escape reported on rc.7).
- Fail-closed attestation checks, draft and author checks, and escalation
  markers (reports on rc.7).
- Walk findings across the PM, spec, build, integrate and failure-case walks
  (#163, #164, #166, #169, #173, #176, #178), and the forge gate
  (#180, #183): receipts after a GitHub merge, policy-gate drops,
  wave receipts n/a, undropped papers refused by `attest.py`.

### Changed

- **Docs consolidated** to one purpose each (#154, #161).
- **Renamed:** `initiative` → `item` + `kind` in records and the board.
- **Retired:** enforcement profiles and `mandate/gate-decision`; the forge
  side is launchpad's generated `policy-review`, `policy-gate` and
  `policy-audit` checks.

### For programmes on rc.7

Re-run the interview or edit governance (autonomy, agents,
`programme_code`, repo `code`, `item_ids`; `policy.default_branch` is now
`policy.release_branch`, and the default branch becomes develop). Then run
`apply-harness`, `apply-rulesets` and `status` on each repo with launchpad
v0.5.40-rc.8.

### Known issues (planned for rc.9)

- Independence skips a commit whose git email is linked to no GitHub account.
  Set `git config user.email` to an address linked to the committing account
  (#184).
- Readiness question headings (`Qn of n`) and round tags aren't reliable
  (#185).
- A step check run after its gate dropped the papers can fail a correct walk;
  use `walk_check.py <gate>` at the gate (#186).
- `answered-by: policy` is accepted with no recorded policy (#187).

## [3.0.0-rc.7] — 2026-12-07

Pre-release for v3 programmes only (sdd-delivery/v3). Programmes on v2 stay on
v0.5.x. Paired with launchpad v0.5.40-rc.7.

### Fixed — forge gate re-check findings

- **`/sync-board` reads issues through GraphQL** (GR-01): the REST issue
  listing lags behind writes like search does, so a quick re-run could still
  duplicate a ticket. It also finds again right before each create, and its
  proof closes a duplicate as "Duplicate of #N" if one ever appears.
- **The whole marker is matched** (GR-07): `<!-- prayog-board: KEY -->`, so
  `INIT-1` never matches `INIT-12`.
- **A failing gate prints no drop paths** (GR-08): nothing is dropped from a
  package that fails.

### Fixed — forge gate re-run findings

- **`/sync-board` finds tickets by listing, never by search** (R01): GitHub's
  search index lags behind writes, so a re-run seconds later duplicated the
  ticket it had just created.
- **The gates check repo stamps** (R02): `check.py prd` / `spec` fail
  `wrong-repo` when a signed artifact is stamped for another repo, so a gate is
  never greener than its own steps. A PRD source the spec gate cannot compare
  (meta clone not beside the repo) is `prd-source-unchecked` with the fix, not
  a silent skip.
- **`attest.py`** (R06) fills the whole stamp from sign-gate § Stamp (version,
  profile, kind, repo, role, lane) and refuses an unclean tree, a HEAD that is
  not the pull request's head, and a spec attestation with no `--upstream`.

### Changed — drop, then sign: one approval per gate (forge gate FG-01)

- Pushing the drop after the attestation dismissed the attested Approve
  (rulesets dismiss stale reviews), so every gate needed a second approval and
  check-stale lost the record. sign-gate now drops first, re-checks the facts
  with `check.py <gate> {id} --ref <facts-head>`, and signs the drop commit —
  the one that merges. The attestation gains `facts-head` (contract
  `records.attestation.fields`). Supersedes the #86 order (sign, then drop).
- New `scripts/attest.py <gate> <id> --pr N --facts-ref SHA` prints the
  attestation with every digest computed (nobody writes digests by hand).
- On signing, `{gate}/approved` is added and `{gate}/revised` and
  `{gate}/stale` are removed (FG-12).
- The prd / spec gate `Next:` line names the order and `/sync-board` where the
  gate carries it (FG-13).

### Fixed — validators know which repo they are in (FG-11)

- `check.py` fails `wrong-repo` when a step's artifact is stamped for another
  repo (a package copied across repos).
- `stale-prd` finds the meta clone from the grounding's `prd_source.repo`
  instead of globbing `../*-meta`.
- A step whose artifact a gate already dropped says so and points at `--ref`.

### Fixed — check.py shows repo-relative paths

- With `--ref` the drop paths came out as the temporary copy's absolute paths
  (macOS resolves `/var` to `/private/var`), and findings carried absolute
  paths. Drop paths, findings and accepted risks are now relative to the repo.
  Found by the pre-release gate walk.

### Added — one check per step, the same for people and walkers (`check.py`, `validator`)

- Every pm / spec step and the prd / spec gates name their `validator` in
  `workflow.yaml` (carried in the lock; prove checks each script exists).
- `scripts/check.py <step-or-gate> <id> [--repo] [--ref] [--json]` looks the
  validator and its artifact (`handoff_from`) up in the contract, runs it, and
  renders one result — text for people, versioned JSON (`schema_version: 1`)
  for walkers — so an agent's PASS can be re-checked by anyone with one
  command. A gate runs its validator and the walk record and prints its drop
  paths and accepted risks; `--ref` checks the attested head after the drop.
- Every skill's Validate step and sign-gate run `check.py <their node> {id}`
  (prove checks it); no skill names a validator script for its own check.
- `docs/guide.md` § Checking a step.

### Fixed — who answers a question (#84 follow-up)

- `question-message.md` § Who answers: an `ask: always` kind is the owner
  role's decision — answered by the owner, or by a walker under an answer
  policy the owner recorded for the programme; only escalation kinds are never
  answered by policy. The two lines that disagreed now point to this section.

### Removed — historical records and stale docs

- `decisions/`, `evidence/`, the rc.2/rc.3 slice reports and progress notes;
  `docs/v2-to-v3.md` (v3 carries no migration), `docs/for-gateflow.md` (v2
  vocabulary), `docs/pm-lane-think-first.md` (v0.5.6), `docs/for-launchpad.md`
  (superseded by the contract lock launchpad reads). Git history keeps them.
  `reports/v3-skill-mapping.yaml` stays (prove reads it).

### Added / fixed — rc.7 tickets #83–#87, #89–#92

- **#83** Asking on a runtime with no chat: the walker names the channel; the
  full body goes there and the answer turn still runs `ask.py record`.
- **#84** Every question names its decision kind (`kind` in
  `records.question.fields`, `**Decision:**` in the body); `ask.py` and
  `questions_lint` refuse an unknown kind or one the log's lane does not ask
  (`missing-kind`, `bad-kind`); `ask: always` kinds, above all escalations, are
  never auto-answered.
- **#85** `includable` carries what the step produced plus earlier artifacts the
  next gate reads and drops (the readiness papers at promote); anything else is
  `bad-forge`.
- **#86** Gate drop order: read the facts, sign the attestation on that head,
  then commit the drop in the same pull request; `prd_gate.py` / `spec_gate.py
  --ref <attested-sha>` re-read the facts after the drop.
- **#87** Every skill tells agents to read it and not invoke it as a tool
  (`disable-model-invocation` only stops automatic triggering); prove checks.
- **#89** `defaults.max-rounds` removed — each author-judge loop declares its
  own `loop`; `max-attempts` is per step; prove checks every judge has a loop.
- **#90** `github.reviewer_met_by`: under github a blocking line is met by a
  code-owner review; under mandate by the decider's signed attestation
  (`mandate/gate-decision`); advisory lines never block.
- **#91** `board_plan.py` output is a versioned interface (`schema_version: 1`,
  documented in the guide) that a ticket-writing walker applies.
- **#92** Each pm / spec step names `handoff_from`, the artifact whose manifest
  carries its handoff (at promote: the live PRD); validators print `Handoff:`
  with PASS. The lock carries each skill's `produces`.

### Fixed — pre-release gate findings (prayog) and dead v2 code removed

- **F17** readiness reads the initiative's own outline (`docs/outline/{own}.md`)
  without a borrowed-answer finding.
- **F18** review: the sub-agent brief is compared with whitespace normalised;
  `.harness/profile.yaml` (which defines the source roots) is in scope.
- **F19** `board_plan` plans wave tickets after the spec gate: before the gate
  it checks the whole package (spec_lint), after the gate dropped the
  grounding it checks the signed work-manifest itself.
- **F20** `board_plan` refuses a PRD of another item.
- **F21** the contract's rulesets name required checks per branch role
  (`role_checks`: integration → policy-branch-name, release →
  policy-merge-source), so a failing policy blocks a merge.
- **F22** `supersedes: null` in frontmatter matches an absent manifest value.
- **F23** run endings name `/commit-workspace` first when the step requires it,
  and mark a non-blocking gate (outline) optional.
- **F24** a round's total may be raised once mid-round (never a running
  count); `unnamed-id` follows the chat order of the question body.
- **F25** `tests_lint` flags file paths and names, never an ordinary word that
  happens to be a module stem.
- **F26** the meta profile's v2 `layout` (prd_root, reports_dir) is gone.
- **Forge skills** show a result table and never print a handoff block.
- **Dead code removed**: the v2 checks in `check_consistency.py` (1,299 → 74
  lines), the v2 workflow tests and fixtures (`tests/fixtures/v2`, scenario and
  policy JSON), the prompt-package mechanism (`prompt_contract.py`, its test,
  inventory, reference and `open-pr/prompts/`), and eight v2 references nothing
  in v3 reaches (`artifact-write-contract`, `codegraph-tool-contract`,
  `forge-side-effects`, `handoff-envelope`, `live-fixture-contract`,
  `live-verify-coverage-contract`, `prompt-package-contract`,
  `quality-confidence-ladder`).

### Changed — the lock carries kinds, attributes and labels

- launchpad generates issue forms (one per kind) and labels from the lock it
  ships, before any repo carries the submodule.

### Added — the board as a forge action (`sync_board`, `/sync-board`)

- The contract names the forge actions (`commit_workspace`, `open_pr`,
  `sync_board`) and the **board**: an initiative ticket (meta) after the PRD
  gate, wave tickets (service, tasks in the body, sub-issues of the initiative)
  after the spec gate, states `planned`, `in-progress`, `done`, `stopped`
  derived from the steps reached (`done` / `stopped` close the issue).
- The `prd`, `spec`, `wave` and `closure` gates and the wave pull request carry
  `forge.sync_board`; the run ending names `/sync-board` after them.
- `scripts/board_plan.py` decides every ticket (key marker, title, body,
  labels, parent, state) from the contract and the validated artifacts;
  `/sync-board` (github profile; Mandate writes tickets itself) applies it with
  v2's safeguards: board binding from meta governance, Issues enabled, explicit
  authorization, key-matched and safe to repeat, issue URLs as proof.
- Removed: `/sync-tickets` (manual, outside the workflow) and the dead
  `create_board_tickets` / `update_board_status` actions.

### Changed — `open_pr` / `/open-pr` (was `open_draft_pr` / `/open-draft-pr`)

- The action opens a ready pull request (`draft: false`); the name now says
  so. Renamed everywhere in v3: the forge action, the skill
  (`skills/forge/open-pr`), the profiles' forge skills, the workflow pins, the
  run endings and the guide.

### Added — the programme structure in the contract (launchpad sets it up, decides none of it)

- **Branches**: branch roles `integration` and `release` (defaults `develop`,
  `main`; a programme names its own), what each accepts, and work branches
  `{kind}/{id}`. `merge_gates` merge into a role (`meta-into-integration`,
  `any-into-release`, …); the lifecycle is `keep-on-integration`; skill prose
  says "the integration branch", never a branch name.
- **Repo layout** per repo role: the artifact folders and seed files.
- **Reviewers** per repo role: path → decider → blocking / advisory (a
  catch-all is advisory only); launchpad writes REVIEWERS / CODEOWNERS from it.
- **Rulesets** per enforcement profile (plus the common settings).
- The lock carries them, with repo roles, deciders, enforcement profiles and
  review roles. prove checks every rule against the artifacts, deciders and
  repo roles.

### Changed — the PM lane ends runs like the spec lane; the forge baton lives in the manifest

- write-outline, write-prd and run-readiness end with `references/next-step.md`:
  one line on what the run produced, then the `Next:` line their validator
  prints after `PASS` (`outline_lint`, `prd_lint`, `readiness_lint` now print
  it, from the manifest's handoff and the workflow).
- No handoff or forge block in chat in any lane. At a pull-request step the
  baton is the validated manifest's `handoff.forge` (title, `body-from`,
  `includable`, placeholders filled; the pin owns action, draft and labels):
  the live PRD for `prd-pr-action`, `review.md` for `spec-pr-action`.
  `/open-draft-pr` reads it there; `bad-forge` when it is missing or loose.

### Fixed — declaring the skill's own files is not a borrowed answer

- Skills tell the agent to read their own files and the shared references
  and to declare every read, but no validator's read scope admitted any
  `prayog-skills/…` path: an honest declaration failed `borrowed-answer`, so
  runs left them out (Mandate rc.6 request 5; seen in the INIT-ORANGE-023
  walk). `pm.read_scope` now admits, in every lane, the running skill's own
  package, `prayog-skills/references/*` and the contract and workflow.
  Another skill's package, the skills repo's `tests/` and the validators'
  source stay out.

### Fixed — `*/revised` only on an update, never on the first PR

- The PR nodes applied `prd/revised`, `spec/revised` and `wave/revised` on
  every opening, so a first spec PR read "revised; re-approval required"
  (walk, INIT-ORANGE-023). The pins now carry `revise_labels`, which
  `/open-draft-pr` applies only when the PR already exists; the content
  skills' handoffs no longer name the label (the pin owns it).

### Changed — questions in chat only: no picker

- Every question to a person is asked and answered in chat, on every runtime
  and in both lanes: the full body in the reply, then end the turn; the
  person replies with a letter or their own words. No skill calls a question
  tool (`picker-call`), and no tool call follows the body in its turn
  (`tool-in-question-turn`). The walks showed why: with a picker (rich or
  slim) or a tool call in the question turn, the model put the body into the
  widget or the command and the person saw no details in chat; in chat only,
  the body appeared on every question. `ask.py record` checks the answered
  question's body and writes the log. The eval grader drops `no-picker`,
  `thin-picker` and `fat-picker` and the runtimes' picker flag.

### Fixed — the body is written in chat first; ask.py checks it, then gives the picker

- With `ask.py show` rendering the body, the model treated the tool output
  as shown and went straight to the picker (Cursor): the person saw only the
  picker. Now the model **writes the body in its reply first**, pipes the same
  text to `ask.py check`, and only a PASS prints the picker payload — no body
  in chat, no picker. `ask.py record` takes the same body plus a meta block
  with the answer. `show` is gone.

### Fixed — one renderer for every question to a person

- **`scripts/ask.py`**: `ask.py check` refuses an incomplete question body
  (no pros and cons, no why, a bare id, a wrong heading) and prints the picker
  payload; `ask.py record` appends the answered question to the log in the
  persisted shape and runs `questions_lint` (write-spec lost the table after
  Q3).
- **The picker stands on its own** in every asking skill: its prompt carries
  the recommendation and why, each option label its pros and cons — the
  PM-lane rule, now rendered rather than requested.
- **No exception**: write-outline, run-readiness, ground-prd, write-spec,
  review-spec (escalation at the cap) and triage-item all ask through
  `ask.py`; prove fails any skill that cites `question-message.md` without it
  (`hand-written-question`).
- `questions_lint`: a bare `## Q1` heading is `bad-numbering` (the heading is
  `Q{n} of {total} — {title}`).

### Changed — one v3 id standard

- **Registry in the contract** (`ids`): every artifact id prefix with its
  name, namespace, minting skill and artifact; the question heading; the check
  and rubric rows; the ADR file name. The lock carries it and
  `references/ids.md` is generated from it (`gen_contract_lock.py --check`
  covers both). Validators build every id pattern from it — the five
  hardcoded, diverging lists are gone; `bad-id` for an id outside its shape.
- **Three-letter artifact ids**: `CAP`, `REQ`, `CTR` unchanged; `J→JRN`,
  `OQ→OPQ`, `A→ASM`, `D→PDC`, `G→GRI` (no longer clashes with checks G1–G7),
  `B→BEH`, `SD→SDC`, `AT→ACT`, `TC→TCS`, `TASK→TSK` (`TSK-W{wave}-{nn}`).
  Questions stay `Q{n} of {total}`; rubric rows stay `C1…`, `R1…`, `S1…`.
- **Ids carry their name** on first mention in anything a person reads
  (`question-message.md`; `unnamed-id` in questions logs).
- Removed: the v2 `references/id-conventions.md` and `docs/id-map.md`.
- Fixed: the spec-lane walk record listed its own repo as a counterpart when
  run with a relative path.

### Added — rounds, escalation and unblocking (both lanes)

- **Round ledger** (`references/escalation.md`): artifacts in an author ↔ judge
  loop carry `round`; the judge keeps `history` (every earlier round) and, in
  the spec lane, `carried` (every finding of last round resolved with a quote
  or still open). Versions stay git's job. `round-mismatch`, `lost-history`,
  `dropped-finding`.
- **Loop caps enforced**: `/review-spec` and `/run-readiness` carry
  `loop: {max-rounds: 5, on-exhausted: escalate}`. At the cap the judge asks
  the owner the escalation question (`spec-escalation` → tech lead,
  `prd-escalation` → PM): **accept** with recorded risks, **extend** once,
  **upstream** (spec: revise-live / re-ground; pm: reshape the outline), or
  **stop**; the recommendation comes from facts. `unescalated-exhaustion`,
  `second-extension`, `uncovered-risk`. Readiness gains `reshape`
  (→ `/write-outline`) and `stop`.
- **Two keys**: accepted risks print as `ACCEPTED RISK` from `spec_gate` and
  `prd_gate`; sign-gate shows them to the decider, whose signature accepts them.
- **Unblock** (`references/unblock.md`): every spec-lane stuck state with its
  owner and way out; `walk_check --lane spec` names the state and prints
  `Unblock:`, the review round against its cap, escalations, and whether each
  counterpart repo is grounded on the same PRD version.
- **Resume, never re-ask**: a re-run continues at the first unanswered question.

### Fixed — the PM lane's asking mechanisms, applied to the spec lane

The spec lane had ported the PM lane's wording but not its structure, so
follow-up questions lost the body after Q1–Q2. Every asking skill now has all
of the PM lane's mechanisms:
- **Read `question-message.md` in step 1** (write-spec, ground-prd,
  run-readiness, as write-outline).
- **Interview first, write after**: `/write-spec` lists its decisions and asks
  them **before** drafting behaviour, interfaces, tests and waves (it asked in
  the middle of drafting, with a heavy context).
- **The questions are listed up front** so headings read `Q{n} of {total} —
  {title}`.
- **Lint every answer**: write the question and its answer, run
  `questions_lint.py`, then ask the next (as run-readiness) — the drifted log
  shape would have been caught at Q1. `applies-to` is `1` outside readiness.
- `/ground-prd` **confirms every open question still in the live PRD** with
  the PM, recommending its default (`unconfirmed-open-question`).
- prove: an asking skill reads the module in step 1, asks before it writes,
  and lints each answer when it keeps a questions log.

### Fixed — asking is its own numbered steps in every asking skill

- `/write-spec` still lost the body after Q1: its asking rule was the last
  sentence of a 30-line decisions step. Every asking skill now has the
  write-outline shape that holds on every model — **Ask Q1 only** ((a) body as
  chat text, (b) picker, (c) end the turn) and **On each answer:** (recap,
  clerk, next question with the full body again) as their own numbered
  Sequence steps: write-spec 6–7, ground-prd 6–7, run-readiness 4–5.
- prove: a skill that asks several questions must carry both as numbered
  Sequence steps.

### Fixed — follow-up questions keep the full body (spec lane, all lanes)

- The PM lane's fix for "Q1 has the body, Q2+ don't" was written inline in
  each asking skill; the spec lane only referenced the module, and the bug
  came back. `/ground-prd` and `/write-spec` now carry the PM-lane wording
  word for word: Q1 only in the first turn; on each answer recap, clerk, then
  ask the next question **with the full body again**; Q2 and every later
  question carry the same body (`short-question`); the picker never replaces
  it. `question-message.md` § Asking and `/run-readiness` use the same wording.
- prove: a skill that asks several questions must carry that wording, so no
  lane can lose it again.

### Fixed — every request for input carries the question body (all lanes)

- `question-message.md` **Rule 0**: any input a skill needs from a person or
  agent — a decision, a missing input (id, link, source), a choice of how to
  proceed, a confirmation — is a question with contextual options, pros and
  cons for each, a recommendation with its why, and a free-text choice; a bare
  ask is a failed run (`bare-ask`). Do not ask what the facts decide.
- One shared **§ Asking** procedure (body as chat text → picker → end the
  turn; never write in a question turn) that every asking skill points to.
- `/ground-prd` resolves the PRD from facts (a named PR, else the meta clone)
  and asks, with options, only when neither exists — the cycle-3 wording had
  invited a bare question. write-outline and triage-item ask for a missing id
  with options.
- prove fails a skill prompt that asks for input without citing the module;
  the eval grader flags a turn that ends on a bare question.

### Fixed — findings from Mandate's live walk on rc.6

- **Work item ids follow the contract, not a hardcoded shape.** The contract
  gains `item_id.pattern` (INIT-<PROG>-<nnn> or a lowercase slug; `naming` stays
  the rule for contract identifiers). A candidate `docs/prd/{id}/{n}.md` takes
  its folder's id (it resolved to `1` for slug ids); read scopes and globs are
  id-neutral; cross-PRD references are recognised by the PRD ids actually
  present, and a short form like `000 REQ-03` is flagged only when it points
  at one (`unqualified-external-id`); `bad-item-id` for an id outside the
  pattern. Slug-id fixtures for candidate, live PRD, readiness and the walk check.
- write-prd `produces: [prd-candidate, prd]`.
- `close.drop_points`: each drop key (promote, prd-gate, spec-gate, last-wave,
  harvest, closure) names the workflow step and outcome that carries it out;
  prove checks every one exists.
- (Already in this release: the promote baton says `outcome: promoted`.)
- Skill prompts no longer name the test bed's `_compare/` folder, and id
  placeholders are scheme-neutral (`<id>`, `<other-id>`).

### Changed — spec lane cycle 3: generic prompts, contextual artifacts, ADR discipline

- **Generic prompts, contextual artifacts** (`prompt-architecture.md`): prompts
  hold rules only; questions, ADRs, findings and test cases are built from this
  initiative and cite it (`uncontextual-question`, `uncontextual-adr`). The
  S1–S10 example column goes; test cases and S3 are interface-neutral; forge
  commands move to `references/forge-reads.md`; a technology guard
  (`tests/tech-terms.txt`) keeps stack and forge names out of skill prompts.
- **ADR discipline**: being asked does not make a decision an ADR — the
  recommendation is `tdd-only` unless the ADR test passes (two viable options
  under the PRD and contracts, a run-time difference, needed later, one
  concern). ADRs carry a contract `adr_concern`; `overlapping-adr` refuses two
  on one concern or repeating an accepted ADR without `supersedes`. The spec
  states every decision (`bad-decision`). S4 checks dictated-by-PRD, strawman
  options (critical) and overlap. Files a task modifies must be in its context.
- **Crisp ending** (`references/next-step.md`): `Next:` on one line (a chain
  through PR and gate when needed), `Also:` for other **programme** repos only
  (ground-prd records `programme_repos` from meta's service catalog;
  `bad-programme`), `Notes:` for should-fix rows.
- **Judge as a sub-agent**: when the authoring chat would run `/review-spec`,
  it launches a sub-agent with a fixed brief recorded in the review
  (`judge {mode, brief}`; `leaked-brief`), or ends with a new-chat `Next:`.

### Changed — spec lane depth from the first walk

- **Every spec-lane run ends with a NEXT block** derived from the workflow
  (the lock now carries its nodes and skill roles): the commands, who runs
  them and where, the PR step, the gate with its decider and drops, the next
  skill, and the other repos the PRD touches. Validators print it after PASS;
  skills show it verbatim.
- **Must-ask triggers for decision dispositions**: a decision that touches a
  contract, shapes stored data, or is an interface while the PRD declares
  untrusted input or personal data is put to the tech lead
  (`unasked-disposition`). S4 scores every decision (`unscored-decision`);
  S1 and S7 FAILs are critical.
- **`/write-tests` writes test cases, not test code**: given / when / then at a
  boundary the spec defines (`docs/spec/{id}/test-cases.md`), never naming the
  build's modules (`internal-detail`). `/build-wave` turns each case into a
  test first; `/review-code` checks every case has one. Removed: the red run,
  `tests/acceptance/{id}/coverage.md`, `red_result`.
- Grounding states the repo's test command and whether it collects
  `tests/acceptance/` (`harness-gap`); `prd_source.sha` is the meta remote's
  commit that last changed the PRD.

### Changed — ground-prd without a meta clone

- `/ground-prd` takes the approved PRD from a meta clone beside the repo **or**
  from the merged PRD pull request (read through the forge at its merge
  commit, no clone needed), and writes a read-only snapshot
  `docs/grounding/{id}/prd.md` (new walk-time artifact `grounding-prd`, dropped
  at the spec gate) with `prd_source {repo, via, sha, pr}`. Every later
  spec-lane step reads the snapshot. `stale-prd` when a meta clone shows a
  newer PRD (ground_lint, spec_gate; sign-gate checks through the forge when
  there is no clone).

### Changed — one owner per lane; promote baton outcome

- `principal-engineer` is removed. Each lane has one owner role that decides:
  product-manager for `pm`, tech-lead for `spec` (with quality-engineer for
  acceptance tests). `/ground-prd` and `/write-spec` are the tech lead's; all
  spec decision kinds, ADRs included, are owned by the tech lead and asked as
  questions; `/review-spec` is a tech lead who did not write the spec, in a
  fresh context. Roles do the work; deciders sign gates (unchanged).
- write-prd's promote forge baton says `outcome: promoted` (it said `pass`,
  which the workflow sends back to run-readiness); prove checks it.

### Changed — spec lane on the v3 prompt architecture (in progress)

- Contract: quality-engineer joins the spec lane; spec-lane vocabularies
  (`cap_verdict`, `contract_role`, `ground_verdict`, `route`,
  `adr_disposition`, `adr_status`, `file_action`, `proof_kind`, `red_result`,
  `review_action`), the `grounding` source stage, `ground_outcome` / `review_outcome`;
  artifacts `spec-questions`, `spec-review`, `adr` (MADR 4.0, keep-on-develop),
  `test-coverage`; review-spec `product` outcome back to write-prd. The lock
  carries profile layouts and artifact paths.
- `/ground-prd` rewritten: fixed sequence G1–G7 (ownership, as-built evidence,
  contracts, fit, assessment, routing, verdict), read scope, question message,
  manifest; `ground_lint.py` checks coverage of every PRD id, that cited paths
  and symbols exist, routing (`misrouted`, `unasked-product`), the questions
  log, and derives the verdict and outcome (`prd-findings` → revise-live).
- `/write-spec` rewritten: fixed sequence (gate on grounding, scope,
  behaviour, interfaces and data, decisions, acceptance tests, waves);
  absorbs v2 feasibility, technical review and implementation plan. ADRs follow
  MADR 4.0 (`references/adr.md`: qualification rubric with a grounded
  behaviour difference, `tdd-only` / `deferred-with-default`, accepted ADRs
  never edited); ADR decisions are the principal engineer's, asked through
  `docs/spec/{id}/questions.md`. The work-manifest is written as JSON (valid
  YAML). `spec_lint.py` checks traceability, interfaces, decisions, ADR
  ownership and the work-manifest (files, context, dependencies, proof);
  `adr_lint.py` checks MADR structure.
- `/write-tests` rewritten: tests written before the build, one or more per
  acceptance item and task proof, **run red** (every test fails now or is
  declared `passes_already` with why); `coverage.md` declares it.
  `tests_lint.py` checks coverage, that test files and names exist, and the red
  run. `coverage.md` is dropped at the fold, never folded.
- `/review-spec` rewritten as the spec-lane judge: fresh context, rows S1–S10
  (`references/spec-checks.md`) each with a verbatim quote, next step derived
  (`pass` / `findings` / `back-to-pm`); the reviewer is the principal
  engineer, not the tech lead who wrote the spec. `review_lint.py` checks that
  every quote occurs in its source file, severities, lint evidence and the
  next step. Spec-lane planted defects (`evals/planted/spec/`): a task context
  gap, a fake ADR, a test that cannot fail, a REQ dropped in prose, a product
  decision in the spec.
- `spec_gate.py REPO ID`: the spec gate per service — runs spec_lint,
  tests_lint and review_lint; refuses `review-not-pass`, `adr-not-accepted`,
  open blocking questions, missing artifacts; prints the spec-gate drop paths.
  `walk_check.py --lane spec` gives the spec-lane walk record. sign-gate at
  `spec` requires both.
- Contract `close.drop` gains `spec-gate` (grounding, spec questions, spec
  review) and drops `test-coverage` at the last wave.
- Removed: `workmanifest_contract.py`, `references/workmanifest-contract.md`
  and its fixtures (replaced by `spec_lint.py` and `spec-schema.md`);
  `verify_coverage_query.py` (depended on it, used by no v3 skill);
  `adr_boundary_lint.py` (regex on meaning; replaced by `adr_lint.py` and the
  judge).
- write-prd revise-live records grounding answers as
  `{source_stage: grounding, q, repo}`; prd_lint and decision ownership accept
  them.

## [3.0.0-rc.6] — 2026-12-04

Pre-release on `contract-v3` (not `main`). PM lane on the v3 prompt
architecture; pairs with launchpad `v0.5.40-rc.6`. Does not move rc.1–rc.5.

### Added — walk check from the files

- `scripts/walk_check.py DOCS INIT-ID [--json]`: checks a PM-lane walk from
  the meta repo's files alone (pre-promote: outline, candidates, readiness;
  post-promote: prd_gate and readiness after promote) and writes the walk
  record (questions and rounds, candidates, red team, promote decision and
  override, owner decisions made by their owner).
- `readiness_lint.py --post-promote`: checks the report once promote dropped
  the candidates; answered questions must be folded into the live PRD.
- sign-gate at `prd` requires walk_check to pass and shows its record; the
  eval report joins `walk.json` records.

### Changed — promote is a question the PM answers

- run-readiness asks the **promote question** (question-message body: one
  option per handover-yes candidate plus "neither — revise", pros and cons,
  the recommendation with numbered reasons, the PM's why in their words) and,
  on an override, one follow-up for a response per reason. The red-team skip
  is asked the same way. Recorded as `promote_decision` / `red_team_skip`.
- write-prd promote takes no free inputs: it copies the recorded decision into
  the promote block.
- readiness_lint: `promote-unasked`, `override-unanswered` (on the recorded
  decision); executed answers are not "unfolded". prd_lint: `promote-mismatch`
  (the block must copy the decision), `promote-unasked`.
- Removed: `promote-why-empty`, `unrecorded-promote`,
  `promote-recommendation-mismatch`, the hand-clerked `red-team: skip` line,
  prd_lint's free-text override check and its fixture.

### Changed — no hardcoded examples in prompts; generic destinations; judge rows

- Skill prompts carry no hardcoded scenario examples: rules, contract
  vocabulary, structural examples and placeholders only; examples are built
  from the initiative's brief, outline or PRD (`prompt-architecture.md`).
  Walk-derived examples removed from challenge.md (C4, C6, C7), checks.md (R5,
  R7, R15, V6) and prd-schema.md.
- `tests/walk-flavour-terms.txt`: walk scenario terms the product-free guard
  refuses in prompts; prove_contract refuses product or walk terms in contract
  vocabularies and decision kinds.
- `data_to`: `address` → `url`; new `message` (a message sent to a person).
- checks.md: R6 contracts are between services or external systems; R4 a
  waiting bound is a duration.
- trace grader: `body-not-shown` is a warning when the picker carries the
  recommendation and pros/cons.

### Added — PM practices from the complex walk (product-neutral)

- Jobs per actor: the outline manifest lists `jobs[]` with the actor each
  serves and `shapes[].jobs`; two or more jobs is a bundle — C1 is asked and
  a shape must do a strict subset (`bundle-undecided`, `bundle-unsplit`).
- The picker stands on its own: its prompt carries the situation and the
  recommendation with its why, and option labels carry pros and cons
  (`thin-picker`, graded from transcripts).
- Partial acceptance: a question that decides several items offers accepting
  a subset or is asked per item (`all-or-nothing` in outline_lint).
- `decisions[].replaced_by`: an overridden decision names the later owner
  decision of the same kind; at most one live `shape` decision
  (`bad-replacement`, `conflicting-decisions`).

### Fixed — trace grader: clerking is not pre-writing

- A `questions.md` write in a question segment is `write-after-question`
  only when it contains the question being asked; clerking the previous
  answer before asking the next question is what the rules require.

### Fixed — question numbering

- `question-message.md` defines `Q{n} of {total-known}`: ids run on across
  rounds; the total is every earlier question plus this round's list, the
  same for every question of the round (`Q2 of 6` … `Q6 of 6`, never a running
  count). `questions_lint` checks it (`bad-numbering`).

### Changed — the outline drops at promote

- `artifacts.outline.drop-at` is `promote` (was `write-prd`); `close.drop`
  promote drops the outline with the candidates. write-prd keeps the
  outline through revise, rival drafts and readiness loops and deletes it in
  the promote change; `prd_gate.py` drops a leftover outline.

### Fixed — `python3` in skill instructions

- Skills and references tell the agent to run `python3 …` (macOS and many
  Linux setups have no `python`; walks hit `command not found`).

### Fixed — eval harness, from its first live matrix

- Question headings with a colon (`## Q1 of 4: …`) are questions for the
  simulated PM and the trace grader (Opus writes them so; the PM had answered
  `continue` 11 times).
- cursor-agent stream-json: `tool_call` and `interaction_query` events are
  normalized (reads, writes, the AskQuestion picker); the echoed prompt and
  duplicate picker events are dropped; cursor-agent is graded for the picker
  (headless print mode offers it and auto-rejects it).
- `--model default` lets the runtime pick its model; run paths are absolute
  (cursor-agent `--workspace`).
- Results record cost and token totals from runtime result events (Claude
  Code); runtimes that do not report them show "not reported".
- A planted defect counts as detected only when the flag quotes the planted
  text (`quote_has`), so a judge that fails everything does not score.

### Added — Phase 4 eval harness (PM lane)

- `scripts/eval/`: transcript normalizer (Cursor agent transcripts, Claude
  Code sessions and stream-json), `trace_grader` (two-questions,
  body-not-shown, no-picker, write-after-question, borrowed-answer;
  validator-source as a warning — a picker answer ends a question segment),
  `must_ask` (owner decisions put to the owner), `artifact_grader` (lane
  validators), `planted` (judge-only defects), `simulated_pm` (recommend /
  scripted), headless runners for `claude` and `cursor-agent`, and
  `run_evals.py` (`run`, `planted`, `grade-transcript`, `report`).
- `evals/`: a throwaway workspace mounted like launchpad mounts skills, two
  outline cases, and four planted defects (stands-but-changed,
  system-success, undeclared-flow, missing-exposure) that stay lint-clean.
- `tests/test_eval_harness.py`; prove runs it and re-checks the planted
  defects stay lint-clean.

### Added — lanes, decision ownership and a shared manifest spine

- `delivery-contract.yaml`: `lanes` (pm, spec, implement, ops; personas are
  existing `roles`; judge per lane), `decision_kinds` (owner persona, lane,
  `ask: always | on-fail`), shared `manifest` vocabularies, and a `handoff`
  envelope. `stamp.fields` gains `lane`; `records.question.fields` gains
  `applies-to`.
- `workflow.yaml`: every skill node carries `lane`. run-readiness `pass` now
  goes to write-prd (promote or rival) and write-prd gains `promoted` →
  prd-pr-action, so promote is a write-prd step as the skills say.
- `delivery-contract.lock.json` + `scripts/gen_contract_lock.py`: a
  stdlib-readable mirror of the contract and workflow for the runtime
  validators; prove fails when it is stale.
- `scripts/prayog_manifest.py`: one shared parser, contract lookup, stamp,
  handoff and ownership checks. outline_lint, prd_lint, readiness_lint,
  questions_lint and prd_gate use it; no validator parses or copies a
  vocabulary on its own.
- One ownership rule for every lane: `unasked-owner-decision` (replaces
  `decided-for-pm` and `unasked-pm-decision`). PRD decisions carry `kind`.
  New findings `bad-stamp-lane`, `bad-handoff`.
- `references/manifest-core.md`; lanes in `prompt-architecture.md` and
  `docs/guide.md`; every skill's stamp table names its lane.

### Removed

- `PLAN.md` (stale rc.1 wave log) and its prove checks;
  `scripts/install-engg-reviews.sh` (wrapped a script that no longer
  exists); `scripts/handoff_contract.py` and its test (no users).

### Fixed

- `tests/test_v3_workflow_contract.py` lists `ground-prd` among the v3
  skills.

### Changed — independent review follow-ups

- Turn discipline (`body-not-shown`, `no-picker`, `log-before-answer`, one
  question per message) is listed apart from validator findings in
  run-readiness and write-outline: it is judged from the transcript by
  evals, not by a file linter.
- The judge runs in a fresh context: `/run-readiness` in a new chat,
  session or sub-agent with only the artifacts (run-readiness, write-prd,
  `prompt-architecture.md`).
- Questions carry `applies_to` (candidate `n`s); an answer is folded only
  into the candidates it applies to, so a candidate-1 answer no longer
  forces a rival revise. `questions_lint` requires it.
- sign-gate's worked example uses a stamp placeholder instead of a stale
  version.

### Changed — product-free prompts and a generic data model

- `scripts/prove_product_free.py` + `tests/product-terms.txt`: skill prompts
  may not contain product, programme or organisation terms or real
  initiative ids. Examples use placeholders.
- Vocabulary: "user" / "user-visible" instead of a web-only actor; omitted
  actors drawn from several domains.
- PRD manifest: `data_flows` (to / who_can_see / retention / basis /
  decision) and `untrusted_input` (used_where / handling / decision) replace
  the web-only `visitor_text`, `device_storage`, `consent`. R7a / R7b judge
  them generically; prd_lint `data-flow-undecided`, `input-undecided`.
- Outline: `data_flows` feed the C4 must-ask trigger.
- run-readiness: `data_checks` / `input_checks` per entry; rival decisions
  the PM has not made go through `pending_decisions`
  (`unasked-pm-decision`); questions are asked like the outline — body in
  chat, picker, end turn, and the log written only with the answer
  (`log-before-answer`); a literal neutral `questions.md` example; read
  scopes forbid the skills repo's `tests/` and validator source.
- `prompt-architecture.md`: product-free rule and the domain rubric module
  design (not built).

### Changed — the readiness judge declares per item (INIT-ORANGE-013 walk)

- run-readiness judges every adjacent line, exposure and device storage of
  a candidate item by item (`adjacent_checks`, `exposure_checks`,
  `storage_check`, each with a prose id and a quote); a failed item makes H1
  critical. The H1 quote cites a prose id.
- The red-team rival names the candidate cost it removes (`removes_cost`,
  V6); the red team is kept once run; recommend reasons cite a candidate or
  row id.
- readiness_lint: `unjudged-adjacent`, `unjudged-exposure`,
  `unjudged-storage`, `honesty-overruled`, `thin-check`, `weak-rival`,
  `red-team-lost`, `unanchored-reason`. Fixtures for each.

### Changed — the question picker is required when the runtime has one

- `question-message.md`: the body is visible chat text first, then the
  picker, then end the turn; a body written only to a file is
  `body-not-shown`. run-readiness asks exactly like write-outline.
- `question-message.md`: every question calls the runtime's question tool
  (Cursor `AskQuestion`, Claude Code `AskUserQuestion`) after the chat body
  (`no-picker`). write-outline and run-readiness say so at the ask step.

### Changed — run-readiness, promote and the prd gate on the prompt architecture

- `run-readiness`: fixed sequence (read → lint → score blind → questions →
  red team → recommend → validate); new **H1 manifest honesty** row; the
  report ends with a manifest (rows with quotes, red team, recommend with
  numbered reasons). `scripts/readiness_lint.py` runs prd_lint on every
  candidate, reads questions.md, recomputes handover, and derives the next
  step (`handover-mismatch`, `lint-overruled`, `wrong-next-step`,
  `unred-teamed-prd`, `strawman-rival`, …). 17 fixtures.
- `write-prd` promote: `promote.answers` keyed by readiness reason ids;
  prd_lint checks the live PRD against the readiness manifest
  (`override-unanswered`, `promote-without-readiness`,
  `promote-recommendation-mismatch`).
- `sign-gate` prd: `scripts/prd_gate.py` reads the manifests, prints every
  refusal and the exact `drop:` paths (readiness folder, leftover
  candidates, superseded PRD). `check-stale` reads supersede pairs from
  manifests.

### Changed — write-prd on the prompt architecture (greenfield)

- `write-prd`: modes rewritten as fixed sequences (draft, revise, promote,
  revise-live) with a read scope; every decision is declared in a
  `## manifest` (id graph, negative paths, success `counted_by`, nfr
  `visitor_text`/`device_storage`/`consent`, adjacent effects, exposures,
  assumptions with `kills_shape` and `confirm_by.stage`, decisions with
  `source_stage` and `q`, challenge, `outline_questions`, promote block).
- `prd-schema.md` rewritten around the manifest.
- `scripts/prd_lint.py` rewritten from scratch as a manifest validator: no
  prose regex. Removed rules whose meaning is now judged by readiness:
  `input-shown-unsafe`, `brief-only-why`, `reinterpreted-adjacent`,
  `cross-candidate-reference`, wording-based `promote-why-empty`. New
  structural rules: `manifest-drift`, `uncovered-cap`, `negative-path-gap`,
  `decision-without-question`, `outline-answer-lost`, `bad-destination`,
  `consent-undeclared`, `adjacent-undecided`, `exposure-undecided`. No
  legacy path: a PRD without a manifest fails.
- PRD fixtures replaced (good candidate, good live, gate, cross-initiative,
  one bad fixture per finding).

### Added — one question shape for every skill

- `references/question-message.md`: the shared question body (When, A/B/C
  with pros and cons, example, recommendation and why) for every skill that
  asks the person. Every question carries the full body, not only Q1
  (`short-question`); a runtime question tool is only in addition.
- `write-outline` and `run-readiness` use it instead of their own copies.
- `scripts/questions_lint.py` validates readiness `questions.md`;
  `outline_lint.py` validates manifest `questions[]` options, pros/cons and
  recommendation why.

### Added — same outline behaviour on any capable model

- `write-outline`: fixed § Sequence (read → challenge → ask Q1 and end the
  turn → one question per turn → write → lint), § Question message template,
  § Read scope (`borrowed-answer`, ported from v0.5.6 prd-think NON-NEG 9).
  Decisions are declared in a `## manifest` json block (shapes, adjacent
  effect vocabulary, exposures, thresholds, parked, challenge, questions with
  quoted PM answers, read list, `questions-open` pause).
- `references/prompt-architecture.md`: decide → declare → validate → judge,
  the pattern every lane follows; validators check structure, never prose.
- `challenge.md`: must-ask triggers read from those fields (C3 shapes, C5
  non-`stands` effects, C4 exposures, C6/C7 thresholds); answering one for
  the PM is `decided-for-pm`.
- `scripts/outline_lint.py`: validates the manifest with `json.loads` lookups
  (`decided-for-pm`, `asked-without-answer`, `questions-open`,
  `borrowed-answer`, `parked-without-owner`, `bad-manifest`). 15 fixtures.
- `write-prd` refuses `outline-not-ready` and limits its read scope;
  `run-readiness` limits its read scope.

### Added — PM-lane judgment as lint (INIT-ORANGE-009/010 walk)

- `prd_lint.py`: `success-is-output` (success counts what the system did,
  not the actor), `kill-assumption-after-gate` (a checkable kill fact with
  evidence `none` must be confirmed by the prd gate or name a spike),
  `brief-only-why`, `reinterpreted-adjacent` (a "read as" on another PRD's
  line needs its owner's confirmation), `summary-too-long`, and
  `cites-superseded-prd` (FAIL when a live PRD of another initiative
  supersedes the cited PRD; WARN when only a candidate does). A confirm-by
  that names promote now holds whatever the evidence.
- `prd-schema.md`: `assumed` vs `none` evidence defined; adjacent-line
  verdicts (stands / reversed / reversed in part / amended / read as).
- `checks.md`: R8 kill-assumption timing, R15 actor-not-system count, V2
  reinterpretation and in-flight supersedes, rules 6–7 (brief is not a
  reason; lint is evidence).
- `challenge.md`: C1 shape verdicts reason about the job; C6 routes checkable
  kill facts to a spike before the prd gate; a PM choice is asked, not parked.
- `sign-gate` refuses dropping a superseded PRD while another live PRD
  builds on it; `check-stale` reports cites-superseded PRDs.
- Fixtures and prove checks for each rule; adversarial evals.

### Added — PM-lane depth (v0.5.6 practices as modules)

- `write-outline/references/challenge.md`: C1–C7 challenge (job not solution,
  why now, solution-vs-job fork, actors, adjacent PRDs, kill assumption,
  measurable success). New outline sections `why-now`, `kill-assumption`,
  `adjacent`, `challenge`. One question per turn.
- `write-prd/references/prd-schema.md`: ids (CAP/REQ/J/CTR/OQ/A/D) and depth
  sections `why-now`, `success-measure`, `capabilities`, `negative-paths`,
  `contracts`, `nfr`, `assumptions`, `decisions`. Refuses
  `outline-content-lost` and `unrecorded-promote`.
- `run-readiness/references/checks.md`: blind R1–R15 delivery bar (from
  `prd-quality`) and V1–V6 consistency (from `validate-requirements` 3, 5, 7,
  11, S2, S3). Handover yes = zero material FAILs and zero Critical. Refuses
  `strawman-rival`. States that it overrides grilling's frontier rounds.
- Prove checks and adversarial evals for each of the above.
- `run-readiness` V3 vague-word list (weak modals, unbounded speed/size, escape
  hatches, unmeasurable qualities, either/or results, dangling references).
- `write-prd` compact form for small initiatives (one repo, no new boundary, no
  new stored/sent data, no reversed adjacent line): headings stay, N/A areas
  share one line of why.
- `scripts/prove_stamps.py` in `prove.sh`: a skill's `skill-version` must name
  the release it last changed in (stamp value ignored when comparing), and an
  unreleased change must stamp the next rc.

- `write-prd`: closing an `OQ-*` on revise replaces every citation
  (`dangling-id`); candidates are self-contained (`cross-candidate-reference`);
  `decisions.source` names stage + question title, never a bare `Q{n}`.
- `prd-schema`: `assumptions` carry `confirm-by` when evidence is `none`.
- `write-outline`: a parked check names who confirms, by when, and what
  happens if the answer is no (`parked-without-owner`).
- `run-readiness` V5: closed ids, other candidates, walk-time papers.
- `scripts/prd_lint.py` (stdlib): dangling ids, cross-candidate references,
  bare `Q{n}` sources, unconfirmed assumptions, missing sections. Cited by
  `write-prd` and `run-readiness`; good/bad fixtures in `prove.sh`. Ids from
  another PRD must be written in full (`INIT-ORANGE-005 REQ-02`);
  `unqualified-external-id` flags short forms.

- Walk 007/008 (Claude vs Cursor) fixes:
  - `prd_lint.py`: `input-shown-unsafe`, `assumption-open-at-gate` (`--gate prd`),
    `assumption-without-status`, `promote-why-empty`, `override-unanswered`,
    `missing-challenge`, `missing-supersedes`; per-rule bad fixtures in `prove.sh`.
  - `prd-schema`: `summary` (≤10 lines), assumption `status`, promote row names
    the readiness recommendation, C1–C7 challenge table in `decisions`,
    waiting state + bound, as-text rule for visitor input, device-storage
    consent, outcome-not-acceptance success, non-circular why-now, `supersedes`.
  - `run-readiness` checks: R1 circular why-now, R4 waiting, R7a input shown
    back, R7b device storage, R15 outcome; numbered recommendation reasons; lint
    findings are evidence a table PASS cannot overrule.
  - Supersede lifecycle: contract `supersedes-field`, `close.drop.prd-gate`
    gains `superseded-prd`; `sign-gate` drops it and refuses open gate-due
    assumptions; `check-stale` reports superseded pairs;
    `fold_acceptance.drop_superseded` + prove_close test. `sign-gate`,
    `check-stale` stamp `3.0.0-rc.6`.

### Fixed

- Stamp drift: build-wave, close-wave, review-code, review-learnings,
  review-spec, sync-tickets, write-tests, check-stale, eval-skill, triage-item,
  write-spec now stamp the release they last changed in. write-outline,
  write-prd, run-readiness stamp `3.0.0-rc.6` (unreleased).

## [3.0.0-rc.5] — 2026-12-01

Pre-release on `contract-v3`. Does not move rc.1–rc.4. PM quality vs PE spec-lane grounding.

### Added

- `/ground-prd` on each service after the prd gate: as-built map, in/out, product questions back to PM.

### Changed

- `/write-prd` **revise** folds answered questions into the latest `{n}`. `{n}` is a rival product shape, not a revision number. `n+1` is a red-team rival, never a place to store answers. Never `n=5`. Promote applies those answers into the live PRD. Lone-candidate promote is `unred-teamed-prd` unless `red-team: skip`. **revise-live** folds PE WHAT answers into the promoted PRD.
- `/run-readiness` is a **product-manager** skill (quality on meta: structure, grill, red-team, catalogue seams). Exhausts the blocking frontier, clerks `answer` into `questions.md` (chat-only clerk is a failed run), then recommends revise — not `n+1` to fold. After handover yes on one candidate, compose [virtual-product-factory `@red-team`](https://github.com/vshrinath/virtual-product-factory/blob/master/skills/red-team/SKILL.md) (MIT). As-built mapping is `/ground-prd`.
- `/write-spec` refuses `ungrounded-prd` and a PRD that exists only in the service clone.
- `/triage-item` stamps tech-lead on daily kinds in a service repo. `/check-stale` stamps the gate's decider.

## [3.0.0-rc.4] — 2026-12-01

Pre-release on `contract-v3`. Does not move rc.1–rc.3. PRD candidates + readiness eval; community `grilling` is compose, not a remount of `/prd-think`.

### Added

- Candidates at `docs/prd/{id}/{n}.md` (`n-max: 4`). Live PRD only after PM promote.
- `/run-readiness` handover: recommend next round or named `n`. Questions require options + recommendation.
- `/sign-gate` prd refuses `unpromoted-prd` and `unanswered-blocking-question`.
- `/write-prd` `n>1` and promote refuse unanswered blocking questions; PM fills `questions.md` after `/run-readiness` stops.
- When community `grilling` is installed, `/run-readiness` starts that interview (options, example, pros/cons, recommendation with why) and clerks answers into `questions.md`.
- `/write-prd` promote emits a v3 `handoff.forge` (`title`, `body-from` the live PRD, `includable`). `/review-spec` and `/close-wave` emit the same style for spec and wave PRs. `/commit-workspace` stages only that allowlist so harness/pin files stay unstaged. Forge envelopes are `sdd-delivery/v3`. No git `pr-body.md`; PR description is evidence-off-tree.
- Forge **asks** with one **ready** PR (`draft: false`). `prd-mark-ready` / `spec-mark-ready` / `wave-mark-ready` are gone. `/sign-gate` still refuses a hand-made draft. PRD open stays `explicit`; spec/wave stay `automated`.

## [3.0.0-rc.3] — 2026-11-30

Pre-release on `contract-v3` (not `main`). Does not move `v3.0.0-rc.1` or `v3.0.0-rc.2`. Pin this tag for new programmes after Mandate W2; live mandate-sandbox stays on rc.1 until re-apply.

### Added

- Last `/sign-gate` folds `{id}` tests into `tests/acceptance/{area}/` and drops walk-time papers from `develop`. PRD leaves at initiative closure. No `/purge` skill.
- LEARN clerk at `docs/records/{id}/learnings.yaml`; `/eval-skill`; `/review-learnings`; canary (in-flight keep stamp, new items use the recorded pin).
- `records.online-signal` schema (Mandate W8 socket; no DORA UI).
- Clean tree: frozen `skills/{requirements,development,engg-reviews}/` removed from this pin (they remain on tag `v0.5.6`). Profiles list v3 names only.

Human guide: [`docs/guide.md`](docs/guide.md).

## [3.0.0-rc.2] — 2026-11-30

Github-profile walking skeleton: nine kinds, work-manifest, record schemas, Claude Code frontmatter, `docs/guide.md`. Frozen v0.5.6 packages stay on disk.

## [3.0.0-rc.1] — 2026-11-30

First `sdd-delivery/v3` walking-skeleton pin. Mandate W1–W2 can use this tag.

## [0.5.6] — 2026-09-28

### Added

- **`profiles/rust-device.yaml`** — SDD harness layout for long-running Rust
  device daemons (`crates/` source roots). Used by DriveStream Keystone
  (`autrio10x/keystone`) with `rust-device-rules` / `rust-device-foundation`.

## [0.5.5] — 2026-09-07

### Breaking

- **WorkManifest live prove floor** — when `live.applicable: true`, `covers`
  must include ≥1 `CAP-{nn}` and/or `J-{nn}` (REQ-only covers fail), and
  `fixtures` must be a non-empty path list. `CAP`/`J` ids are **exactly two
  digits** (`J-01` ok; `J-1` / `J1` / `CAP-1` rejected). Remounted programmes
  must re-validate open live waves with the pinned
  `scripts/workmanifest_contract.py`.
- **Engg product questions** — `Q-NN` renamed to **`PQ-*`** (in-flight engg
  maps need rename or regenerate).
- **Spec-draft D1b** — open `IM-{nn}` with `Blocking: yes` fails closed for
  Gate 1 / coding-readiness.

### Added — Quality confidence ladder (upstream)

- Ladder SSOT: [`references/quality-confidence-ladder.md`](references/quality-confidence-ladder.md)
  (unit → capability → journey; real infra; fixtures; human look-ats).
- Fixture contract: [`references/live-fixture-contract.md`](references/live-fixture-contract.md).
- WorkManifest live fields: `covers` may list `CAP-{nn}` / `J-{nn}` / `REQ-*`;
  optional `dependencies` / `human_observations`; forbid log-only sole evidence.
- Profile layout key **`fixtures_dir: tests/fixtures`** on all product profiles.
- Coverage query: `--capability` / `--journey` for overlap checks.

### Changed

- Requirements / spec / plan / pre-implement / loop-spec / ground / handoff
  carry capability and journey as **separate prove rungs**; P15 co-ships
  fixture packs; `wave-accepted` acks look-ats. No `/verify` pass skill.

## [0.5.4] — 2026-09-02

### Added — Think-first PM lane (authoring + scoring)

- **`/prd-think`** — grill brief → domain model → red-team → candidate PRD
  under `{reports_dir}/{INIT}-prd-think(-N).md`. Authors only; never scores.
- **`/prd-quality`** — blind score ≥2 PRD files against the delivery bar;
  Handover (`yes` = zero material FAILs) is the promote signal.
- Prompt packages + references for both skills under `skills/requirements/`.
- Operator guide: [`docs/pm-lane-think-first.md`](docs/pm-lane-think-first.md).

### Changed — meta-pm profile

- `profiles/meta-pm.yaml` lists `prd-think` and `prd-quality` as
  **authoring/scoring** skills (not workflow nodes).

### Deprecated

- Community **awesome-copilot `/prd`** outline-fill path — superseded by
  think-first. Remove `community_skills: prd` from meta harness pins when
  bumping to this release.

## [0.5.3] — 2026-08-22

### Added — Harness profiles for new lab stacks

- `profiles/edge-inference-engine.yaml`
- `profiles/android-kotlin.yaml` (Gradle `app/src/` source roots)
- `profiles/ios-swift.yaml` (Tuist `Sources/` source roots)

Same-wave with launchpad **v0.5.36** config-scalable stacks.

## [0.5.2] — 2026-08-13

### Fixed — WorkManifest `files[].path` is an exact literal

- `scripts/workmanifest_contract.py` no longer treats `[` / `]` as glob
  characters. Bracketed path segments are ordinary filename characters
  (consumed via direct path APIs, never glob-expanded). Glob wildcards `*`
  and `?` are still rejected, as are absolute paths, `~`, and `../`.
- Plan check P16 PASS requires `scripts/workmanifest_contract.py` to exit 0
  on §9 — a checklist tick without that run is not P16.

### Fixed — Meta service catalog is org-suffixed without tenant hardcoding

- `/prd-impact-map` (and sister readers) resolve **one** catalog under
  `<client>-meta/config/`: prefer `service-catalog-<org>.yaml` when org is
  known (unique `governance-<org>.yaml` suffix); otherwise exactly one of
  `service-catalog.yaml` or `service-catalog-*.yaml`. Fail closed on zero or
  multiple matches. Never hardcode a tenant org.
- Prompt package `prd-impact-map` bumped `1.3.0` → `1.4.0`.

## [0.5.1] — 2026-08-12

### Fixed — Pin-root `references/` path contract for remounted skills

- Skill packages no longer cite pin-root contracts via `../../../references/…`
  (pin-layout-only; breaks under Launchpad `.harness/skills/<skill>/` and other
  runtimes) or bare `references/<pin-file>.md` (ambiguous with skill-local
  `references/`).
- **SSOT stays** pin-tip `references/`. From skill packages (source or hub),
  cite `prayog-skills/references/<file>.md` (Launchpad mounts the pin at
  `prayog-skills/`). Skill-local helpers remain `references/<local-file>`.
- Documented in `docs/overview.md`, `docs/for-launchpad.md`,
  `docs/for-gateflow.md`. `scripts/check_consistency.py` fails closed on the
  old relative/bare forms and resolves remount-path markdown links to pin
  `references/` when checking inside this repo.
- Do **not** copy pin `references/` to consumer-repo root.
- Prompt package revisions bumped for packages whose templates/fixtures changed.

## [0.5.0] — 2026-08-11

Promoted to stable from the `0.5.0-rc.2` tip family (`features/rc-2`) after
dogfooding a full initiative end-to-end (feasibility → Accepted TDD/ADRs →
implementation plan → wave execution → ground reports → learning-extract) on
wave-acceptance semantics across three consuming repos. All changes below
previously shipped incrementally under `v0.5.0-rc.2` retags; this tag is the
same content, promoted rather than re-authored. Programmes pinned at
`v0.5.0-rc.2` should retarget `agent_skills.ref: v0.5.0`.

### Added — Live-verify coverage marker, as-built split, optional codegraph tool contract

- **Live-verify coverage lives at the source, not in a growing `tests/README.md`.**
  New `references/live-verify-coverage-contract.md`: a stack-agnostic, literal
  text marker (`prayog:covers: REQ-*`) self-declared inside any
  `live_verify_dir` artifact — code comment or markdown runbook alike —
  resolved via the plan's own `files[]` paths, never by parsing `command`.
  `spec-implementation-plan` P15 now requires an explicit overlap check
  (`scripts/verify_coverage_query.py`) before declaring a new FILE, with a
  third worked example showing the extend-not-duplicate path; P9 no longer
  accepts a `tests/README.md` edit as satisfying live-verify coverage.
  `scripts/workmanifest_contract.py` optionally cross-checks the manifest's
  `verification.live.covers` against the artifact's self-declared marker
  when a workspace root is supplied (`--base-path` / `base_path=`) — omitted
  by default, so every existing invocation is unaffected.
- **`implementation-status.md` splits by initiative — nothing deleted, growth
  bounded.** New per-initiative `KEEP` file
  `Implementation-Status-{INIT}.md` (written once, stops growing once that
  initiative's waves close); the shared `implementation-status.md` shrinks to
  one row per capability, overwritten in place, never appended — same
  "supersede, never rewrite" discipline this repo already uses for
  `Ground-Report-*-W{N}.md`, applied to a `KEEP` artifact. Both new file
  kinds get explicit `KEEP` classification in `artifact-write-contract.md`
  and an explicit refuse-list entry in `purge-initiative-artifacts-app` —
  closing a pre-existing gap where neither `implementation-status.md` nor
  `tests/README.md` was formally classified at all.
- **Optional codegraph tool contract**, promoted out of the `engg-reviews`
  adjunct pack to a shared `references/codegraph-tool-contract.md`: interface
  (`ensure_graph`/`query`/`path`/`explain`/`freshness`), freshness/edge-confidence
  discipline, and degraded-mode fallback — a `Tool`, never `Forge`, never a
  dependency for any packaged skill to function. Five mainline skills
  (`initiative-feasibility`, `spec-draft`, `spec-implementation-plan`,
  `ground-spec`, `pre-implement`) gain one optional NON-NEGOTIABLE bullet +
  Inputs row each: prefer the provider when available, always fall back,
  never block or change outcome selection on its absence.
  `references/forge-side-effects.md` formalizes the shared
  `signals.codegraph_provider` / `signals.grounding_depth` shape.
  `docs/for-gateflow.md` adds a partner-only note describing Gateflow's own
  `AdapterSlotKindType`/`SlotValidator` (ADR-003/006) as the natural
  integration point if Gateflow's team chooses to build this — explicitly
  not a prayog-skills deliverable, and explicitly warns against ever marking
  the adapter required in `SlotValidator`, which would turn an intentionally
  optional Tool into an accidental hard gate.
- New scripts: `scripts/verify_coverage_query.py` (read-only, stdout-only
  query over self-declared coverage — no "current listing" file to keep in
  sync, ever). New tests: `tests/test_verify_coverage_query.py`, coverage
  cases in `tests/test_workmanifest_contract.py`.
- Prompt packages: `spec-implementation-plan@1.7.0`, `initiative-feasibility@1.4.0`,
  `spec-draft@1.4.0`, `ground-spec@1.4.0`, `pre-implement@1.8.0` (MINOR —
  additive optional guidance); `purge-initiative-artifacts-app@1.1.1` (PATCH).

### Added — Required codebase grounding for ADR drafting (product-feature-leakage fix)

- **`spec-technical-review` must ground every `NEW-ADR` finding in the actual
  codebase before classifying or drafting it — not just trust feasibility's
  `ALTERNATIVE:` text.** New NON-NEGOTIABLE 11/12: verify and extend the
  finding's Code evidence via a codegraph query (when available, per
  `references/codegraph-tool-contract.md`) or a direct `source_roots` read
  otherwise — the tool is optional, the grounding activity is not. T2
  Analyze and T3 Design (`SKILL.md`) and checks T1/T3 (`references/checks.md`)
  now require this evidence explicitly, and the ADR qualification rubric
  gains a concrete test: criterion (3) ("a real trade-off exists") requires
  naming the actual system-behavior difference between options, grounded in
  code — a choice where every option produces identical runtime behavior is
  not `ADR_REQUIRED`. `references/adr-template.md`'s "Options considered"
  section now instructs dropping/annotating any option the grounding or the
  spec's own exclusions already foreclose, so a technically-dead option never
  reads as a live peer choice.
- **`initiative-feasibility`'s ADR traceability row (F13) gains a required
  Code evidence column** — the specific module/file path this stage's own
  F1/F2 baseline found relevant to the alternative, not blank when something
  was found. `spec-technical-review` re-verifies and extends this column
  rather than trusting it as-is, closing the gap where an `ALTERNATIVE:`
  finding could be drafted from prose alone with no code ever inspected a
  second time.
- **T12's independent re-read is now a genuinely separate pass, not a
  same-session self-grade.** `SKILL.md` T4 Execute and `references/checks.md`
  both now call for a fresh sub-task/subagent with no visibility into the
  drafting turns where the runtime supports spawning one, falling back to a
  deliberate context-reset (read the file cold, as someone else's
  submission) otherwise. The T12 check row's FAIL condition explicitly
  includes "the independent re-read flags product leakage the mechanical
  lint did not catch."
- Prompt packages: `spec-technical-review@1.4.0` (MINOR — new mandatory
  grounding step, no input/output schema change), `initiative-feasibility@1.4.1`
  (PATCH — template column addition).

### Changed — Digest simplification (walk-time ceremony removed, forge null-artifact fix)

- **`artifact.digest` is now optional except on identity-minting stages.**
  Required only on `prd-impact-map` (H1/H2), `spec-implementation-plan` §10
  (`plan_digest`), and `spec-technical-review` ADR Lint evidence. All other
  stages (feasibility, TDD, plan, pre-implement, wave-execution, ground-spec,
  learning-extract) may omit it — `artifact.path` existing at the canonical
  path is sufficient walk-time proof-of-write. Nothing in this repo's
  validators (`scripts/handoff_contract.py`) ever read the generic per-hop
  digest; only H1/H2/`map_revision` were ever compared. See
  `references/handoff-envelope.md` (Required fields, Durable identity vs
  mid-lane digests) and `references/artifact-write-contract.md` (Durable
  identity).
- **Removed self-referential "freshness table" digests** that were never
  attested by any human reviewer and were already disclaimed as non-SSOT in
  each skill's own `SKILL.md`: `initiative-feasibility` "Spec digest",
  `spec-technical-review` "Feasibility digest", and `spec-implementation-plan`
  `source_spec_digest` / `feasibility_digest` / `technical_review_digest`.
  `prd_digest`, `repo_scope_digest`, and Gate 2's `plan_digest` (§10 Approve
  attestation) are unchanged.
- **Fixed forge-skill contract gap:** `open-draft-pr` and `commit-workspace`
  had no `references/output-template.md` and no documented null-artifact
  case, unlike `create-board-tickets`. Vague "persist a durable note" prompt
  wording invited an orphan workspace file with a fabricated digest on every
  run. Both now ship an explicit template (`artifact.path: null`) matching
  `create-board-tickets`'s already-correct pattern; `check_consistency.py`
  enforces it.
- No change to `H1`–`H4`, `G1`–`G3`, `plan_digest`, ADR Lint evidence, the
  `outcome`/`next_candidates`/`human_checkpoint`/`external_action`/`forge`
  navigation fields, or any workflow transition. No canonical report file is
  removed or renamed; every stage still writes its full content — only the
  self-reported/never-verified digest line is gone.
- Prompt packages: `initiative-feasibility@1.3.1`,
  `spec-technical-review@1.3.1`, `spec-implementation-plan@1.6.1`,
  `ground-spec@1.3.1` (PATCH — wording only); `open-draft-pr@1.2.0`,
  `commit-workspace@1.2.0` (MINOR — new output-template reference).
- **Partner note (Gateflow):** if any consumer hard-validates a non-null
  `artifact.digest` on every envelope, it must be relaxed to match this
  contract before remounting this tip — see `docs/for-gateflow.md`.

### Breaking — Wave-acceptance replaces live-verify; remove `/verify`

- Checkpoint `live-verify` → **`wave-acceptance`**. `pass` = **human approved**
  for the wave tip (only approval signal). Phase-1 accept ingress: GitHub label
  `wave-accepted` (docs/contract; content skills never apply labels).
- Skill **`/verify` removed** — no content skill for live smoke; policy folded
  into `skills/development/pre-implement/references/live-smoke-policy.md`.
- Pass-2 closeout (`learning-extract` → `ground-spec`) **closes the wave**.
  `wave-signoff` = **merge/publish only** — not a second human approve.
  `human_approved` comes from `wave-acceptance`, not signoff.
- WorkManifest / plan `evidence_expected` for live intent prefers
  `wave-accepted on tip` / human wave-acceptance; optional/legacy
  `Live-Verify-*` reports are PURGE-only and not gate SSOT.
- Keep `live_verify_dir` / `tests/verify` script paths and WorkManifest
  `verify_command` field names.

### Added — ADR product-boundary lint (spec lane)

- `scripts/adr_boundary_lint.py` (+ byte-identical copies under
  `spec-technical-review` / `spec-implementation-plan` scripts) rejects REQ /
  feature prose in ADR Context/Decision/Consequences and TDD engineering
  sections; supports `--strict`, evidence digest print/verify, and `--tdd`.
- Spec lane: feasibility `ALTERNATIVE:` / F13, TDD T12 independent re-read +
  required lint evidence, plan P13 re-check, `TF-*` finding ids, tighter ADR
  template scope, and clearer `needs-input` vs `findings` outcome split.
- Consistency sync for lint copies; unit + development-stage contract coverage.

### Breaking — Stack identity equality (retagged tip)

- Rename `profiles/frontend.yaml` → `profiles/nextjs-frontend.yaml`
  (`profile: nextjs-frontend`). No `prayog_profile` aliases.
- Add `profiles/flink.yaml` and `profiles/edge-agent.yaml`.
- Remount: keep pin tag **`v0.5.0-rc.2`**, fetch retagged tip, then
  `launchpad reset-harness` → `apply-harness`. Drop harness `prayog_profile:`
  keys and any `data-platform` **stack** keys (team `data-platform-devs` is
  domain ownership, not a stack).

### Added — Durable roots, light freshness, initiative-closure purge lane

- Contract: KEEP/PURGE tables, H1–H4 / G1–G3 identities, digest recipes in
  `references/artifact-write-contract.md`; WorkManifest board longevity;
  handoff mid-lane digests are walk-time only.
- Skills: mint/cite on `prd-impact-map` / `spec-draft`; light T0 on feas / TDD /
  plan; board spend wording on `create-board-tickets` / `pre-implement`.
- New skills: `purge-initiative-artifacts-app` (eng), 
  `purge-initiative-artifacts-meta` (PM) — independent packages; **handoff-only**
  success (no `Purge-*.md` reports). Profiles list both.
- Workflow: eng then PM self-contained loops —
  `initiative-closure` → app purge → `initiative-closure-pr-action-app`
  (automated) → `initiative-closure-signoff-app` → meta purge →
  `initiative-closure-pr-action-meta` (automated) →
  `initiative-closure-signoff-meta` → `workflow-complete`. Purge once after
  all waves; no Gateflow authorize-before-delete; no per-wave purge.
- Docs: overview / for-gateflow / for-launchpad declare consumer remount duties
  (Launchpad materialize + Gateflow Enter-at are out of this repo).

### Added — Pin-declared board status hops (orch-only Forge)

- Workflow: `board-tickets-action` → `wave-in-progress-action` (`update_board_status`
  / `in_progress`, automated) → `pre-implement`; `ground-spec` →
  `wave-done-action` (`done`, automated) → `wave-signoff` (human merge).
- Contract: `update_board_status` promoted from reserved to forge `actions.enum`;
  **no** human `skills/forge/update-board-status` (AGENTS stays on forge trio).
- Orch process is pin-only (`workflow.yaml`); no off-graph status side effects.

### Changed — Spec Pass-1 always enters technical review

- Pin: `initiative-feasibility` `pass` and `findings` both route to
  `spec-technical-review` (was: `pass` → `spec-implementation-plan`).
- First human stop after automated Draft PR + orch hops is
  `technical-review-approval`; plan stays manual after PE approval.
- Fixtures / Spec Pass-1 docs / feasibility outcome rubric updated.

### Fixed — Spec Pass-1 tip hygiene

- CHANGELOG: Spec Pass-1 recorded under `[0.5.0-rc.2]` (not only Unreleased).
- `for-gateflow.md`: remove stale “closeout still Gateflow INIT” line; document
  intentional `meta_workspace` optional-in-schema + Gateflow fail-closed on
  spec start.
- `spec-implementation-plan` template/fixtures surface `meta_workspace` for
  human plan hops.

### Added — Spec Pass-1 (orchestrated draft → Draft PR → feasibility / TDD stop)

- Pin: `spec-draft`, `initiative-feasibility`, and `spec-technical-review` are
  `dispatch: orchestrated`. `spec-implementation-plan` stays `manual`; Gate 2 /
  merge / board stay human or `authorization: explicit`.
- Feasibility always enters TDD before plan (`pass` and `findings` →
  `spec-technical-review`).
- Prompt contract: shared optional `meta_workspace` (app `workspace` + meta
  checkout). All packages MINOR-bump schemas; Spec Pass-1 skills (and plan)
  surface dual roots in templates / fixtures / SKILL Inputs where applicable.
- **Intentional sharpness:** schemas keep `meta_workspace.required: false`
  (shared-dict SSOT). Gateflow **fail-closes** on empty meta checkout at
  `POST /waves/spec/start`; do not flip Pass-1 packages to `required: true`
  without a PE Decision for per-skill required overrides.
- Docs: Spec Pass-1 + remount checklist in `docs/for-gateflow.md` (and overview
  pointer). Breaking for Gateflow: `POST /waves/spec/start` Enter-at is legal
  when programmes remount this tip.

### Added — External-action `authorization` knob (`explicit` | `automated`)

- Every `external-action` **must** set `authorization` (`explicit` or
  `automated`); omission is invalid (no debt / no default).
- `automated`: ForgeClient runs when `handoff.forge` requires are complete —
  no interactive STOP. `explicit`: STOP for authorize, then Forge (previous
  behavior).
- Day-one: `spec-pr-action` + `wave-pr-action` = **`automated`**; all other
  external-actions = **`explicit`**. No merge Forge action.
- Contract: `delivery-contract.yaml` `forge.external_action.authorization`;
  consumer algorithm in `references/forge-side-effects.md`.
- Fixtures/tests/consistency enforce the field and day-one values.

### Changed — Wave Draft PR after loop-spec (Pass-1 uninterrupted coding)

- Workflow: `pre-implement.pass` → `loop-spec` → `wave-pr-action` → `live-verify`
  (was PR open before coding). Avoids mid-Pass-1 STOP before `loop-spec`.
- `pre-implement` `commit_workspace: required` — checklist on `head_ref` before coding.
- `loop-spec.pass` fills `open_draft_pr` readiness; first Draft PR view has
  checklist + code. Still no merge Forge action.
- Prompt packages: pre-implement `@1.6.0`, loop-spec `@1.5.0`.

### Added — Wave Draft-PR preparation (Initiative C1)

- Workflow: originally `pre-implement.pass` → `wave-pr-action` → `loop-spec`;
  **superseded** — see “Changed — Wave Draft PR after loop-spec” above.
- Reuses existing `open_draft_pr` / `/open-draft-pr`; **no** merge Forge action.
- `wave-signoff.pass` requires human-recorded reviewed head SHA and merge
  commit SHA; Gateflow and Forge cannot merge.
- Docs / forge policy fixture / workflow scenarios updated for `wave-pr-action`.

### Deferred — Initiative C2 (out of scope)

- Evidence probes, blocking security-gate / T13 infrastructure, and task-level
  `parallel_safe` / concurrency remain deferred pending separate
  cross-repository design. Not claimed as implemented in this remount.

### Added — Prayog-owned WorkManifest contract (Initiative B)

- Canonical contract `references/workmanifest-contract.md` with identity
  `apiVersion: prayog/v1` + `kind: WorkManifest` (immutable approved execution
  intent: epic/waves/tasks/deps/files/exit proof/wave verification).
- Registered in `delivery-contract.yaml` (`workmanifest_spec` + identity);
  board status and runtime evidence stay out of the approved manifest.
- Shared validator `scripts/workmanifest_contract.py` (CLI + importable
  `validate_workmanifest`) with fixtures under `tests/fixtures/workmanifest/`
  and `tests/test_workmanifest_contract.py`.
- Plan check **P16** WorkManifest contract validity; strengthened P4/P5/P7/P10/P15
  for objective exit evidence and unit/integration/smoke/sandbox layers.
- §9 seed uses `prayog/v1` (not `launchpad/v1`); TASK rows + verification
  coverage + live-verification intent in the plan output template.
- Workflow board prerequisite renamed to documented predicate
  `workmanifest-contract-pass` (Initiative B; wave-pr-action lands in C1).
- Prompt package `spec-implementation-plan` bumped `@1.3.0` → `@1.4.0`.
- Development-stage scenarios for vague exit, dependency cycle, missing
  file/proof/live, unit-as-live, and correct N/A-layer outcomes.
- **Consumer alignment:** `/pre-implement`, `/loop-spec`, and `/verify` consume
  the canonical WorkManifest (fail-closed preflight; dependency-ordered
  file-scoped execution with observed evidence in Wave-Execution; layer
  ownership + expected-versus-observed live evidence). `/create-board-tickets`
  validates via the shared contract and projects TASK metadata without making
  board text a second authority (Forge mutate behavior otherwise unchanged).
- Prompt packages bumped `@1.3.0` → `@1.4.0` for pre-implement / loop-spec /
  verify; create-board-tickets `@1.1.0` → `@1.2.0`.
- Docs: Gateflow must reject unsupported manifest versions and consume the
  exact pinned Prayog contract before remount; Launchpad materializes only.

### Added — Development skills remediation (Initiative A)

- Deterministic stage outcome rubrics for `spec-draft`, `initiative-feasibility`,
  `spec-technical-review`, `spec-implementation-plan`, `pre-implement`,
  `loop-spec`, `verify`, and `ground-spec` (existing vocabulary only).
- Product vs architecture boundary: spec owns observable `REQ-*`; ADRs bind to
  approved REQs; new check **T12** Product-boundary integrity.
- Ground findings namespace **`GF-*`** (no longer reuse feasibility `FF-*`);
  ground checks **G1–G10**; canonical implement-lane artifacts
  `Pre-Implement-*`, `Wave-Execution-*`, `Live-Verify-*`.
- Content/Forge cleanup: no per-TASK commits in `loop-spec`; `pre-implement`
  is gate-only (never opens a branch or implements product code).
- Semantic routing fixtures: `tests/fixtures/development_stage_scenarios.json`
  + `tests/test_development_stage_contract.py` (contract-policy, not LLM
  behavioral guarantee).
- Prompt revisions bumped for affected development packages.
- **Migration:** remount requires a new tag/pin. Open initiatives keep their
  pinned behavior until explicit remount; migrated initiatives rerun from the
  earliest materially affected stage. Forge authorization unchanged in A/B.

### Added — Co-ship live-verify scripts (human executes)

- Plan check **P15**: new/material product surface ⇒ same wave ships unit TEST
  **and** FILE under `live_verify_dir`; `verify_command` is live script entry
  (not unit / `make test` / bare N/A when P15 applies).
- `/loop-spec`: implement verify FILEs; run check+unit only; handoff lists human
  `{verify_command}`; never live verify as skill success.
- `/pre-implement`: gate requires co-shipped live path when P15 applies; human
  live-verify stub on checklist.
- Verify policy: unit = agent bar; live script = human at checkpoint
  `live-verify`; `/verify` stays `dispatch: manual` (optional).
- Docs: `overview`, `for-gateflow`, README ladder.
- Prompt packages bumped `@1.1.0` → `@1.2.0` for plan / pre-implement /
  loop-spec / verify.

### Changed — Pass-1 live-verify stop + learning-extract closeout

- Checkpoint ids ≡ purpose: `gate-1` → `prd-impact-acceptance`, `gate-2` →
  `coding-readiness`, `wave-human-decision` → `wave-signoff`. Labels unchanged.
- Pass-1: `loop-spec.pass` → `live-verify` → `wave-awaiting-closeout` (park).
- `verify` is `dispatch: manual`; optional path `verify` → `learning-extract`.
- New orchestrated skill `learning-extract` (MD + YAML fence, `L-*` taxonomy) →
  `ground-spec` → `wave-signoff`. HOW: H1–H6 (worker ingest; no skill HTTP).
- App profiles include `learning-extract`.
- Docs Option A: `docs/` orientation (`overview`, `for-launchpad`, `for-gateflow`,
  `id-map`); engg-reviews plan under `skills/engg-reviews/`.

### Changed — Retire `/board-seed`; single `/create-board-tickets` after merge

- Removed content skill `skills/development/board-seed/`.
- Workflow: `spec-merge` → `board-tickets-action` (`forge.action: create_board_tickets`)
  → `pre-implement`. Human runs `/create-board-tickets` (preflight + confirm + seed).
- Profiles: dropped `board-seed` from `development_skills`; `forge_skills` on all
  profiles including `meta-pm`.
- `create-board-tickets` absorbs merge-gate / board-bind / §9 preflight formerly
  in board-seed.

### Added — Forge pin + handoff readiness + human forge skills

- Merged former `forge-producer-rules.md` into `forge-side-effects.md` (**Content producers**).

- Pin `forge.commit_workspace` on every content skill; `forge` on
  `prd-pr-action` / new `spec-pr-action` (`action: open_draft_pr`, projection
  labels, `requires`). Spec `pass` → `spec-pr-action` → feasibility.
- Handoff optional `forge:` instance payload (pin wins policy; skill fills
  slots). Content skills do not treat local CLI as success; recommend
  `/open-draft-pr`, `/commit-workspace`, `/create-board-tickets`.
- Human forge skills under `skills/forge/` (parity with Gateflow ForgeClient):
  `commit-workspace`, `open-draft-pr`, `create-board-tickets` — not on graph
  `outcomes`; `disable-model-invocation: true`. Prompt packages `@1.0.0`.
- Content prompt packages bumped `@1.0.0` → `@1.1.0` (forge awareness stanza).
- SSOT: `references/forge-side-effects.md` (includes **Content producers**),
  `delivery-contract.yaml` `forge:`, `tests/fixtures/workflow_forge_policy.json`.
- Demix: content skills no longer execute forge via local CLI; they fill
  `handoff.forge` and recommend forge skills. Board seeding is forge-only
  (`/create-board-tickets`); former content `board-seed` removed.

### Changed — Derive `human_checkpoint` from pinned `workflow.yaml`

- `human_checkpoint` means the resolved next node’s `type` is `human-checkpoint`,
  not “artifact deserves review.” Producers derive `next_candidates` +
  `human_checkpoint` from pinned `workflow.yaml` for `(stage, outcome)`.
- SSOT: `references/handoff-envelope.md` (**Derive from pinned workflow**).
- All 13 packaged skills / prompt templates updated; implement-lane contrast
  examples (`pre-implement`/`pass`→`false` vs `ground-spec`/`pass`→`true`).

### Changed — Orchestrator baton dual-write (`handoff_path`)

- Prompt packages and `SKILL.md` Workflow handoff sections require writing the
  durable `handoff:` envelope to the bound `{{handoff_path}}` baton (in addition
  to the workspace skill artifact). Fixes Gateflow BOUNDINPUT empty-baton
  fail-closed when templates only “preferred” that path for read.
- SSOT: `references/handoff-envelope.md` (Orchestrator baton) +
  `references/prompt-package-contract.md`. Consistency checks forbid the old
  Prefer-only wording.

### Added — Skill prompt packages (INIT-PRAYOG-SKILLS-003-PROMPTS)

- Per-skill **prompt packages** for every skill under `skills/requirements/`
  and `skills/development/` (**13/13**): `prompts/{template.md,schema.yaml,fixtures/}`.
- Coverage is **directory inventory** — independent of workflow `dispatch`.
  `skills/engg-reviews/` remains out of scope.
- Shared v1 variables (normative `required`): `ticket`, `initiative`,
  `handoff_path`, `workspace`, `skill_id`. Simple `{{var}}` only.
- Semver `revision` in `schema.yaml`; outcome consumers return
  `prompt_id` + `prompt_revision` (runtime bind/render = BOUNDINPUT later).
- Contract surface: `references/prompt-package-contract.md`,
  `scripts/prompt_contract.py`, `tests/fixtures/prompt_inventory.json`,
  `tests/test_prompt_contract.py`, consistency check
  `check_prompt_package_surface()`.
- **Eval before promote:** golden fixtures green + CHANGELOG lists
  `prompt_id@revision` + consistency/unittest pass.
- Initial revisions: all packages `@1.0.0`
  (`validate-requirements`, `review-findings`, `update-documents`,
  `prd-impact-map`, `spec-draft`, `initiative-feasibility`,
  `spec-technical-review`, `spec-implementation-plan`, `board-seed`,
  `pre-implement`, `loop-spec`, `verify`, `ground-spec`).

### Added — ID coherence, artifact write contract, review briefs, board TASK linkage

- **`references/id-conventions.md`** — Product (`CAP`/`REQ`/`CTR`/`OQ`),
  process (`VF`/`FF`/`CHG`/`PQ`), delivery (`INIT`/`EPIC`/`W`/`TASK`);
  `REQ-*` canonical (legacy `FR-*` alias); handoff blockers use stable ids.
- **`references/artifact-write-contract.md`** — One canonical path per artifact
  kind; overwrite + in-file revision; forbid `*-revN` / `*-v2` siblings.
- **PM:** canonical `Validation-Report-{INIT}.md` /
  `Resolution-{INIT}.md`; stable `VF-*` findings; decision-brief
  `review-findings`; `CHG-*` linked to `VF-*`.
- **Dev:** spec/plan/ground cite `REQ-*`; plan TASK **implements** `REQ-*`
  (no shadow `REQ-W*`); §9 + board-seed list TASK ids on wave bodies;
  `loop-spec` binds TASK + structured failure blockers.

### Added — Workflow dispatch policy + human-checkpoint purpose (INIT-PRAYOG-SKILLS-002)

- **`dispatch`** on every `type: skill` node in `workflow.yaml`:
  `manual` | `orchestrated` (rc-2 v1). Default policy: nine upstream skills
  `manual`; wave lane (`pre-implement`, `loop-spec`, `verify`, `ground-spec`)
  `orchestrated`. Flip any skill later by editing YAML + policy fixture.
- **`purpose`** required on every `type: human-checkpoint` (intent slug).
  Mechanism remains `human-checkpoint` — **`type: gate` is forbidden**.
- `delivery-contract.yaml` documents enum, schema default (missing → `manual`),
  consumer algorithm, and principle **`invocation-mode-is-not-an-exemption`**
  (human `/skill` and AgentRunner share workflow + delivery legality).
- `references/handoff-envelope.md` — resolve/stop/dispatch rules; 
  `next_candidates` never authorize invoke.
- `tests/fixtures/workflow_dispatch_policy.json` — editable policy SSOT for CI.
- Contract tests + `scripts/check_consistency.py` assert dispatch/purpose.

### Changed

- SDD skill `## Workflow handoff` sections defer transitions to pinned
  `workflow.yaml` (no divergent hardcoded edges).
- Consumers must **not** hardcode skill-id allowlists; read pinned workflow.

### Pin guidance

- v0.4.3 pins without `dispatch` → treat as `manual` (fail closed for
  orchestration). Upgrade pin after release tag for wave auto-dispatch.
- Prompt packages ship on the **`v0.5.0` family**. Automated consumers
  resolve briefs from the pin; missing/invalid package → **fail closed**.
  Humans may freeform.
- Before pin/tag promote of prompt revisions: fixtures green, checklist, and
  CHANGELOG `prompt_id@revision` entries.
- engg-reviews PE pack remains adjunct (`engg-reviews/v1`) — not part of
  this delivery-contract change.

---

## [0.4.3] — 2026-07-14

### Added — SDD delivery contract (Gate 1 / Gate 2) and `/board-seed`

- Root `delivery-contract.yaml` and `workflow.yaml` — portable skill chaining;
  every skill emits the shared persistent handoff envelope.
- **Gate 1 (meta):** `/prd-impact-map` revisioned artifact, Draft-PR readiness
  handoff, PE-controlled pending/blocked/LGTM labels.
- **Gate 2 (app):** Draft spec PR + labels (`spec-pending`, `spec-lgtm`, …);
  full package on head before PE unlock; Approve attestation body in
  `spec-implementation-plan` §10.
- **`/board-seed`** — stack-agnostic post-merge board seeding (governance board
  binding, EPIC + wave sub-issues on org Project). On all app profiles;
  `workflow.yaml` `board-seed` is `type: skill`.
- Delivery contract `profiles: [app]` token for Gate 2 on any non-meta-pm stack.
- `pre-implement` / `loop-spec` block coding until spec merge with `spec-lgtm`
  and board-seed complete.
- Feasibility, TDD, planning, and pre-implement templates carry freshness and
  command contracts; CI validates handoff/ripple fixtures.

### Changed

- `spec-draft` mirrors the PM lane (local slice → readiness handoff → Draft PR
  after explicit authorization); fails closed on stale/unapproved handoffs (D1–D12).
- Downstream eng skills keep Draft PR + `spec-pending` through planning;
  **`spec-lgtm`** only after full package.
- `spec-implementation-plan` delegates post-merge seeding to `/board-seed`;
  §9 `target.project` must match `governance.project_board.name`.
- `update-documents` separates Resolution and Ad-hoc modes; new semantic
  choices route back to `review-findings`.

### Fixed

- **ADR lifecycle** — `/spec-technical-review` creates Draft ADR files under
  `{adr_dir}`; TDD §4 is an index. PE acceptance before planning; P12/P13
  verify Accepted ADR files (no obsolete promotion tasks).
- Technical-review T1–T11 refs; WorkManifest P14 / `spec_path`; wave ordering
  (grounding before human approval); verify-policy layout defaults.

---

## [0.4.2] — 2026-07-09

### Added — `profiles/meta-pm.yaml` for launchpad PM harness lane

- **`profiles/meta-pm.yaml`** — declares `requirements_skills` for meta workspace
  (`validate-requirements`, `review-findings`, `update-documents`, `prd-impact-map`)
  and PM layout paths (`prd/`, `prd/reports/`).
- **`scripts/check_consistency.py`** — validates `requirements_skills` entries resolve
  under `skills/requirements/`.
- **`profiles/README.md`** — documents meta-pm profile for harness consumers.

---

## [0.4.1] — 2026-07-08

### Fixed — ADR promotion gap between `/spec-technical-review` and `/spec-implementation-plan`

Draft ADRs written in TDD §4 were not being promoted to Accepted files in
`{adr_dir}` after PE sign-off. No skill enforced the promotion step, so
`docs/specification/adr/` remained empty even after PE Approve. Downstream
skills (`/pre-implement`, `/ground-spec`) read from `adr_dir` and silently
consumed nothing.

Root cause: responsibility for promotion was delegated to "PE or human" in
`spec-technical-review` with no corresponding TASK template, check, or file
format in `spec-implementation-plan`.

#### `spec-implementation-plan/references/checks.md`
- **P12** — strengthened: now requires a pre-W0 `TASK-SPEC-ADR-NN` per
  `NEW-ADR` that produces a file at `{adr_dir}/adr-NNN-{slug}.md`; §0
  "Resolved ADRs" must link to `adr_dir` file paths, not TDD section refs;
  explicit **FAIL** if `NEW-ADR` findings exist but no `adr_dir` file is
  created or planned.
- **P13** — strengthened: now requires PE sign-off to be `[x] complete —
  {date}` (not merely "stated"); explicit **FAIL** if TDD Status field still
  reads `Draft` when the plan runs.
- **Title** — corrected file heading from `P1–P12` to `P1–P14`.

#### `spec-implementation-plan/SKILL.md`
- **T3 Plan** — now specifies a mandatory pre-W0 `TASK-SPEC-ADR-NN` for each
  TDD §4 draft ADR: promote to `{adr_dir}/adr-NNN-{slug}.md` with status
  Accepted, PE name, and date.
- **Prerequisite** — added explicit prose explaining that PE GitHub Approve has
  no automatic signal to the skill chain; the dev must commit an updated TDD
  Status field (`Accepted — @{pe-name}  {date}`) to the spec branch before
  running this skill. P13 reads that field to verify sign-off.

#### `spec-implementation-plan/references/output-template.md`
- **§0 "Resolved ADRs"** — clarified to require `adr_dir` file paths; TDD
  section refs are explicitly not sufficient.
- **§6 As-built and docs tasks** — added conditional `TASK-SPEC-ADR-NN` row
  (one per `NEW-ADR`) with a full **Accepted ADR file format** callout
  (Status, Date, PE, TDD fields); states that the acceptance date comes from
  the GitHub Approve event, not the file write date.

#### `spec-technical-review/SKILL.md`
- **Draft ADR format** — removed "PE or human commits the ADR file" with no
  further guidance; replaced with explicit handoff: `/spec-implementation-plan`
  owns `TASK-SPEC-ADR-NN`; manual promotion by PE/human is a valid fallback.

#### `spec-technical-review/references/checks.md`
- **T11 ADR promotion path** (new check) — each TDD §4 draft ADR must state
  how it will reach `{adr_dir}`: via a plan `TASK-SPEC-ADR-NN` or an explicit
  human step. Absence of any promotion path is a blocking finding.
- **Blocking condition** updated to include T11.

#### `spec-technical-review/references/output-template.md`
- **§4 ADR resolutions** — added normative lifecycle callout at section top:
  Draft → PE Approve → two required record-keeping steps (TDD status update +
  `adr_dir` file). Each `§4.N` draft block now carries a `**Target file:**`
  field.
- **Check summary table** — added T11 row.
- **PE review checklist** — added T11 item.

#### `governance.md` (SYNC-COPY — three files)
- `spec-implementation-plan/references/governance.md`
- `pre-implement/references/governance.md`
- `initiative-feasibility/references/governance.md`

Added **Accepted ADR SSOT** callout under F13/P12: TDD §4 draft sections are
not substitutes for Accepted ADR files at implementation time; a `draft-ADR
TASK` must produce a file at `{adr_dir}/adr-NNN-{slug}.md`. All three copies
remain byte-identical (SYNC-COPY constraint verified).

---

## [0.4.0] — 2026-06-xx

Two-PR delivery model. See PR #17.

## [0.3.2] — prior

See git log.
