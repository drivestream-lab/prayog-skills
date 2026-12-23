# Ids (v3)

Generated from `delivery-contract.yaml` `item_id` and `ids` by `tools/gen_contract_lock.py` — edit the contract,
not this file. Validators build every id pattern from the same block.

## Item ids — one format per kind

Every item id matches `^[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+$` (at most 64 characters). Inside it
each kind has a format: governance `item_ids` over these defaults; a kind without one takes `*`.
`/triage-item` proposes the id (`bin/prayog ids`); the gates refuse one outside its format.

| Kind | Default format |
|---|---|
| initiative | `INIT-{prog}-{nnn}` |
| enhancement | `ENH-{prog}-{nnn}` |
| bug | `BUG-{repo}-{issue}` |
| chore | `CHR-{repo}-{issue}` |
| incident-fix | `INC-{repo}-{issue}` |
| * | `{KIND}-{prog}-{nnn}` |

`{prog}` governance programme_code · `{repo}` the intake repo's `repos.<repo>.code` · `{issue}` the intake issue number · `{nnn}` the next free number of the kind, zero-padded · `{KIND}` the kind upper-cased.

## Revisions

A PRD a later lane rejected is re-triaged as the next revision of its item's id: every format may end with `-{rrr}` (`INIT-XXX-010` → `INIT-XXX-010-001`, then `-002`). A revision is a new item whose PRD supersedes the one before; it keeps its base id's number (`bin/prayog ids propose --revision-of <id>`). Its PRD supersedes the item before it (`supersedes:`); every paper of the items it supersedes drops at its prd and solution and spec gates (each in its repo), and their ledger claims are released at its solution gate.

## Artifact ids — three letters, a hyphen, a number

`{nn}` is at least two digits and grows past them (`REQ-99`, `REQ-100`), `{nnn}` at least three (`TCS-999`, `TCS-1000`); ids sort by their numbers. Every pattern is built from the format below.

| Id | Name | Namespace | Minted by | Lives in |
|---|---|---|---|---|
| `CAP-{nn}` | capability | product | `/write-prd` | prd |
| `REQ-{nn}` | requirement | product | `/write-prd` | prd |
| `JRN-{nn}` (or `J-{nn}`) | journey | product | `/write-prd` | prd |
| `CTR-{nn}` | contract | product | `/write-prd` | prd |
| `OPQ-{nn}` (or `OQ-{nn}`) | open question | product | `/write-prd` | prd |
| `ASM-{nn}` | assumption | product | `/write-prd` | prd |
| `PDC-{nn}` | product decision | product | `/write-prd` | prd |
| `STA-{nn}` | domain state | product | `/write-prd` | prd |
| `MSG-{nn}` | message | product | `/write-prd` | prd |
| `SCP-{nn}` | scope item | product | `/write-outline` | outline |
| `OBJ-{nn}` | objective line | product | `/write-outline` | outline |
| `GRI-{nn}` | grounding item | spec | `/ground-solution` | grounding-report |
| `BEH-{nn}` | behaviour | spec | `/write-spec` | spec |
| `SDC-{nn}` | spec decision | spec | `/write-spec` | spec |
| `SLD-{nn}` | solution decision | solution | `/write-solution` | solution |
| `ACT-{nn}` | acceptance test | spec | `/write-spec` | spec |
| `TCS-{nnn}` | test case | spec | `/write-tests` | test-cases |
| `TSK-W{wave}-{nn}` | build task | delivery | `/write-spec` | work-manifest |

## Questions

`Q{id} — {title} · round {r}, {i} of {k}` — question to a person; ids run on across rounds.

## Check and rubric rows

| Rows | Name | Skill |
|---|---|---|
| C1–C12 | outline challenge check | `/write-outline` |
| R1–R18 | readiness row | `/run-readiness` |
| V1–V5 | readiness verification row | `/run-readiness` |
| H1–H1 | readiness honesty row | `/run-readiness` |
| E1–E5 | evaluation row | `/evaluate-prd` |
| X1–X5 | solution evaluation row | `/evaluate-solution` |
| G1–G7 | grounding check | `/ground-solution` |
| S1–S10 | spec review row | `/review-spec` |
| D1–D8 | design review row | `/review-solution` |
| I1–I5 | interface review row | `/review-contract` |
| P1–P6 | plan review row | `/review-plan` |
| W1–W5 | wave review row | `/review-wave` |

## Files

`adr-{nnnn}-{slug}.md` — architecture decision record.

In anything a person reads, an id carries its name the first time it appears:
`CTR-03 (contract: …)` or `contract CTR-03`.
