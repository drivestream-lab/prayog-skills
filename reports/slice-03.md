# Slice 3

Model: Grok 4.6, the model active in the IDE. Builder ran in a separate
session. Verifier and challenger ran in the lead session on that model. No
files were pushed.

| Criterion | Evidence | Result |
|---|---|---|
| Every walking-skeleton skill has `skills/{skill}/SKILL.md` | `evidence/slice-03/prove.log` PASS `walking-skeleton v3 skill packages` | met |
| Frontmatter `name` matches the skill; stamp `skill` + `contract-version` 3 | `scripts/prove_skills.py`; prove exit 0 | met |
| v2-grep clean on the new tree | same oracle: no `impact-map-lgtm`, `spec-lgtm`, `wave-accepted`, `human-checkpoint` under `skills/{write-outline,…}/` | met |
| Document standards (#50) and work-manifest task fields (#51) | write-outline / write-prd / write-spec SKILL.md; prove_skills.py | met |
| Gate helpers, sync-tickets one-way, REVIEWERS from `develop` (#46 #41) | sign-gate, check-stale, review-code, sync-tickets SKILL.md | met |
| Oracle fails if a SKILL.md is missing | `evidence/slice-03/negative-prove.log` `write-prd: missing skills/write-prd/SKILL.md` `exit=1` | met |

Tickets covered: #46 #47 #50 #51 walking-skeleton path; #41 as consumed.

## Decision

Pass. `scripts/prove.sh` exited 0 (11 PASS). Hiding `write-prd` SKILL.md fails
the same command. v0.5.6 packages were not rewritten. Mapping stays
`provisional` / `unevaluated` until #52. Plain-language guide, H-scenarios,
Mandate manifest protection, and REVIEWERS authoring are held.
