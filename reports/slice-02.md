# Slice 2

Model: Grok 4.6, the model active in the IDE. Builder, verifier, and challenger
ran as named passes in the lead session on that model. No files were pushed.

| Criterion | Evidence | Result |
|---|---|---|
| Every walking-skeleton skill has `skills/{skill}/evals/golden.yaml` | `evidence/slice-02/prove.log` PASS `walking-skeleton golden evals` | met |
| Golden cases match workflow produces and contract paths | `scripts/prove_evals.py`; prove exit 0 | met |
| `#47` mapping note is provisional and lists v0.5.6 sources | `reports/v3-skill-mapping.yaml` and `.md` | met |
| Oracle fails if a golden file is missing | `evidence/slice-02/negative-prove.log` `write-prd: missing skills/write-prd/evals/golden.yaml` `exit=1` | met |

Tickets covered: #52 golden cases for the walking-skeleton skills; mapping note for #47.

## Decision

Pass. `scripts/prove.sh` exited 0. Hiding `write-prd` golden fails the same command.
v3 `SKILL.md` packages are still absent; that is slice 3. Rubric, pairwise,
adversarial, and online #52 signals are held.
