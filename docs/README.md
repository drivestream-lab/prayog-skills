# Contributing to prayog-skills

The rules live in [`delivery-contract.yaml`](../delivery-contract.yaml) and
[`workflow.yaml`](../workflow.yaml); `tools/gen_contract_lock.py` compiles
them into `delivery-contract.lock.json`, which `bin/prayog` and the setup renderer read.
The lock declares what it is (`contract`, `lock_schema`, `manifest_schema`):
renaming or removing anything in it needs a `lock_schema` bump, or the
generator refuses (`tools/lock-shape.json` holds the last shape). These pages
never restate the rules.

| You | Read |
|---|---|
| Walk the pin (PM, tech lead, engineer, QA, decider) | [guide.md](guide.md) |
| Write the delivery file or the service catalogue | [delivery-file.md](delivery-file.md) |
| Build or change the setup tool (what it passes, what it applies) | [setup-interface.md](setup-interface.md) |
| Re-check an agent's PASS | [guide.md § Checking a step](guide.md#checking-a-step-people-and-walkers) |
| Know what the `prayog` check enforces and why it fails | [policy-checks.md](policy-checks.md) |
| Run prayog under a governor (no person steering), or know what it sets and gets back | [governor.md](governor.md) |
| Build or change a skill | [../references/prompt-architecture.md](../references/prompt-architecture.md), [../references/manifest-core.md](../references/manifest-core.md) |
| Add a step, gate, ticket type or kind | [§ Extending the workflow](#extending-the-workflow-a-step-a-gate-a-ticket-type-a-kind), [../references/gate-script.md](../references/gate-script.md) |
| Apply the board plan yourself | [§ Board plan](#board-plan-interface-for-walkers) |
| Add a stack profile | [../profiles/README.md](../profiles/README.md) |
| Adopt a community skill | [community-skills.md](community-skills.md) |
| Release | [§ Releasing](#releasing) |

## Layout

| Path | Holds |
|---|---|
| `delivery-contract.yaml`, `workflow.yaml`, `delivery-contract.lock.json` | The contract and its generated lock |
| `skills/{name}/` | One package per skill (`SKILL.md`, `references/`); `skills/forge/` and `skills/community/` |
| `references/` | Shared modules every skill cites by path (questions, next step, stops, ids, gate scripts) |
| `bin/prayog`, `prayog/` | The one entry point and the product code: paper and gate rules (`prayog/rules/`), forge and session facts (`prayog/facts/`), commands (`prayog/commands/`), the `prayog` check's adapter (`prayog/ci/`) — [architecture.md](architecture.md) |
| `tools/` | This repo only: the proofs (`prove_*.py`, `prove.sh`), the lock generator, `release.py`, the eval runner |
| `profiles/` | Skill lists and repo layout per stack, read by the setup renderer |
| `tests/` | Unit tests and fixtures |
| `evals/`, `tools/eval/` | Planted judge-only defects (`tests/` keeps each lint-clean) and the live cross-model runner (`evals/README.md`) |

## Tests

```bash
bash tools/prove.sh   # what CI runs: every guard (tools/prove_*.py), then every test
```

Checks only gain: a new rule comes with a negative fixture and a case that
proves it fails (`tests/test_cli_cases.py`, or a test beside its lane's). No internal test programme name (`tests/programme-terms.txt`) appears
in anything this repo ships; fixtures use neutral names.

## Extending the workflow (a step, a gate, a ticket type, a kind)

Each extension is YAML plus, at most, one validator or gate script. No tool
changes: `prayog check`, `prayog frontier`, `prayog receipt` and
`prayog board-plan` name no step, gate or ticket type. After editing the YAML,
regenerate the lock with `tools/gen_contract_lock.py`. `tests/test_extend_in_yaml.py`
walks a toy of each through every tool.

**Add a step.**

1. In `delivery-contract.yaml` `artifacts`, declare what the step writes: `role`,
   `path` (built from `{id}`; `{n}`, `{task}`, `{wave}` for several per item),
   `lifecycle` and `drop-at` (the gate id that drops it).
2. In `delivery-contract.yaml` `steps`, add the step (workflow.yaml holds the flow only): `type: skill`, `lane`, `validator`
   (`papers.<paper>`: a module in `prayog/rules/papers/` with `lint(path) -> [findings]`, and optionally
   `after_pass(path)`, a `gate` keyword for its check inside a gate's walk, and
   `record(path, item, repo, checks)` for the walk record), `handoff_from` (the
   artifact whose manifest carries the handoff), and `outcomes`.
3. Put it on a kind graph (`kinds.<kind>.graph`, `block: step`). Every gate
   after it now checks it in its walk.

**Add a gate.**

1. In `delivery-contract.yaml` `gates`, declare it once: `class`, `decider`
   (or `decider_from`), `repo_role`, `merge`, `signs`, `upstream`, `script`,
   `profiles`. It is signed by its decider approving its pull request; the
   `prayog` check judges its papers and route.
2. Point artifacts' `drop-at` at the gate id. The drop list is derived from them.
3. In `delivery-contract.yaml`, add a `steps.<gate>` entry with `type: gate`, `outcomes`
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
and an `upstream` gate that is not on its path is not required. A delivery kind
shares the initiative's graph (`graph: *delivery`); give a kind its own graph only
when it walks none of the delivery lanes (rollout, harness).

The item's kind is the `kind:` stamp on its artifacts. `--kind` overrides it. After a gate drops the papers, the branch (`{kind}/{id}-integrate`), the papers before the drop, or the merged pull request names it; sources that disagree are refused (`ambiguous-kind`). An item nothing names without `--kind` is refused (`unknown-kind`), never guessed.

## Board plan (interface for walkers)

`python3 prayog-skills/bin/prayog board-plan --id <id> --kind <kind> --intake <owner/name>
--facts <facts.json> [--intake-text <the stored intake>] [--prd <meta>/docs/prd/<id>.md] [--programme <meta>/.prayog/programme.json]
[--impact <design>/docs/impact/<id>.md] [--solution <design>/docs/solution/<id>.md]
[--plan <design>/docs/plan/<id>.md] [--manifest <repo>/docs/spec/<id>/manifest.yaml
--repo owner/name …] [--flow <override>]` prints the board projection as versioned
JSON (`schema_version: 3`): `id`, `kind`, `flow` (the kind flow), `held`, `repos` (owner/name → keys: one key map per repo per
run) and `tickets`, parents before children. `--intake` is the repo that holds
the intake issue (its board marker): the repo of the issue link the item was
triaged from, or the one its intake text was filed on. `--programme` names the
org that owns the impacted repos. Each ticket has `key` (also in a
created body as the contract's `board.marker`, `<!-- prayog-board: KEY -->`), `kind` (a `board.tickets` type:
`item`, `repo`, `contract`, `wave`, `task`), `repo_role`, `repo`, `adopt` (`intake`: the item is the
intake issue, never created, body untouched), `title` (null: keep the issue's),
`body`, `labels`, `parent` (the key it is a sub-issue of), `state` (`planned`, `ready`,
`in-progress`, `blocked`, `done`, `stopped`; `ready`: a planned task a builder may claim — the item reached the
task gate's upstream, its wave is blocked by no open ticket, every task of the repo's earlier waves is done, and it
has no assignee), `closed`, `close_reason` (`completed` for done, `not planned`
for stopped; null while open), `held`, `link` (a task's
or a contract's pull request), `attributes` (a task's `verified`: actor, actor-type, at, label),
`progress` (children total, done, per attribute), `fields` (`Lane`, `Contract`,
`Order`, `Appetite`, `Estimate`, `Actual`, `Context`, as the lock's `board.fields` fills them: null when
there is nothing to fill) and `blocked_by` (the keys of the
waves the signed plan's `after` puts first, and of the contracts the wave `needs`); then `notes` — a ref no
ticket has (`unknown-ref`) and a contract no wave of its provider's given work-manifest provides
(`unprovided`), reported, never invented. A wave's body carries each `needs: CTR-n@vN (key)`; a contract's
body lists `provided by:` its waves. The facts file is what
happened on the forge (reached steps per item, repo and ticket key; a ticket's assignees; the days the
PRD gate and the closure merged; hold; stop records); the script's help documents it. Every ticket type is read from
the lock, so a new type in `board.tickets` needs no code. `/sync-board` applies
the plan with `gh`; a walker that writes tickets itself applies the same plan.
A change to the shape raises `schema_version`.

## Releasing

Maintainers release with [`tools/release.py`](../tools/release.py). Every
step is a dry run that prints each action; add `--apply` to act. Each run ends
with the next steps naming the next command.

```bash
tools/release.py 3.0.0-rc.8 prepare --apply   # release/v3.0.0-rc.8 from contract-v3, VERSION written
# edit README.md + CHANGELOG.md on the branch, commit
tools/release.py 3.0.0-rc.8 pr --apply        # checks VERSION/README/CHANGELOG, opens the PR to contract-v3
# PR reviewed and merged with a merge commit
tools/release.py 3.0.0-rc.8 tag --apply       # tags the verified merge commit
tools/release.py 3.0.0-rc.8 notes --notes rn.md --apply   # template; fill it
tools/release.py 3.0.0-rc.8 publish --notes rn.md --apply # --prerelease --latest=false
tools/release.py 3.0.0-rc.8 verify            # pre-release, Latest and main untouched, clean clone
```

Guards: an rc comes only from `contract-v3` and is never Latest; `main` is
never touched. A stable `N.N.N` is refused unless `--stable` is given, and then
runs from `main`. The script refuses an existing tag, a dirty tree, a PR merged
into another base or without a merge commit, a VERSION or README that does not
name the version, and notes that name a test programme
(`tests/programme-terms.txt`, `tests/release-notes-terms.txt`) or still say
TODO, or pair the release with a setup release: the notes name the lock and manifest schemas instead. Programmes
move their pin through the setup.
