# Ids (v3)

Generated from `delivery-contract.yaml` `item_id` and `ids` by `scripts/gen_contract_lock.py` — edit the contract,
not this file. Validators build every id pattern from the same block.

## Item ids — one format per kind

Every item id matches `^[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+$` (at most 64 characters). Inside it
each kind has a format: governance `item_ids` over these defaults; a kind without one takes `*`.
`/triage-item` proposes the id (`scripts/item_ids.py`); the gates refuse one outside its format.

| Kind | Default format |
|---|---|
| initiative | `INIT-{prog}-{nnn}` |
| enhancement | `ENH-{prog}-{nnn}` |
| bug | `BUG-{repo}-{issue}` |
| chore | `CHR-{repo}-{issue}` |
| incident-fix | `INC-{repo}-{issue}` |
| * | `{KIND}-{prog}-{nnn}` |

`{prog}` governance programme_code · `{repo}` the intake repo's `repos.<repo>.code` · `{issue}` the intake issue number · `{nnn}` the next free number of the kind, zero-padded · `{KIND}` the kind upper-cased.

## Artifact ids — three letters, a hyphen, two digits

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
| `GRI-{nn}` | grounding item | spec | `/ground-prd` | grounding-report |
| `BEH-{nn}` | behaviour | spec | `/write-spec` | spec |
| `SDC-{nn}` | spec decision | spec | `/write-spec` | spec |
| `SLD-{nn}` | solution decision | solution | `/write-solution` | solution |
| `ACT-{nn}` | acceptance test | spec | `/write-spec` | spec |
| `TCS-{nn}` | test case | spec | `/write-tests` | test-cases |
| `TSK-W{wave}-{nn}` | build task | delivery | `/write-spec` | work-manifest |

## Questions

`Q{id} — {title} · round {r}, {i} of {k}` — question to a person; ids run on across rounds.

## Check and rubric rows

| Rows | Name | Skill |
|---|---|---|
| C1–C12 | outline challenge check | `/write-outline` |
| R1–R18 | readiness row | `/run-readiness` |
| V1–V6 | readiness verification row | `/run-readiness` |
| H1–H1 | readiness honesty row | `/run-readiness` |
| G1–G7 | grounding check | `/ground-prd` |
| S1–S10 | spec review row | `/review-spec` |
| D1–D8 | design review row | `/review-solution` |
| I1–I5 | interface review row | `/review-contract` |
| P1–P6 | plan review row | `/review-plan` |
| W1–W5 | wave review row | `/review-wave` |

## Files

`adr-{nnnn}-{slug}.md` — architecture decision record.

In anything a person reads, an id carries its name the first time it appears:
`CTR-03 (contract: …)` or `contract CTR-03`.
