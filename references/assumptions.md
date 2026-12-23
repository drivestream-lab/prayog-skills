# Assumptions — the register, its closes, and nothing open by build

Every lane that judges a paper turns its unknowns into knowns. An assumption is a fact a decision rests on that
nobody has checked yet. Each lane keeps them in its paper's **register** (`assumptions[]`), closes them there, or
hands a code fact to a named later lane, which closes it in its own register. At the spec and plan gates nothing is
open across the item. Every judge's job cites this file; the contract (`manifest.vocab`) holds the lists named here.

## What an assumption is (`kind`, contract `assumption_kind`)

| kind | what settles it | its close |
|---|---|---|
| `fact` | a role can check it now (the PM, a delivery role, an outside party the PM asks) | closed in the lane that raised it: `confirmed` / `refuted` with who checked it and the source, or `overridden` by its owner — never handed on |
| `code` | only the programme's code shows it | closed in this lane when a decision here rests on it (asked of whoever reads the code), else handed to a later lane (`carried`) |
| `bet` | only real use settles it | `accepted-risk`, `confirm_by.stage: release`, with `shown_false_by`: the measure and threshold that will show it false |

A row finding is not an assumption (a review finding goes back to its author). A spec decision deferred with its
default and its reopen trigger is closed. An accepted risk is a closed decision with its release check.

## The register entry

`{id, assumption, kind, evidence, kills_shape, confirm_by: {who, stage}, status, status_note, if_false,
shown_false_by}` — the PRD's `ASM-*` shape (`prd-schema.md`), the same in every lane's paper.
`confirm_by.stage` names when it is closed (contract `confirm_stage`): `readiness` (the PM lane, before the prd
gate), a later lane it is handed to (contract `carry_lane`), or `release` (a bet).

## Statuses (contract `assumption_status`)

- `open` — raised, not yet closed. A paper hands over only when every open one names who closes it.
- `confirmed` / `refuted` — checked: the evidence (`observed`, or `declared` by a role) and who checked it.
- `overridden` — its owner decided without evidence either way.
- `accepted-risk` — a bet only, with its release signal.
- `carried` — a code fact handed to a named later lane: `kind: code`, `confirm_by.stage` in `carry_lane`, `who` a
  delivery role of that lane, `if_false` (what changes when it is false), and a callout of the paper.

## The lifecycle

A question closes only the entries it targets (`references/question-message.md` § Targets); the paper's status
of each is the close the answer chose (`close-mismatch`). A fact closed by the role that checked it is that role's
answer; only the owner's choices wait in the decision packet (`references/decision-packet.md`).


raised (in the lane's register; an `[assumed]` fact a recommendation rests on too) → closed in that lane, or
handed to a named later lane (`impact`, `solution`, `contract`, `spec`, `plan`, in workflow order) → that lane lists
everything handed to it and closes each in its own register (or hands it on, at most to `plan`) → every gate
refuses an assumption addressed to it, or to an earlier lane, still open → the spec and plan gates refuse any open
assumption across the item.
