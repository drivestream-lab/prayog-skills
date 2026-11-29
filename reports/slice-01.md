# Slice 1

Model: Grok 4.6, the model active in the IDE. Builder, verifier, and challenger
ran as named passes in the lead session on that model. No files were pushed.

| Criterion | Evidence | Result |
|---|---|---|
| `delivery-contract.yaml` is `sdd-delivery` version 3 | `evidence/slice-01/prove.log` PASS `v3 contract and initiative workflow` | met |
| 32 derived labels and no v2 names | `scripts/prove_contract.py` checks label set and `V2_LABELS`; prove exit 0 | met |
| Artifact paths and stamp fields | same oracle: expected artifacts including `docs/spec/{id}/spec.md` and `manifest.yaml`; stamp fields listed | met |
| Initiative workflow uses v3 blocks and named skills | `workflow.yaml` `kinds.initiative.graph` plus skill/gate nodes; prove exit 0 | met |
| Oracle fails if version is not 3 | `evidence/slice-01/negative-prove.log` `version is 2, want 3` `exit=1` | met |

Tickets covered: #38 #40 #42 #44 and the initiative path of #39.

## Decision

Pass. `scripts/prove.sh` exited 0. Replacing version 3 with 2 fails the same command.
Skills on disk are still v0.5.6 names; that is slice 3. `check_consistency.py` still
encodes v2 `human-checkpoint` rules; it is not this slice's oracle.
