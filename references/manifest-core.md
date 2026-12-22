# Manifest core (every lane)

Every artifact a skill writes ends with `## manifest`: one fenced `json` block
that declares the decisions the prose makes (see
[prompt-architecture.md](prompt-architecture.md)). Each skill's own schema adds
its fields; these are shared by all of them. The vocabularies live in
`delivery-contract.yaml` (`lanes`, `decision_kinds`, `manifest`, `handoff`) and
reach the validators through `delivery-contract.lock.json`.

## Stamp

The frontmatter carries the contract `stamp.fields`, including **`lane`** —
the lane of the skill that wrote the artifact (a contract `lanes` key). A stamp whose `skill` or `lane` disagrees with the contract is
`bad-stamp-lane`. A paper whose `skill-version` (or `contract-version`) is newer
than this repo's prayog-skills pin is `newer-paper`: this pin cannot judge
rules it does not know — raise the repo's pin, never edit the stamp.

## Ids

Artifact ids are three letters, a hyphen and a number of at least two digits
that grows past them (`CAP-01`, `REQ-100`, `TSK-W1-03`); every prefix, its name and the skill that mints it are in
`prayog-skills/references/ids.md`, generated from the contract's `ids`.
Validators build their id patterns from the same block (`bad-id`).

## includable

A pull-request step's `handoff.forge.includable` carries what the step
produced, plus earlier artifacts the gate this pull request leads to reads
and drops — the decider's evidence (at promote: the readiness report and
question log, dropped at the prd gate). Anything else is `bad-forge`.

## Shared fields

| Key | Rule |
|---|---|
| `read` | every file read, within the skill's read scope (`borrowed-answer`); the skill's own package (`prayog-skills/skills/{skill}/…`), `prayog-skills/references/*` and the contract are always in scope — declare them; another skill's package, the skills repo's `tests/` and the validators' source never are |
| `decisions[]` | `{id, kind, source_stage, q}`. `kind` is a contract `decision_kinds` key; `source_stage` is a contract `manifest.source_stages` key; `q` names the question that settled it |
| questions | the skill's question log or `questions[]`: each question carries the contract `records.question.fields`, including `applies-to` (the candidate `n`s an answer binds) |
| `estimate` | (a lane that sizes the work) `{weeks, calendar}`, each part optional and best effort: `weeks` whole weeks, `calendar` an ISO week range written start–end (`2027-W05–2027-W12`). A missing estimate reads "not estimated"; only a malformed one is refused (`malformed-weeks`). The gate summary shows the appetite, every lane's estimate and the actual weeks side by side; nothing compares them, and a mismatch is never refused. The actual weeks are never written: they come from merge dates on the forge |
| `handoff` | `{stage, outcome}` — `stage` is this skill, `outcome` is what the artifact says. Never `next`: where an outcome leads is the contract's, derived (`bad-handoff`) |

## Decision ownership

Each decision kind has an owner persona and a lane (`decision_kinds`). Kinds
with `ask: always` are made **only by their owner**: through a question the
owner answered (`q`), or — for `promote` — by the owner naming the candidate.
A skill in another lane, or the lane's own drafting step, that decides such a
kind has decided for the owner (`unasked-owner-decision`). A draft may record
it as pending (e.g. candidate 2's `source_stage: write-prd-red`) only until the judge
puts it to the owner. Kinds with `ask: on-fail` may be proposed by the lane
and are put to the owner when the judge finds them wrong.

## Lanes

The lanes, their personas, skills and judge are the contract's `lanes`.

**Roles and deciders.** A role (`roles.core`) does a lane's work and owns its
decisions (`decision_kinds.<kind>.owner`). A decider (`roles.deciders`) signs a
gate; the delivery file binds each decider to a team. A judge is never a
separate title: it is the lane's own role in a fresh context, never the author.

## Routing an open item (spec lane)

Every open item a spec-lane skill finds takes one contract `route`:
`product` (user-visible behaviour or scope) and `domain` (the business source
of truth) go to the PM as questions; `engineering` stays in the lane as a
decision in the spec; `auto-fix` is a mechanical correction, noted and made.
An engineering item put to the PM, or a product item decided in the spec, is
`misrouted`.
