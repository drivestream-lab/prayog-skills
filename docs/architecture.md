# Architecture of the prayog tools

The skills are prompts; the tools are the delivery contract as code: every
mechanical judgement (is this paper valid, may this gate pass, what is due
next) is made by code from the pinned release, never by an agent
and never by a second copy of the rule elsewhere. This page says how that code
is laid out and why. The principles are the bar every module is held to.

## Principles

1. **Rules are pure.** A rule is a function of the contract and the facts. It
   reads no file, runs no process and calls no forge. Each rule exists once.
2. **Facts come through named seams.** Repo files and git, the forge, and the
   session each have one module. A fact that cannot be read is reported as not
   checked, never silently treated as fine.
3. **Commands are thin.** A command gathers facts, calls rules, prints. Every
   command prints readable text and, with `--json`, one JSON object carrying
   `schema_version`; exit 0 is pass, 1 is a refusal, 2 is a usage error.
4. **The contract drives extension.** A new paper type or gate is YAML plus at
   most one rule module, found through the contract (`validator:`, `script:`).
5. **The product is separate from the repo's own tooling.** `prayog/` ships to
   programmes; `tools/` keeps this repo consistent and releases it.

Standard library only, Python 3.10+, run with plain `python3`: nothing is
installed in a programme repo or on a runner.

## Layout

```
bin/prayog                  the one entry point: python3 prayog-skills/bin/prayog <command> …
prayog/                     the product (a package, stdlib only)
  cli.py                    the command table
  session.py                the session's mode (attended | governed), person and forge (docs/governor.md)
  manifest/                 `pm`: contract lookups and the shared paper parsing every rule uses — one namespace,
                            one private module per concern (_contract, _text, _ids, _scope, _repo, _forge,
                            _checks, _loops, _judge, _grounding, _send_back, _sources)
  graph.py                  kind graphs (graph v2)
  yamlread.py               the stdlib YAML reader
  rules/
    papers/<paper>.py       one per paper type: lint(path, …) -> findings (contract `validator: papers.<paper>`)
    gates/<gate>.py         one per gate: refusals only (contract `script: gates.<gate>`)
    policy.py               the `prayog` check's rules: routing, labels, papers, harness, hold
  facts/                    the seams commands read facts through (rules never read the forge or git)
    forge.py                the one place gh runs, only where the session may read the forge
    pr.py                   one pull request from the forge, as the rules' Facts
    repo.py                 the local clone: commits, ancestry, file digests, policy.json
  commands/                 one module per command (below)
  ci/
    github.py               the `prayog` check's GitHub adapter (the generated workflow runs it)
tools/                      this repo only: proofs, prove.sh, lock generation, release, the eval runner
tests/
```

## Commands

| Command | Does | Run by |
|---|---|---|
| `check <step-or-gate> <id>` | checks one step's paper, or one gate's walk and refusals (`--record`: the walk record) | every session |
| `frontier <id>` | what can run now, what waits and on what | every session |
| `ids` | proposes or checks a work item id | triage |
| `session` | the session's mode, person, stamp and forge | every run's start |
| `delivery [META_DIR]` | checks the delivery file and service catalogue ([delivery-file.md](delivery-file.md)) | the PM, after editing them |
| `render-setup --facts F --meta M --repo R` | renders one repo's setup manifest ([setup-interface.md](setup-interface.md)) | the setup, with the repo's pin |
| `stamp` | the identity part of a stamp, from the session | every paper |
| `ask` | records questions and answers | every lane that asks |
| `claim` | claims a step while working on it | every step |
| `send-back` | sends a version back to its producer | the gate's decider |
| `upstream` | checks a step's upstream on each repo's integration branch: unsigned or stale is refused | `prayog claim`, every gate |
| `receipt` | reads a gate's merged pull request for the item | a person or a governor, by hand |
| `board-plan` | the board projection for one item | sync-board |
| `board-links prs\|deps` | the item's pull requests as Project items; the plan's order as blocked-by dependencies | sync-board |
| `fold` | folds acceptance tests at integrate | integrate |
| `required-checks` | a repo's CI reports every required check | setup-required-checks |
| `lint <paper> …` | one paper's rules on a file | a step's own check (`check` runs it) |
| `gate <gate> REPO ID` | one gate's refusals | a gate's own check (`check` runs it) |
| `policy` | the `prayog` check on the event's pull request | the generated workflow |

## Repos and where papers live

A programme is a meta repo, one solution-design repo and its app repos, cloned side by side. Each paper lives in
the repo of its role (contract `artifacts.<a>.role`): the PRD lane in meta; the impact map, solution, plan and ux
in solution-design; contracts, specs and builds in the app repos. A gate runs in its `repo_role`, and its pull
request drops only that repo's papers. A rule that reads across repos finds them through `.prayog/programme.json`
(`pm.design_repo` for solution-design) and reads each from its integration branch — what a gate merged there is
published; a lane branch is not.

Two cross-item rules come from this:

- **Contract conflict.** The solution gate refuses a solution that names an interface version another standing
  solution in `docs/solution/` names (not this item's, not superseded by it): `contract-conflict` names both items
  and their owners. Versions move forward from `latest_version`: the highest the standing solutions name, or that a
  contract merged on the provider's integration branch (`contracts/<item>-<CTR>/v<n>/contract.md`) carries.
- **Integration-branch publication.** A paper counts as signed only as it is on its repo's integration branch
  (`references/sources.md`: `signed`, `unsigned`, `stale`). So a contract is published to its consumers when its
  gate merges in the provider repo, and the provider repo must be cloned beside solution-design for the plan gate
  and `latest_version` to see it.

## Session modes and the forge seam

A run is **attended** (a person steers in chat) or **governed** (a governor
launched it: `PRAYOG_GOVERNOR`). The mode is declared, never guessed;
`prayog/session.py` reads it, with the person and whether the forge may be
read. Every forge read goes through `prayog/facts/forge.py`: in a session that
may not read the forge, gh never runs and the read is `NOT CHECKED HERE` (or
`UNCHECKED`, exit 4, when it was the command's whole answer). What a governor
sets and gets back: [governor.md](governor.md).

## The policy check

A governed repo requires one check, `prayog`. The generated workflow runs
`prayog/ci/github.py`, which gathers facts through the GitHub API and calls the
rules in `prayog/rules/policy.py`. Approvals are the native rulesets': signing a
gate is its decider approving the pull request. See
[policy-checks.md](policy-checks.md).

Locally, `frontier` reads approvals, Request-changes reviews and merges through
`prayog/facts/`, and `receipt` reads a gate's merged pull request; a read the
session cannot make is `NOT CHECKED HERE` (or `UNCHECKED`), never guessed.

## Tests

`tools/prove.sh` runs every guard (`tools/prove_*.py`) and every test.
Rules are tested directly with facts as data; commands end to end through
`bin/prayog`. Every new rule comes with a negative case that fails without it.
