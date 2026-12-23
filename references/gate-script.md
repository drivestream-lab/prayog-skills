# Gate scripts

A gate is declared once, in the contract's `gates:` (decider, repo role, merge,
`signs`, `upstream`, `script`, …). Its order is the kind graph in
`workflow.yaml`. A gate script (`gates.<gate>.script: gates.<gate>`, `prayog/rules/gates/<gate>.py`) holds only
the judgement that is particular to that gate. `prayog check` does everything
else from the lock, and no gate name appears in its code. The gate is signed by
its decider team approving its pull request's head after the drop; the
`prayog` check guards the merge.

## The interface

```python
def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Refusals only. Each is '<code>: <message that names the fix>'.
    An empty list means the gate's pull request may be approved."""

def accepted_risks(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Optional. Lines the decider's approval accepts (an exhausted loop's accepted rows)."""
```

| Argument | Value |
|---|---|
| `item` | the work item id. `prayog check` has already checked it against `item_id` and its kind's id format |
| `kind` | the item's kind: the `kind:` stamp on the item's artifacts in this repo (`--kind` overrides it). Once a gate dropped the papers: the checked-out branch (`{kind}/{id}-integrate`), the papers before the drop, the facts-head, or the merged pull request's branch (`prayog.manifest.resolve_kind`). Sources that disagree are `ambiguous-kind`; none is `unknown-kind`. Never guessed |
| `repo` | the root of the repo where the gate's pull request lives (`gates.<gate>.repo_role`): the meta repo root for a meta gate, never `docs/` |
| `gate` | the gate id, so one script can serve several gates |

A gate script never computes drops, never reads another gate's rules, and never
prints. Its CLI is shared (`prayog.manifest.gate_main`):

```
python3 prayog-skills/bin/prayog gate <gate> REPO ID [--kind KIND] [--ref SHA]
```

It prints `REFUSE` lines, the derived `drop:` lines, `ACCEPTED RISK` lines and
`PASS` / `FAIL` for the gate. `--ref` reads the tree at that commit.

## What prayog check does around the script

`prayog check <gate> <id>` runs these checks in order. Every finding is a refusal,
and nothing is dropped from a gate that refuses.

1. **Item and kind.** The id matches `item_id`, and its kind's id format
   when the repo's policy.json carries `item_ids` (`bad-item-id` names the
   format and an example). The kind is a contract kind, and
   the gate is on that kind's path (`kind_graphs.<kind>`); otherwise it refuses
   `gate-not-on-path`.
2. **Repo.** The repo's role (the layout folders it holds, `repo_layout`) is the
   gate's `repo_role` (`service` = any app repo, `any` = every repo); otherwise
   it refuses `wrong-repo`. Each signed artifact's `repo:` stamp must name this
   repo (`wrong-repo`).
3. **Walk.** The walk is the steps on the kind path since the previous gate,
   derived from `kind_graphs` and never listed per gate. Each step that names a
   `validator` is checked on its handoff artifact. A validator whose `lint` takes
   a `gate` keyword is called with `gate=<gate id>` (for example, readiness after
   promote, or the PRD under its gate rules).
4. **Script.** `gate(item, kind, repo, gate)` above.
5. **Signs.** Every artifact in `gates.<gate>.signs` that the item has.
   An artifact whose path cannot be built from the item (for example an ADR) is
   whatever the other signed artifacts' manifests name under that artifact's name.
6. **Drops** are derived and never written by a script:
   - every artifact whose `drop-at` is this gate;
   - for an artifact with `superseded-drop-at: <this gate>`: the artifact named by
     the live artifact's `supersedes-field`.

   An item folder (a folder named by `{id}`) is dropped whole when every
   artifact declared in it is dropped here or before. Each drop path must
   resolve inside the repo, under its artifact's declared folder, and match its
   artifact's path pattern. Otherwise it refuses `unconfined-drop` and drops
   nothing for it.

## What the decider approves

`prayog check <gate> <id> --json` carries `summary`: the papers the gate signs
(`signs`), their callouts, the accepted risks and the open items. `/open-pr`
writes it, with the upstream line, into the pull request's description; the
decider team approves the head after the drop with that in front of them.

## Receipts

A step's upstream is checked on the integration branch (`sources.md` §
Upstream: `prayog upstream`, run at every step's start and by every gate). The receipt
is a different read, by hand — a gate's merged pull request:

```
python3 prayog-skills/bin/prayog receipt <gate> <id> [--repo DIR] [--merged-json FILE]
```

The receipt is the gate's merged pull request for the item: the latest merged
one whose head branch is the gate's route (`gates.<gate>.merge.from`). The
rulesets let it merge only with the approval of its head and the `prayog`
check. `--merged-json FILE` gives the merged pull requests without gh. When the
pull requests cannot be read (a session that reads no forge, gh failing) it
prints `UNCHECKED` and exits 4: the receipt is not checked here, never passed.
The forge reads are retried briefly (GitHub lags right after a merge). It
refuses when:

- no merged pull request of the gate names the item (`missing-receipt`: merge
  it first);
- a paper the gate drops is still on the tree (`undropped-papers`: drop it
  through a pull request).

A GraphQL error from GitHub is `graphql-error`, never `missing-receipt`. On PASS it
prints `upstream: owner/name#N@head`: the merged pull request and its head.

## Adding a gate

See docs/README.md § Extending the workflow: declare the gate in `gates:`, put
it on a kind graph, and give it a script with the interface above when it
judges anything beyond its walk and signed artifacts.
