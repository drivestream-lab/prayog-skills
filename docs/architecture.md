# Architecture of the prayog tools

The skills are prompts; the tools are the delivery contract as code: every
mechanical judgement (is this paper valid, may this gate pass, who may sign,
what is due next) is made by code from the pinned release, never by an agent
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
    policy.py               who may sign, review, verify; autonomy; agents; independence; attestations
  facts/                    the seams commands read facts through (rules never read the forge or git)
    forge.py                the one place gh runs, only where the session may read the forge
    pr.py                   one pull request from the forge, as the rules' Facts
    repo.py                 the local clone: commits, ancestry, file digests, policy.json
    teams.py                who is in a team, read through the session's forge
  commands/                 one module per command (below)
  ci/
    github.py               the policy checks' GitHub adapter (the workflows run it)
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
| `attest` | produces a gate attestation (digests at a commit) | the signer |
| `send-back` | sends a version back to its producer | the gate's decider |
| `receipt` | checks an upstream gate's receipt | every step after a gate |
| `board-plan` | the board projection for one item | sync-board |
| `fold` | folds acceptance tests at integrate | integrate |
| `required-checks` | a repo's CI reports every required check | setup-required-checks |
| `lint <paper> …` | one paper's rules on a file | a step's own check (`check` runs it) |
| `gate <gate> REPO ID` | one gate's refusals | a gate's own check (`check` runs it) |
| `policy <mode>` | the policy checks (`evaluate`, `audit`, `branch-name`, `merge-source`) | the generated workflows |

## Session modes and the forge seam

A run is **attended** (a person steers in chat) or **governed** (a governor
launched it: `PRAYOG_GOVERNOR`). The mode is declared, never guessed;
`prayog/session.py` reads it, with the person and whether the forge may be
read. Every forge read goes through `prayog/facts/forge.py`: in a session that
may not read the forge, gh never runs and the read is `NOT CHECKED HERE` (or
`UNCHECKED`, exit 4, when it was the command's whole answer). What a governor
sets and gets back: [governor.md](governor.md).

## The policy checks

The CI checks (`policy-review`, `policy-gate`, `policy-audit`, the branch
checks) run `prayog/ci/github.py`, which gathers facts through the GitHub API and
calls the rules in `prayog/rules/policy.py`. See [policy-checks.md](policy-checks.md).

The commands that judge the same things locally — `attest` (may this person
sign), `receipt` (was the gate signed), `gate task` (is the task verified and
reviewed) — build the same facts through `prayog/facts/` and call the same
rules, so a local answer and the CI answer never differ. A team a command cannot
read is reported as `NOT CHECKED HERE`, never guessed; CI reads it.

## Tests

`tools/prove.sh` runs every guard (`tools/prove_*.py`) and every test.
Rules are tested directly with facts as data; commands end to end through
`bin/prayog`. Every new rule comes with a negative case that fails without it.
