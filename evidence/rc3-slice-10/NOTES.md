# rc.3 slice 10 — github-profile live dummy then delete

Dummy: public `drivestream-lab/v3fold-meta` + `v3fold-svc`. Deleted after capture.

## Fold (#53)

Walk-time papers for `INIT-V3F-001` committed, then last-wave fold + initiative drop:

- svc `bbfbe0b` → `1149af3407fa216dabc3767a4a4c4a2c914ecfb9` (spec/migration gone; tests moved to `tests/acceptance/core/`; `INIT-OTHER` kept)
- meta `391dbde` → `524772ba4d23affb7fd91be7372dbf64823f050d` (PRD, outline, readiness, learnings gone)

## Board close (#102)

`v3fold-svc#1` created then closed as derived=done. Capture in `issue.json` (`state: CLOSED`, `closedAt: 2026-11-30T14:13:25Z`). Repo deleted after capture.

## Harness no-resurrect (#103)

`seed_artifact_folders(..., apply=True)` on the folded clones did not restore `{id}` papers. pytest `test_seed_does_not_restore_deleted_item_papers` also green.

Mandate-sandbox was not touched. No tag.
