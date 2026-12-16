# Gate scripts

A gate is declared once, in the contract's `gates:` (decider, repo role, merge,
`signs`, `upstream`, `script`, …). Its order is the kind graph in
`workflow.yaml`. A gate script (`gates.<gate>.script: gates.<gate>`, `prayog/rules/gates/<gate>.py`) holds only
the judgement that is particular to that gate. `prayog check`, `prayog attest` and
`prayog walk` do everything else from the lock, and no gate name appears in
their code.

## The interface

```python
def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Refusals only. Each is '<code>: <message that names the fix>'.
    An empty list means the gate may be signed."""

def accepted_risks(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Optional. Lines the decider's signature accepts (an exhausted loop's accepted rows)."""
```

| Argument | Value |
|---|---|
| `item` | the work item id. `prayog check` has already checked it against `item_id` and its kind's id format |
| `kind` | the item's kind: the `kind:` stamp on the item's artifacts in this repo (`--kind` overrides it). Once a gate dropped the papers: the checked-out branch (`{kind}/{id}-integrate`), the papers before the drop, the facts-head, or the merged pull request's branch and attestation (`prayog.manifest.resolve_kind`). Sources that disagree are `ambiguous-kind`; none is `unknown-kind`. Never guessed |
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
   - leftovers of a step drop point (`drop_points`, for example promote) whose
     step is before this gate on the kind path;
   - for an artifact with `superseded-drop-at: <this gate>`: the artifact named by
     the live artifact's `supersedes-field`.

   An item folder (a folder named by `{id}`) is dropped whole when every
   artifact declared in it is dropped here or before. Each drop path must
   resolve inside the repo, under its artifact's declared folder, and match its
   artifact's path pattern. Otherwise it refuses `unconfined-drop` and drops
   nothing for it.

## What prayog attest does

`prayog attest <gate> <id> --pr N --facts-ref SHA --signer LOGIN --actor-type human|agent [--model M] [--kind K] [--upstream owner/name#PR@SHA ...]`

- It digests what the gate `signs`, using the same path resolution as prayog check.
- It requires `--upstream` only when `gates.<gate>.upstream` is on the item's
  kind path.
- It fails closed when the pull request cannot be read
  (`FAIL  cannot read pull request #N's head`).
- It refuses a draft pull request, and a HEAD that is not the pull request's head.
- It refuses a signer who is among the change's authors (the pull request
  author or any commit's author or committer, merge commits included except a
  merge GitHub committed and signed — its merge or "Update branch" button,
  committer `web-flow` / `noreply@github.com` in
  `independence.merge_exempt_committers`, with GitHub's signature,
  `merge_exempt_requires: github-signature`)
  when `independence.reviewer` is `not-an-author`.
- It refuses a gate whose decider is `none` (policy-review guards it, not an attestation).
- It prints `item`, `kind`, `gate`, `repo`, `pull-request`, `head`,
  `facts-head`, `artifact-paths`, `digests`, `upstream-heads`, and the `stamp`
  (`stamp_fields`). The role is the gate's decider, or the kind's decider when
  the gate has `decider_from`. The actor is `--signer`, with `actor-type`, and
  `model` (n/a for a person).

## Receipts

Every step checks its upstream gate's receipt (`receipts.checks`: attestation,
digests, dropped):

```
python3 prayog-skills/bin/prayog receipt <gate> <id> [--repo DIR] [--pr N]
```

It reads the gate's attestations from the merged pull request's Approve
reviews and comments together, in time order, and takes the latest one that
passes policy-gate's accept rules (`records.attestation.accept`, read from
`.github/prayog/policy.json`) on the merged head; an ignored attestation never
counts. A merged repair pull request (`receipts.repair_title`,
`repair: <gate> <id>`) supersedes the original. `--pr` reads one pull request;
`--pr-json FILE` gives it without gh, for a walker that already fetched it
(the shape `prayog/facts/pr.py` `view` returns).
In a session that reads no forge and has no `--pr-json`, it prints
`UNCHECKED` and exits 4: the receipt is not checked here, never passed.
The forge reads are retried briefly (GitHub lags right after a merge). It
refuses when:

- there is no accepted attestation (`missing-receipt`, for example merged
  without the gate; each ignored attestation is named with why);
- the only otherwise-valid attestation's head is not the merged head
  (`bypassed-receipt`, for example an admin bypass or a push after the sign);
- a signed path's digest differs from the tree (`stale-receipt`, edited after the gate).
  A signed path a later gate on the kind path drops by design (`drop-at`, e.g. the
  spec package at integrate) is not stale while that gate's receipt holds;
- a paper the gate drops is still there (`undropped-papers`).

A GraphQL error from GitHub is `graphql-error`, never `missing-receipt`. On PASS it
prints `upstream: owner/name#PR@head`, the `--upstream` value a downstream
attestation names.

Each refusal names the repair, from `receipts.repair`:
`/sign-gate <gate> <id> --repair`.

## Adding a gate

See docs/README.md § Extending the workflow: declare the gate in `gates:`, put
it on a kind graph, and give it a script with the interface above when it
judges anything beyond its walk and signed artifacts.
