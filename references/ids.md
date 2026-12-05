# Ids (v3)

Generated from `delivery-contract.yaml` `ids` by `scripts/gen_contract_lock.py` — edit the contract,
not this file. Validators build every id pattern from the same block.

## Artifact ids — three letters, a hyphen, two digits

| Id | Name | Namespace | Minted by | Lives in |
|---|---|---|---|---|
| `CAP-{nn}` | capability | product | `/write-prd` | prd |
| `REQ-{nn}` | requirement | product | `/write-prd` | prd |
| `JRN-{nn}` | journey | product | `/write-prd` | prd |
| `CTR-{nn}` | contract | product | `/write-prd` | prd |
| `OPQ-{nn}` | open question | product | `/write-prd` | prd |
| `ASM-{nn}` | assumption | product | `/write-prd` | prd |
| `PDC-{nn}` | product decision | product | `/write-prd` | prd |
| `GRI-{nn}` | grounding item | spec | `/ground-prd` | grounding-report |
| `BEH-{nn}` | behaviour | spec | `/write-spec` | spec |
| `SDC-{nn}` | spec decision | spec | `/write-spec` | spec |
| `ACT-{nn}` | acceptance test | spec | `/write-spec` | spec |
| `TCS-{nn}` | test case | spec | `/write-tests` | test-cases |
| `TSK-W{wave}-{nn}` | build task | delivery | `/write-spec` | work-manifest |

## Questions

`Q{n} of {total}` — question to a person; ids run on across rounds.

## Check and rubric rows

| Rows | Name | Skill |
|---|---|---|
| C1–C7 | outline challenge check | `/write-outline` |
| R1–R15 | readiness row | `/run-readiness` |
| V1–V6 | readiness verification row | `/run-readiness` |
| H1–H1 | readiness honesty row | `/run-readiness` |
| G1–G7 | grounding check | `/ground-prd` |
| S1–S10 | spec review row | `/review-spec` |

## Files

`adr-{nnnn}-{slug}.md` — architecture decision record.

In anything a person reads, an id carries its name the first time it appears:
`CTR-03 (contract: …)` or `contract CTR-03`.
