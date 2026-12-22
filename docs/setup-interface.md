# The setup interface

The setup tool (whatever creates the repos, teams and board) and prayog meet at one command. The setup gathers
the **setup facts**, calls the renderer **of each repo's own pin**, and applies the manifest it gets back as it is.
It interprets nothing in it: every rule, file and check comes from the pin.

```
prayog render-setup --facts FACTS.json --meta META_DIR --repo NAME
```

- stdout: the manifest (JSON). stderr: one `WARN` line per warning.
- Exit 0; 1 with `FAIL  <where>: <problem> — <fix>`; 2 on a usage error.

## Input

| Input | Owner | Holds |
|-------|-------|-------|
| setup facts (`--facts`, JSON) | the setup | org, code host, meta repo, branch names, board, team slugs, and per repo: role, stack, visibility, status, own CODEOWNERS lines, check Apps, the checks its CI posts |
| `META_DIR/.prayog/delivery-<org>.yaml` | the PM | decider team per role, governance choices, agents, skills per stack ([delivery-file.md](delivery-file.md)) |
| `META_DIR/.prayog/service-catalog-<org>.yaml` | the PM | owner, type, APIs and dependencies per repo |

Example facts: [examples/setup-facts.json](examples/setup-facts.json). Only `code_host: github` is supported.
The renderer refuses a team, repo or decider the files name that the facts do not have, an `external` repo (it is
referenced, never set up), and a format naming `{repo}` while a repo has no `code`.

## The manifest

`manifest_schema` (in the lock) versions its shape: a renamed or removed key bumps it.

| Key | What the setup does with it |
|-----|-----------------------------|
| `files` | writes each path with its text (the `prayog` check's policy.json and its two Python files, the one workflow `.github/workflows/prayog.yml`, CODEOWNERS, issue forms, PR template; `.harness/profile.yaml` in an app repo and the solution-design repo; `.prayog/programme.json` in the meta repo) |
| `owned` | the globs (matched with `fnmatch`, `*` crossing `/`) of the paths the setup owns: every path in `files` matches one; a tracked file matching one that `files` does not hold is removed |
| `folders`, `empty_files` | creates them if missing |
| `skills` | mounts the profile's skills plus `extra` (the delivery file's skills for the repo's stack): the pin as the submodule `prayog-skills/`, and per skill a committed relative symlink `.harness/skills/<name>` into it, linked again from `.agents/skills/<name>` and `.claude/skills/<name>`, so a clone with its submodule has them ([guide.md](guide.md)) |
| `protected_branches` | each role's branch and its required checks |
| `default_branch` | sets it |
| `labels` | creates or updates them |
| `board` | ensures its states and fields (the union over the repos' pins), each field with its type: `single_select` (Lane, with its options), `text` (Contract), `number` (Order); and that every programme repo has its issues on (the board's tickets live there) |
| `github.rulesets`, `github.event_policies` | applies them; resolves each check's `app` slug and, on the release ruleset only, the `required_reviewers` team slug to its id (`{reviewer: {id, type: Team}, file_patterns, minimum_approvals}`): only the release team approves into the release branch. Every ruleset needs one approval of the head by someone other than its author and last pusher (stale approvals dismissed), the `prayog` check from `github-actions`, merge commits only, and has no bypass |
| `github.team_access` | team slug → the least permission the team needs on the repo (`push` for each team that approves there: GitHub counts an approval only from someone with write access) |
| `github.workflow_permissions` | the repo's Actions workflow permissions, by GitHub's field names: `can_approve_pull_request_reviews: false` (no workflow approves a pull request) |
| `change_request` | the pull request content lands through on a repo that exists: `kind` and `branch` (`harness/{id}`); one id per repo, from `prayog ids propose --kind <kind> --meta META --existing-text -` given the programme's branches, pull request heads (any state), merge subjects and board markers |
| `manual_steps` | names each one not done yet: `team-members` (the teams that approve, which need people); it carries its `fix` |
| `warnings` | shows them |

A stack with no profile in the pin mounts `profiles/generic.yaml` with a warning.

`.prayog/programme.json` is what the lanes read about the programme: org, code host, meta repo, branches, board
and each repo's role, stack and status (the solution-design repo among them).

## Repo roles

Every repo in the facts has a role. The contract's `app_roles` (`service`, `frontend`, `infra`) hold code; the
others hold papers only.

| Role | How many | Holds | Profile |
|------|----------|-------|---------|
| `meta` | exactly one | the PRD lane, the delivery file, the catalogue, `.prayog/programme.json` | `role_profiles.meta` (`meta-pm`) |
| `solution-design` | exactly one, at the same pin as meta | the design lanes: the impact map, the solution, the plan and ux (`docs/impact/`, `docs/solution/`, `docs/plan/`, `docs/ux/`) | `role_profiles.solution-design` |
| an app role | any | the code, its contracts, specs and builds | the stack's profile (`profiles/<stack>.yaml`) |

A role with no profile of its own takes its stack's. `.prayog/programme.json` lists the solution-design repo; a
lane that writes design papers finds it there and refuses when it lists none or two (`no-design-repo`), or when the
repo is not cloned beside meta (`design-not-cloned`).

**Team access.** `github.team_access` gives each team the least permission it needs. A team that approves a gate
in a repo gets `push` there (GitHub counts an approval only from write access). The intent decider's team reads the
solution-design repo and the design decider's team reads meta with `triage`: each comments and labels, and
neither approves there (`bindings.github.team_access.roles`).

**Accepted branches per repo.** policy.json `branches.accepts` lists, for each branch role, the head branch kinds
this repo takes: those of the contract's `branches.roles.<role>.accepts` that a gate of this repo's role merges
from into that role. Meta takes `work` and `closure` into the integration branch; solution-design takes `work`,
`lane` (`{kind}/{id}-{lane}`: the solution, plan and ux gates) and `closure`; an app repo takes `work`,
`integrate`, `contract_lane` and `closure`, and `task` and `closeout` into `feature/{id}`. A lane branch opened
against meta, or a task branch against solution-design, is refused by routing. Each gate's `drops` in policy.json
lists only the papers of this repo's role.

## Repo lifecycle

| Status | The lanes |
|--------|-----------|
| `planned` | may be named by a shape, solution or plan; build waits (`waiting-on-setup`, naming repo, role, stack and owner team) until the setup creates it |
| `live` | takes work once cloned beside the meta repo |
| `archived` | takes no new work (`archived-repo`); the repo that replaced it is named instead |
| `external` | a reference only (`external-repo`): a dependency, never a target |

A repo no file lists yet may be named too: build waits on the setup to add it. Repos may run different pins; a
lane refuses a paper a newer prayog wrote (`newer-paper`) and names the fix: raise that repo's pin.

Golden manifests for the example: `tests/fixtures/setup/`.
