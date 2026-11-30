# Walking-skeleton skill mapping (#47)

Provisional. Slice 2 wrote golden cases first (`skills/{skill}/evals/golden.yaml`).
Keep / enhance / replace is **unevaluated** until those suites score the
v0.5.6 skills. Machine copy: `reports/v3-skill-mapping.yaml`.

| v3 skill | v0.5.6 source (job, not a rewrite) | Baseline |
|---|---|---|
| write-outline | none (new) | unevaluated |
| write-prd | prd-think; prd-quality as the PRD standard check | unevaluated |
| run-readiness | prd-impact-map, ensure-repo-graph, prd-codebase-map, post-product-questions, review-product-questions | unevaluated |
| write-spec | spec-draft, spec-implementation-plan | unevaluated |
| write-tests | none (new) | unevaluated |
| review-spec | initiative-feasibility, spec-technical-review | unevaluated |
| build-wave | pre-implement, loop-spec | unevaluated |
| review-code | none (new) | unevaluated |
| close-wave | ground-spec | unevaluated |
| sign-gate | none (new gate helper) | unevaluated |
| check-stale | none (new gate helper) | unevaluated |
| sync-tickets | create-board-tickets | unevaluated |

Frozen sources live on **tag `v0.5.6`**, not this tree. Keep / enhance /
replace is E12 on that tag ([#47](https://github.com/drivestream-lab/prayog-skills/issues/47)).
