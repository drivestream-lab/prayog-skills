# Skills catalog and community skill policy

We provide the framework, the guardrails and the skills; programmes do the
delivery with their own tools. The catalog has three tiers.

| Tier | What it is | Where it lives | Who mounts it |
|------|-----------|----------------|---------------|
| **Core** | Lane skills the contract names (`delivery-contract.yaml` `lanes`), plus the ops helpers and forge skills | `skills/{name}/`, `skills/forge/{name}/` | launchpad, from the profile's skill lists |
| **Enabler** | Helps a programme set up its own delivery tooling against the contract; on no lane, signs nothing | `skills/{name}/` | launchpad, from the profile's `development_skills` |
| **Curated community** | Open-source skills we reviewed, pinned and recorded | `skills/community/{name}/` + `skills/community/registry.yaml` | the programme opts in (launchpad `community_skills`) |

A programme may also adopt community skills of its own. It follows the same
policy and keeps its own record (see [A programme's own adoption](#a-programmes-own-adoption)).

## Enablers

| Skill | Use |
|-------|-----|
| `/setup-required-checks` | Wire a repo's CI to the check names its governance requires (`repos.<repo>.required_checks`); writes the workflow in the programme's repo; `scripts/required_checks.py` proves the names match and refuses anything that could pass a required check without running it |

## Curated community skills

Pins, licenses and review notes are in the registry (§5).

| Skill | Mode | Upstream | Why |
|-------|------|----------|-----|
| `test-driven-development` | vendor | [obra/superpowers](https://github.com/obra/superpowers/tree/v7.0.2/skills/test-driven-development) `v7.0.2` | Self-contained red-green-refactor discipline; gate-neutral; fits build-task's test-first loop |
| `two-axis-review` | wrapper | [mattpocock/skills](https://github.com/mattpocock/skills/tree/v1.3.2/skills/engineering/code-review) `code-review` `v1.3.2` | Standards and Spec reviewed apart. Wrapped: upstream needs its own tracker setup and has no rule against approving; the wrapper makes it findings-only and reads the item's spec and task record |
| `strategy-red-team` | wrapper | [phuryn/pm-skills](https://github.com/phuryn/pm-skills/tree/v2.3.0/pm-execution/skills/strategy-red-team) `v2.3.0` | Support for `/run-readiness`'s red-team step (`lanes.pm.support`): steelman, then attack each load-bearing claim; rank by impact × likelihood × cheapness to test. Wrapped: the candidate is the plan, single model, findings only in the reply. |

Considered and not chosen for the PM lane: vshrinath/virtual-product-factory
`red-team` (no LICENSE file at the pin; declares its own verdict and gate),
mattpocock/skills `grilling` (MIT; asks a whole round at once, against one
question per turn), github/spec-kit `clarify` and obra/superpowers
`brainstorming` (MIT; both write their own files). Their ideas are in the core
skills: look a fact up before asking (grilling), rank by impact × uncertainty
(clarify).

Considered and not chosen for code review: obra/superpowers
`requesting-code-review` (MIT; tied to that pack's plan files and sub-agent
flow) and addyosmani/agent-skills `code-review-and-quality` (MIT; tells the
reviewer to approve, which would act on a gate).

### UX lane curated community skills

All 24 curated UX community skills are pinned by full commit SHA and blob ID
in `skills/community/registry.yaml` (MIT or Apache-2.0):

- **Owl-Listener/designpowers** (MIT, all wrapped to drop `design-state.md`,
  `docs/designpowers/` writes, upstream approval pauses, and skill chaining):
  `design-discovery`, `design-review`, `heuristic-evaluation`,
  `inclusive-personas`, `research-planning`, `synthetic-user-testing`,
  `usability-moderation` (wraps upstream `usability-testing` to avoid name
  collision with rampstack).
- **rampstackco/claude-skills** (MIT, vendored verbatim):
  `discovery-research-synthesis`, `information-architecture`,
  `journey-mapping`, `usability-testing`, `ux-research`.
- **miguelclavel/ux-research-skills** (MIT, vendored verbatim):
  `synthetic-users`, `usability-test-analysis`, `usability-test-plan`.
- **45ck/hci-review-skill** (MIT, all wrapped to drop `disable-model-invocation`,
  `$ARGUMENTS`, `docs/hci/` writes, and next-skill chaining):
  `accessibility-precheck`, `failure-path-audit`, `field-study-planner`,
  `heuristic-eval`, `representative-task-writer`, `state-model`,
  `wireframe-critic`.
- **PBakaus/impeccable** (Apache-2.0, wrapped to forbid `scripts/impeccable`
  CLI/server/DevTools execution and ship only the 7 reviewed craft and critique
  references): `impeccable`.
- **cuellarfr/design-skills** (MIT, vendored verbatim): `accessibility-audit`.

Considered and not chosen for the UX lane: ghaida/intent `wireframe` and
`journey` (CC0-1.0, not on `license_allow`; replaced by our own Figma-first
`skills/build-lofi-wireframe/references/wireframe-and-flow-craft.md`),
accesslint/skills `accessibility-audit` (no `LICENSE` file at the pinned
commit or on `main`; replaced by MIT-licensed `cuellarfr/design-skills`
`accessibility-audit` + `45ck/hci-review-skill` `accessibility-precheck`), and
figma/mcp-server-guide (Figma Developer Terms, not an OSI license; remains a
runtime plugin dependency and is never vendored).

## Policy

A community skill is text an agent follows with the programme's tokens, so it
is adopted like a dependency that can act: checked, pinned, reviewed,
recorded, and removable.

### 1. License

- Allowed: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC
  (`license_allow` in the registry). Anything else (copyleft, no license,
  "all rights reserved", custom terms) is not adopted.
- Read the `LICENSE` file at the pinned commit, not the repository's sidebar
  badge. A repository with no license file is not open source.
- The upstream `LICENSE` is vendored next to the skill (MIT, Apache-2.0 and
  BSD require the notice to travel with the copy).

### 2. Pin

- Pin to a **full commit sha**. Record the tag too, for people, but the
  commit is the pin: tags can move.
- Vendored files are recorded by **git blob id**. `scripts/prove_community.py`
  recomputes each id, so a vendored file cannot drift from upstream unnoticed.
  Re-check an id against upstream with
  `git -C <upstream clone> rev-parse <commit>:<path>`.
- Never edit a vendored file. A change we need goes in a wrapper.

### 3. Review

Before an entry goes in, a maintainer reads every file the skill ships and
records the outcome in `review.notes`:

- **Gate-neutral** (`review.gate_neutral: true`, required). The skill never
  approves a pull request, signs a gate, sets or removes a delivery label
  (`task/verified`, `wave/accepted`, …), merges, pushes to a protected
  branch, edits `.github/`, rulesets or governance, or asks for a bypass. A
  skill that does any of these is wrapped (the wrapper forbids it) or
  refused.
- **Security.** No instructions to fetch and run remote code, no network
  calls the task does not need, no reading or printing secrets, no hidden or
  encoded instructions, no hooks or scripts that run on install. Bundled
  scripts are read line by line; prefer skills without them.
- **Fit.** It does not contradict the contract (for example, a TDD skill must
  not tell the agent to skip the acceptance cases `/write-tests` decided).
  Coupling to the upstream pack (its own setup skill, plan files, tracker) is
  a reason to wrap.
- **Eval.** Mount it on a test repo and walk one realistic task with it;
  note in `review.notes` what it did and that it took no gate act.

### 4. Vendor or wrap

- **vendor**: the upstream skill folder is copied verbatim to
  `skills/community/{name}/`; the folder name is the upstream skill name.
- **wrapper**: our own short `SKILL.md` in `skills/community/{name}/` says
  "follow `upstream/<file>.md` with these overrides". Upstream files go under
  `upstream/`, renamed so the folder holds exactly one `SKILL.md` (a mount
  finds skills by name). Use a wrapper when the upstream skill is good but
  couples to its own pack, needs a gate-neutral rule, or must read our
  artifacts. Pick a name that does not collide with a core skill or a
  runtime's built-in command.

### 5. Record

One entry per skill in
[`skills/community/registry.yaml`](../skills/community/registry.yaml); its
header comment defines every field (upstream repo, tag and commit, license,
files, blob ids, review, status). `scripts/prove_community.py` (in
`scripts/prove.sh`) checks every entry and that every folder under
`skills/community/` has one. The product-free prompt scan skips vendored files
(third-party text, pinned by blob id) and still scans a wrapper's own
`SKILL.md`.

### 6. Mount

Community skills are opt-in per programme. In the programme's launchpad
harness profile:

```yaml
community_skills:
  - source: <org>/prayog-skills   # the curated copy, at the release the programme pins
    ref: v3.0.0-rc.9
    skill: test-driven-development
  - source: <org>/prayog-skills
    ref: v3.0.0-rc.9
    skill: two-axis-review
  - source: <org>/prayog-skills
    ref: v3.0.0-rc.9
    skill: strategy-red-team
```

Mount the curated copy at the same release as the core pin, so the review
that shipped with that release is the one in force. launchpad checks each pin
before it changes anything (its `docs/SCHEMA.md`, `community_skills`).

### 7. Update

1. Read the upstream diff between the pinned commit and the new one (every
   file the skill ships, plus `LICENSE`).
2. Repeat the review (§3), including the eval walk.
3. Copy the files, update `tag`, `commit`, `blobs` and `review` in one pull
   request; `prove_community.py` must pass.
4. The change ships in the next release; programmes get it when they move
   their pin.

### 8. Remove

- Set `status: deprecated` with the reason in `review.notes`; the release
  notes say so. Remove the folder and the entry in the next release.
- Remove at once (same release) when the upstream license changes to one not
  on the allow list, a security problem is found, or the skill takes a gate
  act. Programmes drop the `community_skills` entry when they move their pin.

## A programme's own adoption

A programme that adopts a community skill we have not curated follows the
same steps in its own meta repo: license check, review, eval walk, and a
`community-skills.yaml` record in the registry format above. It mounts the
skill straight from upstream, pinned by commit:

```yaml
community_skills:
  - source: owner/name
    ref: <40-char commit sha>
    skill: <skill>
```

The skill stays the programme's: we do not support it, and it must still be
gate-neutral, because the gates and policy checks apply to every actor
whatever skill it follows.
