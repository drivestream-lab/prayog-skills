# The delivery file and the service catalogue

The programme's config is split by owner, each fact written once:

| File (meta repo, `.prayog/`) | Format owner | Holds |
|---|---|---|
| `programme.json` | prayog-skills (the setup writes it from the manifest) | the setup facts the lanes read: org, code host, meta repo, repos (role, stack, status), branch names, board ([setup-interface.md](setup-interface.md)) |
| `delivery-<org>.yaml` | prayog-skills | the delivery choices below |
| `service-catalog-<org>.yaml` | prayog-skills | what each repo provides, consumes and depends on |

`prayog delivery [META_DIR]` checks both prayog files against the pinned
contract (`prayog/delivery.py` holds the formats). Examples:
[`examples/.prayog/`](examples/.prayog/).

## `delivery-<org>.yaml`

`apiVersion: prayog/v1`, `kind: Delivery`, then:

- `deciders`: the team of each decider role of the contract (every role named).
- The contract's governance keys (`governance:` in the lock): programme scope at
  the top level, repo scope under `repos.<name>`. Each key's values or shape and
  its default come from the contract; a key left out takes the default.
- `stacks.<stack>.skills`: extra skills an agent gets in a repo of that stack;
  prayog's own skills always mount.
- `stub_tools.<api|event>`: the command that serves a contract's stub from its
  spec (`{spec}`, `{port}`), run from the provider repo's root. The spec is the
  stub: the contract check serves it and replays every example against it. A
  type left out is served by `prayog stub` (the spec's examples only). A
  library or schema contract has no stub: consumers use the released version.

A key the pin does not know is ignored with a warning, so repos pinned to
different releases share one file; a known key with a bad value is refused,
naming the fix. Repo-scoped keys are checked by that repo's pin. Whether a named
team or repo exists is a setup fact, checked where the setup facts are read.

## `service-catalog-<org>.yaml`

`apiVersion: prayog/v1`, `kind: ServiceCatalog`, `services` keyed by repo name,
each with `owner` (a team), `type`, `description`, `providesApis`,
`consumesApis` and `dependsOn` (lists of names). `stack`, `teams` and `status`
are refused: the setup file holds them. An entry for a repo the programme does
not list is refused.
